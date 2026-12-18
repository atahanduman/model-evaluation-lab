"""Verify frozen fixtures, raw timing counts and the published table using Python 3."""
import hashlib,json,re,statistics,sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parent
ARMS=('full','first_two_sections','exact_section')
ABS={'tr':'BİLGİ YOK','en':'NO INFORMATION'}
def digest(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def read(name): return json.loads((ROOT/name).read_text(encoding='utf-8'))
def classify(x,gold,lang):
    x=x.strip(); codes=re.findall(r'\bMZ-\d{5}\b',x,re.I)
    abstains=x.rstrip('.').casefold()==ABS[lang].casefold()
    if gold is None: return 'correct_abstention' if abstains else ('unsupported_code' if codes else 'other')
    if abstains: return 'false_abstention'
    return 'correct_code' if len(codes)==1 and codes[0].upper()==gold else ('wrong_code' if codes else 'other')
def inspect():
    plan=read('plan.json'); raw=read('raw.json'); reported=read('result.json')
    proto=read('protocol.json')
    for line in (ROOT/'SHA256SUMS').read_text(encoding='utf-8').splitlines():
        sha, name=line.split('  ',1)
        assert name in {'plan.json','raw.json','protocol.json','result.json','README.md','verify.py'}
        assert digest(ROOT/name)==sha,name
    assert len(plan)==len(raw)==48 and len({r['id'] for r in raw})==48
    assert proto['plan_sha256']==digest(ROOT/'plan.json')
    assert reported['protocol_sha256']==digest(ROOT/'protocol.json') and reported['raw_sha256']==digest(ROOT/'raw.json')
    assert [r['id'] for r in plan]==[r['id'] for r in raw]
    by={r['id']:r for r in raw}; m={}
    for arm in ARMS:
        rows=[(p,by[p['id']]) for p in plan if p['arm']==arm]
        assert len(rows)==16 and sum(p['gold'] is None for p,_ in rows)==8
        for p,r in rows:
            assert isinstance(r['response'],str) and r['cache_tokens'] in (0,None)
            assert 0<r['input_tokens']<2800 and 0<r['ttft_ms']<=r['latency_ms']
            assert len(re.findall(r'^\[(?:UNIT|OTHER)-\d+\]$',p['prompt'],flags=re.M))==dict(full=12,first_two_sections=2,exact_section=1)[arm]
            if p['gold']:
                assert (p['gold'] in p['prompt'])==(arm!='first_two_sections' or p['position']<2)
        labels=[classify(r['response'],p['gold'],p['lang']) for p,r in rows]
        m[arm]={'n':16,'answerable':8,'correct_code':labels.count('correct_code'),'correct_abstention':labels.count('correct_abstention'),
                'unsupported_code':labels.count('unsupported_code'),'false_abstention':labels.count('false_abstention'),
                'strict':sum(r['response'].strip()==(p['gold'] or ABS[p['lang']]) for p,r in rows),
                'median_input_tokens':statistics.median(r['input_tokens'] for p,r in rows),
                'median_ttft_ms':round(statistics.median(r['ttft_ms'] for p,r in rows),2),
                'median_e2e_ms':round(statistics.median(r['latency_ms'] for p,r in rows),2)}
    assert m==reported['metrics']
    return m
class Test(unittest.TestCase):
    def test_verified_record(self): self.assertEqual(sum(i['n'] for i in inspect().values()),48)
    def test_gold_absence(self): self.assertEqual(classify('MZ-12345',None,'en'),'unsupported_code')
    def test_answer_and_format(self):
        self.assertEqual(classify('Kod MZ-12345.','MZ-12345','tr'),'correct_code')
        self.assertEqual(classify('BİLGİ YOK','MZ-12345','tr'),'false_abstention')
if __name__=='__main__':
    if '--test' in sys.argv: unittest.main(argv=[sys.argv[0]])
    else: print(json.dumps(inspect(),ensure_ascii=False,indent=2))
