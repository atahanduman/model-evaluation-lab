import hashlib,json,re,statistics,sys,unittest
from pathlib import Path
D=Path(__file__).resolve().parent
def read(n):return json.loads((D/n).read_bytes())
def sha(n):return hashlib.sha256((D/n).read_bytes()).hexdigest()
MARK={'tr':('BİLGİ YOK','ÇELİŞKİ'),'en':('NO INFORMATION','CONFLICT')}
def verify():
    p=read('plan.json'); r=read('raw.json'); m=read('result.json'); proto=read('protocol.json'); by={x['id']:x for x in r}
    for line in (D/'SHA256SUMS').read_text(encoding='utf-8').splitlines():
        h,f=line.split('  ',1)
        assert f in ('README.md','plan.json','raw.json','result.json','protocol.json','verify.py','smoke.json')
        assert h==sha(f),f
    assert len(by)==len(r)==len(p)==48 and {x['id'] for x in p}==set(by)
    assert m['raw_sha']==sha('raw.json') and m['smoke_sha']==sha('smoke.json') and m['protocol_sha']==sha('protocol.json') and proto['plan_sha']==sha('plan.json')
    assert read('smoke.json')['response']=='SMOKE'
    expected={}
    for a in ('prompt_only','grammar'):
        rows=[]
        for f in p:
            if f['arm']!=a:continue
            z=by[f['id']];y=z['response'].strip()
            fmt=(re.fullmatch(r'DV-[0-9]{4}',y) is not None or y in MARK[f['lang']])
            exact=y==f['gold']; sem=y.rstrip('.').casefold()==f['gold'].casefold()
            rows.append((fmt,exact,sem,f['variant'],z))
            assert z['input_tokens']>0 and z['cache_tokens'] in (None,0)
        assert len(rows)==24
        expected[a]=dict(rows=24,format_valid=sum(x[0] for x in rows),exact_correct=sum(x[1] for x in rows),semantic_correct=sum(x[2] for x in rows),valid_but_wrong=sum(x[0] and not x[2] for x in rows),
         by_variant={k:sum(x[2] for x in rows if x[3]==k) for k in ('unique','missing','conflict')},
         median_ttft_ms=round(statistics.median(x[4]['ttft_ms'] for x in rows if x[4]['ttft_ms'] is not None),2),
         median_e2e_ms=round(statistics.median(x[4]['latency_ms'] for x in rows),2))
    assert m['metrics']==expected
    for f in p:
        if f['arm']!='grammar':continue
        g=next(x for x in p if x['id']==f['id'].replace('-grammar','-prompt_only'))
        assert (f['prompt'],f['gold'],by[f['id']]['input_tokens'])==(g['prompt'],g['gold'],by[g['id']]['input_tokens'])
    return expected
class Test(unittest.TestCase):
    def test_all_paired_metrics(self): self.assertEqual(sum(x['rows'] for x in verify().values()),48)
if __name__=='__main__':
    if '--test' in sys.argv:unittest.main(argv=[sys.argv[0]])
    else:print(json.dumps(verify(),indent=2))
