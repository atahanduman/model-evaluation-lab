import json,hashlib
from collections import defaultdict,Counter
from pathlib import Path
from scorer import score,check
from selector import select
P=Path(__file__).resolve().parent
def aggregate(F,R,K,select,score):
 assert len(F)==len(R)==len({r['id'] for r in F})==200 and len({x['family'] for x in F})==20
 assert [x['id'] for x in F]==[x['id'] for x in R] and set(K)=={x['id'] for x in F}
 D=defaultdict(Counter)
 for x,r in zip(F,R):
  k=x['id']; g=K[k]; v=select(x['document'],x['language'])
  st='right_abstain' if v is None and g is None else 'false_abstain' if v is None else 'unsupported' if g is None else 'correct' if v==g else 'wrong'
  q,fmt=score(r['response'],g,x['language'])
  d=D[x['slice']+'/'+x['language']];d['n']+=1;d['selector_'+st]+=1;d['qwen_'+q]+=1;d['qwen_exact_format']+=fmt
 assert len(D)==10 and all(d['n']==20 for d in D.values())
 return D

def verify():
    files={'fixtures.jsonl','evidence.jsonl','answer-key.json','protocol.json','metrics.json','selector.py','scorer.py','README.md','DATASET_CARD.md','verify.py','test_verify.py'}
    vals=[l.split('  ',1) for l in (P/'SHA256SUMS').read_text().splitlines()]
    assert set(n for _,n in vals)==files and len(vals)==len(files)
    for h,n in vals:assert hashlib.sha256((P/n).read_bytes()).hexdigest()==h,n
    f=lambda n:[json.loads(x) for x in (P/n).read_text(encoding='utf8').splitlines()]
    check()
    got=aggregate(f('fixtures.jsonl'),f('evidence.jsonl'),json.loads((P/'answer-key.json').read_text()),select,score)
    assert got==json.loads((P/'metrics.json').read_text())
    return got
if __name__=='__main__':print(json.dumps(verify(),indent=2))
