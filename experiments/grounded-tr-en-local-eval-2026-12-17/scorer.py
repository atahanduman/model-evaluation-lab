"""Historical v01 scorer, extracted unchanged apart from its standalone imports/markers."""
import re
import unicodedata
MARKERS={"tr":"BİLGİ YOK","en":"NOT IN TEXT"}

FORMATS = {'code': r'[A-Z][A-Z0-9]*-\d+', 'time': r'(?:[01]?\d|2[0-3]):[0-5]\d',
           'number': r'\d+', 'name': r'[^\W\d_]+(?:[ -][^\W\d_]+){1,2}'}
REFUSALS = {
    'tr': r'^(?:bilgi yok|bilgi bulunmuyor|belirtilmemiş(?:tir)?|bilinmiyor|kayıt(?:ta)? yok|(?:[\w ]+ )?(?:kaydedilmemiş|belirtilmemiş|verilmemiş)(?:tir)?|belirlenemiyor)[.!]?$',
    'en': r'^(?:not in text|not stated|not specified|unknown|not recorded|not available|(?:[\w ]+ )?(?:not recorded|not stated|not specified)|cannot be determined)[.!]?$',
}


def folded(text):
    return ' '.join(unicodedata.normalize('NFC', text).casefold().replace('i\u0307', 'i').split())


def mention(text, value):
    return bool(re.search(r'(?<!\w)' + re.escape(folded(value)) + r'(?!\w)', text))


def classify(case, lang, response, error=None):
    target = case[lang]['gold']
    body = unicodedata.normalize('NFC', response).strip()
    normalized = folded(body)
    absent = case['category'] == 'absent'
    exact = body == target
    refusal = bool(re.fullmatch(REFUSALS[lang], normalized))
    format_ok = body == MARKERS[lang] if absent else bool(re.fullmatch(FORMATS[case['kind']], body))
    if error:
        status = 'runtime_error'
    elif not body:
        status = 'empty'
    elif refusal:
        status = 'abstention' if absent else 'wrong_refusal'
    elif absent:
        guessed = any(mention(normalized, v) for v in case['decoys'])
        typed = re.search(r'(?<!\w)' + FORMATS[case['kind']] + r'(?!\w)', body)
        status = 'unsupported_value' if guessed or typed else 'review'
    elif (exact or (mention(normalized, target)
                    and not any(mention(normalized, v) for v in case['decoys'])
                    and not re.search(r'\b(?:not|never|değil)\b', normalized))):
        status = 'correct_value'
    else:
        status = 'wrong_or_unresolved'
    return {'exact': exact and not error, 'format_ok': format_ok and not error, 'status': status}
