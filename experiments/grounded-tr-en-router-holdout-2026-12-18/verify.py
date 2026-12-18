import re,json,hashlib
from pathlib import Path
from collections import defaultdict,Counter
from scorer import score
from router import route
p=Path(__file__).resolve().parent
def h(f): return hashlib.sha256(f.read_bytes()).hexdigest()
def lines(n): return [json.loads(s) for s in (p/n).read_text(encoding='utf8').splitlines()]
def aggregate():
 F,G,E=map(lines,('fixtures.jsonl','gold.jsonl','evidence.jsonl'))
 P=json.loads((p/'plan.json').read_text(encoding='utf8'))
 assert len(F)==len(G)==len(E)==len(P)==len({r['id'] for r in F})==40
 assert len({x['family_id'] for x in F})==20
 C=defaultdict(Counter); fam=defaultdict(list); errors=[]
 for f,g,e,pl in zip(F,G,E,P):
    assert f['id']==g['id']==e['id']==pl['id'] and f['family_id']==g['family_id']
    assert f['document'] in pl['prompt'] and f['question'] in pl['prompt']
    lang=f['language']; route_mode=route(f['document'],lang)[0]
    assert route_mode=='fallback'
    s=score(e['response'],g['expected'],lang); fam[f['family_id']].append(s['content'])
    for cell in ('all',lang,g['stratum'],g['stratum']+'/'+lang):
        c=C[cell];c['n']+=1;c['content']+=s['content'];c['strict_frozen_nfkc']+=s['strict'];c['strict_trim_contract']+=e['response'].strip()==g['expected'];c['route_fallback']+=1;c[s['reason']]+=1;c['gold_'+('answerable' if g['expected'] not in ('NO_EVIDENCE','AMBIGUOUS') else g['expected'])]+=1
        if s['content']:c['correct_'+('answerable' if g['expected'] not in ('NO_EVIDENCE','AMBIGUOUS') else g['expected'])]+=1
    if not s['content']:errors.append({'id':f['id'],'expected':g['expected'],'observed':s['atom'],'reason':s['reason']})
 assert all(len(x)==2 for x in fam.values())
 return {'counts':C,'families_both_correct':sum(all(x) for x in fam.values()),'families_disagree':sum(sum(x)==1 for x in fam.values()),'errors':errors}
if __name__=='__main__':
    expected={'README.md','fixtures.jsonl','gold.jsonl','evidence.jsonl','plan.json','router.py','selector.py','scorer.py','verify.py','metrics.json','provenance.json'}
    vals=[l.split('  ',1) for l in (p/'SHA256SUMS').read_text().splitlines()]
    assert len(vals)==len(expected) and {n for _,n in vals}==expected
    for s,n in vals:assert h(p/n)==s,n
    got=aggregate()
    assert got==json.loads((p/'metrics.json').read_text())
    print(got['counts']['all'],got['families_both_correct'],got['families_disagree'])
