import json,re,unicodedata,hashlib
from pathlib import Path
def readl(p): return [json.loads(x) for x in p.read_text(encoding='utf8').splitlines()]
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

HERE=Path(__file__).resolve().parent
def verify(p=HERE):
    names={'fixtures.jsonl','evidence.jsonl','provenance.json','historical-summary.json','README.md','DATASET_CARD.md','verify.py','test_verify.py'}
    sums=[x.split('  ',1) for x in (p/'SHA256SUMS').read_text().splitlines()]
    assert {n for _,n in sums}==names and len(sums)==len(names)
    for h,n in sums:
        assert hashlib.sha256((p/n).read_bytes()).hexdigest()==h, n
    check()
    f=readl(p/'fixtures.jsonl'); e=readl(p/'evidence.jsonl')
    i={x['id']:x for x in f}
    assert len(i)==len(f)==176 and len({x['family'] for x in f})==44
    assert len(e)==len({(x['model'],x['id']) for x in e})==352
    assert {(x['model'],x['id']) for x in e}=={(m,k) for m in ('bilge','qwen') for k in i}
    out={}
    for r in e:
        x=i[r['id']]
        assert r['cache_tokens'] in (0,None) and r['input_tokens']>0 and r['latency_ms']>=0
        if r['ttft_ms'] is None: assert not r['response']
        else: assert 0<=r['ttft_ms']<=r['latency_ms']
        st,fmt=score(r['response'],x['expected'],x['language'])
        d=out.setdefault(r['model'],{}).setdefault(x['language']+'/'+x['arm'],dict(n=0,n_answerable=0,n_absent=0,correct=0,valid_abstain=0,format_match=0,statuses={}))
        d['n']+=1; d['n_answerable']+=x['expected'] is not None; d['n_absent']+=x['expected'] is None
        d['correct']+=st=='correct';d['valid_abstain']+=st=='right_abstention';d['format_match']+=fmt
        d['statuses'][st]=d['statuses'].get(st,0)+1
    old=json.loads((p/'historical-summary.json').read_text(encoding='utf8'))
    assert out==old
    return out
if __name__=='__main__': print(json.dumps(verify(),indent=2))
