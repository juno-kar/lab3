import asyncio
import googletrans as gt  # type: ignore
import time

def TransLate(text, lang):
    try:
        res = gt.Translator().translate(text, lang)
        if asyncio.iscoroutine(res):
            res = asyncio.run(res)
        if hasattr(res, 'text'):
            return res.text
        return str(res)
    except Exception as e:
        print(f'Помилка перекладу: {e}')
        return None


async def TransLate_async(text, lang):
    try:
        res = gt.Translator().translate(text, lang)
        if asyncio.iscoroutine(res):
            res = await res
        if hasattr(res, 'text'):
            return res.text
        return str(res)
    except Exception as e:
        print(f'Помилка перекладу: {e}')
        return None


def LangDetect(txt):
    try:
        res = gt.Translator().detect(txt)
        if asyncio.iscoroutine(res):
            res = asyncio.run(res)
        lang = getattr(res, 'lang', None)
        confidence = getattr(res, 'confidence', None)
        return lang, confidence
    except Exception as e:
        print(f'Помилка визначення мови: {e}')
        return None, None


async def LangDetect_async(txt):
    try:
        res = gt.Translator().detect(txt)
        if asyncio.iscoroutine(res):
            res = await res
        lang = getattr(res, 'lang', None)
        confidence = getattr(res, 'confidence', None)
        return lang, confidence
    except Exception as e:
        print(f'Помилка визначення мови: {e}')
        return None, None


def CodeLang(lang):
    lang = lang.lower()

    if len(lang) <= 2:
        try:
            for name, code in gt.LANGCODES.items():
                if code == lang:
                    result = name
            return result.capitalize()
        except ValueError:
            print('такого коду мови не існує! перевірте свої дані, перезапустіть програму і спробуйте ще раз.')

    elif len(lang) > 2:
        try:
            for code, name in gt.LANGUAGES.items():
                if name == lang:
                    result = code
            return result
        except ValueError:
            print('такої мови не існує! перевірте свої дані, перезапустіть програму і спробуйте ще раз.')

    else:
        print('Неправильний формат коду мови. Використовуйте код або назву.')
        return None


def GetLangCode(lang_name):
    try:
        lang_name_lower = lang_name.lower()
        for code, name in gt.LANGUAGES.items():
            if name.lower() == lang_name_lower:
                return code
    except:
        pass
    return None


def read_file(file_path):
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            txt = f.read()
        return txt
    except FileNotFoundError:
        return None
    except Exception as e:
        return None


def count_sentences(txt):
    sentences = [s.strip() for s in txt.split('.') if s.strip()]
    return len(sentences)


def split_sentences(txt):
    return [s.strip() for s in txt.split('.') if s.strip()]


async def process_sentence_async(sentence, target_language):
    original_language, confidence = await LangDetect_async(sentence)
    translated_text = await TransLate_async(sentence, target_language)
    if original_language and translated_text:
        return original_language, translated_text, confidence
    else:
        return None, None, None


def process_text_sync(txt, target_language):
    start_time = time.time()
    sentences = split_sentences(txt)
    original_lang, confidence = LangDetect(txt)

    translated_sentences = []
    for s in sentences:
        tr = TransLate(s, target_language)
        translated_sentences.append(tr if tr else '')

    translated_text = '. '.join([s for s in translated_sentences if s])
    if translated_text:
        translated_text += '.'

    end_time = time.time()
    elapsed_time = end_time - start_time
    return original_lang, confidence, translated_text, elapsed_time


async def process_text_async(txt, target_language):
    start_time = time.time()
    
    sentences = split_sentences(txt)
    
    tasks = []
    for sentence in sentences:
        task = asyncio.create_task(process_sentence_async(sentence, target_language))
        tasks.append(task)
    
    results = await asyncio.gather(*tasks)
    
    end_time = time.time()
    elapsed_time = end_time - start_time
    
    original_lang = results[0][0] if results and results[0][0] else None
    confidence = results[0][2] if results and results[0][2] else None
    
    translated_text = '. '.join([r[1] for r in results if r[1]])
    if translated_text:
        translated_text += '.'
    
    return original_lang, confidence, translated_text, elapsed_time


async def main():
    print('\nВведіть шлях до текстового файлу: ')
    file_path = input().strip()
    
    txt = read_file(file_path)
    
    if txt is None:
        print(f"\nПомилка: Не вдалося прочитати файл '{file_path}'")
        return
    
    print(f"\nФайл '{file_path}' успішно прочитано")
    
    target_lang_name = 'Indonesian'
    target_lang_code = GetLangCode(target_lang_name)
    
    if not target_lang_code:
        print(f"Помилка: Невідома мова '{target_lang_name}'")
        return
    
    char_count = len(txt)
    sentence_count = count_sentences(txt)

    print(f"Кількість символів: {char_count}")
    print(f"Кількість речень: {sentence_count}")
    
    print(f"\nОригінал:")
    print(txt)
    
    print("Cинхронний режим: ")
    original_lang_sync, confidence_sync, translated_text_sync, time_sync = await asyncio.to_thread(process_text_sync, txt, target_lang_code)

    if original_lang_sync:
        original_lang_name = CodeLang(original_lang_sync)
        conf_str = f"{confidence_sync:.2f}" if isinstance(confidence_sync, (int, float)) else "N/A"
        print(f"\nМова оригіналу: {original_lang_name} (код: {original_lang_sync}, confidence: {conf_str})")
    else:
        print(f"\nНе вдалося визначити мову оригіналу")

    print(f"Мова перекладу: {target_lang_name} (код: {target_lang_code})")

    if translated_text_sync:
        print(f"\nПереклад:")
        print(translated_text_sync)
    else:
        print(f"\nПомилка при перекладі тексту")

    print(f"\nЧас обробки (синхронний режим): {time_sync:.4f} секунд")
    
    print("Асинхронний режим: ")
    
    original_lang_async, confidence_async, translated_text_async, time_async = await process_text_async(txt, target_lang_code)

    if original_lang_async:
        original_lang_name = CodeLang(original_lang_async)
        conf_str_async = f"{confidence_async:.2f}" if isinstance(confidence_async, (int, float)) else "N/A"
        print(f"\nМова оригіналу: {original_lang_name} (код: {original_lang_async}, confidence: {conf_str_async})")
    else:
        print(f"\nНе вдалося визначити мову оригіналу")
    
    print(f"Мова перекладу: {target_lang_name} (код: {target_lang_code})")
    
    if translated_text_async:
        print(f"\nПереклад: ")
        print(f"  {translated_text_async[:500]}{'...' if len(translated_text_async) > 500 else ''}")
    else:
        print(f"\nПомилка при перекладі тексту")
    
    print(f"\nЧас обробки (асинхронний режим): {time_async:.4f} секунд")
    

    print(f"Синхронний режим: {time_sync:.4f} сек")
    print(f"Асинхронний режим: {time_async:.4f} сек")
    speedup = time_sync / time_async if time_async > 0 else 0
    print(f"Прискорення: {speedup:.2f}x")

if __name__ == "__main__":
    asyncio.run(main())

