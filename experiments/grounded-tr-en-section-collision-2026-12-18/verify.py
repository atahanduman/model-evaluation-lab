"""Verify the frozen synthetic heading-selection comparison."""
from pathlib import Path
import hashlib,json,unittest,sys
D=Path(__file__).resolve().parent
def read(n): return json.loads((D/n).read_text(encoding='utf-8'))
def sha(n): return hashlib.sha256((D/n).read_bytes()).hexdigest()
def verify():
    plan=read('fixtures.json'); rows=read('raw.json'); res=read('result.json'); proto=read('protocol.json')
    for line in (D/'SHA256SUMS').read_text(encoding='utf-8').splitlines():
        h,n=line.split('  ',1)
        assert n in ('fixtures.json','raw.json','result.json','protocol.json','README.md','verify.py')
        assert sha(n)==h,n
    assert proto['fixture_sha']==sha('fixtures.json')
    assert res['protocol_sha']==sha('protocol.json') and res['raw_sha']==sha('raw.json')
    by={x['id']:x for x in plan}
    arms=('full','first_match','unique_gate')
    cases=('unique','conflict','missing','agree')
    assert len(by)==32 and len(rows)==96 and {(r['id'],r['arm']) for r in rows}=={(i,a) for i in by for a in arms}
    rebuilt={a:{} for a in arms}
    for a in arms:
        for k in cases:
            v=[r for r in rows if r['arm']==a and by[r['id']]['scenario']==k];assert len(v)==8
            for r in v:
                x=by[r['id']]; matches=sum(k==x['heading'] for k,_ in x['blocks'])
                assert matches==dict(unique=1,missing=0,conflict=2,agree=2)[k]
                assert (x['prompts'][a] is not None)==(r['source']=='model')
                if r['source']=='model':
                    assert r['input_tokens']>0 and r['cache_tokens'] in (0,None)
                else:
                    assert 'input_tokens' not in r and 'ttft_ms' not in r
                    assert a!='full' and (r['response']==x['expected'] if not matches else (a=='unique_gate' and r['response']=='REVIEW'))
            rebuilt[a][k]={'n':8,'correct':sum(r['response'].strip().strip('.').casefold()==by[r['id']]['expected'].casefold() for r in v),'model_calls':sum(r['source']=='model' for r in v),'review_only':sum(r['source']=='gate_review' for r in v),'unsupported_codes':sum(r['response'].strip().upper().startswith('NX-') for r in v) if k in ('missing','conflict') else 0}
    assert rebuilt==res['metrics'] and sum(r['source']=='model' for r in rows)==64
    return rebuilt
class Test(unittest.TestCase):
    def test_fixture_outcomes_and_integrity(self):
        m=verify()
        self.assertEqual(sum(x['model_calls'] for a in m.values() for x in a.values()),64)
    def test_review_is_not_model_or_strict_correct(self):
        m=verify()
        for k in ('agree','conflict'):
            self.assertEqual(m['unique_gate'][k]['review_only'],8)
            self.assertEqual(m['unique_gate'][k]['correct'],0)
if __name__=='__main__':
    if '--test' in sys.argv: unittest.main(argv=[sys.argv[0]])
    else: print(json.dumps(verify(),indent=2))
