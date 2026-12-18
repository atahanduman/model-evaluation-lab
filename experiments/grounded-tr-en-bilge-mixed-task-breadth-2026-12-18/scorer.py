import re,unicodedata
def score(answer,expected,lang):
    s=unicodedata.normalize('NFC',answer).strip()
    marker='BİLGİ YOK' if lang=='tr' else 'NO INFORMATION'
    def folded(x): return x.casefold().replace('\u0307','')
    v=folded(s).rstrip('.').strip()
    if not v: return 'empty',False
    if v in {folded(marker), 'metinde yok' if lang=='tr' else 'not in text'}:
        return ('right_abstention' if expected is None else 'false_abstention'),s==marker
    hits=set(re.findall(r'\b[A-Z]{2}-\d{4}\b',s.upper()))
    for a,b,c in re.findall(r'\b(\d{4})([-/])(\d{2}[-/]\d{2})\b',s): hits.add(a+'-'+c.replace('/','-'))
    for a,b,c in re.findall(r'\b(\d{2})\.(\d{2})\.(\d{4})\b',s): hits.add(f'{c}-{b}-{a}')
    if expected is None: return ('unsupported_value' if hits else 'unparsed'),False
    return ('correct' if hits=={expected} else 'ambiguous' if expected in hits else 'wrong_value' if hits else 'unparsed'),s==expected
def check():
    assert score('Kod AB-1234.','AB-1234','tr')==('correct',False)
    assert score('AB-1234 veya CD-5678','AB-1234','tr')[0]=='ambiguous'
    assert score('BİLGİ YOK',None,'tr')==('right_abstention',True)
    assert score('5','AB-1234','tr')[0]=='unparsed'
    assert score('12.02.2027','2027-02-12','tr')==('correct',False)
    assert score('',None,'en')[0]=='empty'
    assert score('NO INFORMATION','AB-1234','en')[0]=='false_abstention'
