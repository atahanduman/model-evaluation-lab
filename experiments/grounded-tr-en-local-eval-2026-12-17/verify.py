"""Verify the published evidence snapshot and recompute historic results. No network/GPU."""
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
from statistics import median
import argparse, json, math, random, re
from scorer import classify, folded, mention

HERE=Path(__file__).resolve().parent
FILES={'README.md','DATASET_CARD.md','provenance.json','historical_metrics.json','scorer.py','verify.py','test_verify.py',
       'data/fixtures.jsonl','data/quality.jsonl','data/repeat.jsonl','data/speed.jsonl'}
MODELS={'bilge':'base','qwen':'base','gemma4-e4b':'instruct','ministral3-3b':'instruct'}
def need(check,message):
    if not check:
        raise ValueError(message)
def digest(s):
    return sha256(s).hexdigest()
def verify_integrity(root):
    parsed={}
    for row in (root/'SHA256SUMS').read_text(encoding='ascii').splitlines():
        m=re.fullmatch(r'([0-9a-f]{64})  ([A-Za-z0-9_./-]+)',row)
        need(m is not None,'malformed checksum line')
        h,f=m.groups()
        need(f in FILES and f not in parsed,'unexpected or duplicate file '+f)
        parsed[f]=h
    need(set(parsed)==FILES,'checksum coverage incomplete')
    for f,h in parsed.items():
        need(digest((root/f).read_bytes())==h,'hash mismatch: '+f)

def rows(root,file):
    return [json.loads(line) for line in (root/'data'/file).read_text(encoding='utf-8').splitlines()]
def key(r):
    return r['model'],r['id'],r['language']
def families(rows):
    grouped=defaultdict(list)
    for r in rows: grouped[r['family']].append(r)
    need(len(grouped)==72,'wrong number of document families')
    for group in grouped.values():
        need(sorted(x['category'] for x in group)==['absent','answerable'],'invalid minimal pair')
    return grouped
def summarize_checks(p):
    f=rows(p,'fixtures.jsonl'); q=rows(p,'quality.jsonl'); s=rows(p,'speed.jsonl'); r=rows(p,'repeat.jsonl')
    need((len(f),len(q),len(s),len(r))==(144,1152,128,96),'unexpected record counts')
    byid={x['id']:x for x in f}
    need(len(byid)==len(f),'duplicate fixture id')
    families(f)
    for x in f:
        for lang in ('tr','en'):
            d=x[lang]
            need(digest(d['document'].encode())==d['sha256'],'fixture content hash mismatch')
    qm={key(x):x for x in q}
    need(len(qm)==len(q) and set(qm)=={(m,i,l) for m in MODELS for i in byid for l in ('tr','en')},'quality coverage or duplicate')
    need(len({key(x) for x in r})==len(r) and all(v==24 for v in Counter(x['model'] for x in r).values()),'repeat coverage')
    need({x['model'] for x in r}==MODELS.keys(),'wrong repeat model')
    for x in r:
        need(key(x) in qm and x['payload']==qm[key(x)]['payload'],'repeat prompt mismatch')
        need(x['error'] is None,'repeat runtime error')
    repeat_equal=sum(x['response']==qm[key(x)]['response'] for x in r)
    perf={v['id'] for v in f if v['perf']}
    found={(x['model'],x['id'],x['language'],x['arm'],x['repeat']) for x in s}
    need(len(found)==len(s) and found=={(m,i,l,a,n) for m in MODELS for i in perf for l in ('tr','en') for a in ('equal_text','equal_tokens') for n in (0,1)},'speed coverage')
    for x in q+r:
        document=byid[x['id']][x['language']]['document']; question=byid[x['id']][x['language']]['question']
        actual=x['payload'].get('prompt') or '\n'.join(t['content'] for t in x['payload']['messages'])
        need(document in actual and question in actual,'archived quality payload lacks fixture')
        need(x['mode']==MODELS[x['model']] and x['error'] is None,'invalid quality row')
    for x in s:
        need(x['error'] is None and x['ok'] and x['prompt_tokens']==len(x['input_ids'])==x['request_prompt_tokens'],'speed runtime/token mismatch')
        need(x['prompt_sha256']==digest(json.dumps(x['input_ids']).encode()),'speed input token hash mismatch')
        need(all(x.get(v) is not None and math.isfinite(x[v]) and x[v]>=0 for v in ('ttft_ms','latency_ms')),'invalid timing')
        need(x['latency_ms']>=x['ttft_ms'],'negative post-prefill duration')
        if x['arm']=='equal_text':
            need(x['equal_text_document']==byid[x['id']][x['language']]['document'],'wrong same-text document')
        else:
            need(x['prompt_tokens']==256,'wrong equal-token length')
    scored=[]
    for x in q:
        c=byid[x['id']]
        scored.append(dict(model=x['model'],language=x['language'],family=c['family'],category=c['category'],
                           decoy_hit=any(mention(folded(x['response']),d) for d in c['decoys']),
                           **classify(c,x['language'],x['response'],x['error'])))
    return scored,s,repeat_equal
RATES={'correct_value':('answerable',lambda r:r['status']=='correct_value'),
       'exact':('answerable',lambda r:r['exact']),
       'wrong_refusal':('answerable',lambda r:r['status']=='wrong_refusal'),
       'abstention':('absent',lambda r:r['status']=='abstention'),
       'false_positive':('absent',lambda r:r['status']=='unsupported_value'),
       'decoy_fp':('absent',lambda r:r['status']=='unsupported_value' and r['decoy_hit']),
       'decoy_wrong':('answerable',lambda r:r['status']=='wrong_or_unresolved' and r['decoy_hit']),
       'format_ok':(None,lambda r:r['format_ok']),
       'empty':(None,lambda r:r['status']=='empty')}
def cluster_bootstrap(rs,v):
    cat,pred=RATES[v]; pair=defaultdict(lambda:[0,0])
    for x in rs:
        if cat is None or x['category']==cat:
            pair[x['family']][0]+=pred(x)
            pair[x['family']][1]+=1
    pp=[pair[f] for f in sorted(pair)]
    k=sum(x[0] for x in pp); n=sum(x[1] for x in pp)
    rng=random.Random(17)
    def draw():
        sample=[rng.choice(pp) for _ in pp]
        return sum(x[0] for x in sample)/sum(x[1] for x in sample)
    d=sorted(draw() for _ in range(2000))
    return {'point':k/n,'lo':d[50],'hi':d[1949],'k':k,'n':n,'families':len(pp)}
def verify(p):
    verify_integrity(p)
    q,s,repeat_identical=summarize_checks(p)
    report=json.loads((p/'historical_metrics.json').read_text(encoding='utf-8'))
    need(len(report)==12,'historical metrics grid incomplete')
    need({(x['model'],x['language']) for x in report}=={(m,l) for m in MODELS for l in ('tr','en','all')},'wrong metrics grid')
    for metric in report:
        sub=[x for x in q if x['model']==metric['model'] and metric['language'] in ('all',x['language'])]
        for v in RATES:
            need(metric[v]==cluster_bootstrap(sub,v),'historical metric mismatch: '+str((metric['model'],metric['language'],v)))
    sm={}
    for m in MODELS:
        sm[m]={}
        for arm in ('equal_text','equal_tokens'):
            sm[m][arm]={}
            for l in ('tr','en','all'):
                rr=[x for x in s if x['model']==m and x['arm']==arm and l in ('all',x['language'])]
                sm[m][arm][l]={'n':len(rr),'input_tokens_median':median(x['prompt_tokens'] for x in rr),'ttft_ms_median':median(x['ttft_ms'] for x in rr)}
    return {'quality':len(q),'speed':len(s),'repeat':96,'repeat_identical':repeat_identical,
            'verified_metric_cells':len(report)*len(RATES),'speed_medians':sm,
            'content_accuracy':{e['model']:e['correct_value'] for e in report if e['language']=='all'}}
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--root',type=Path,default=HERE)
    print(json.dumps(verify(p.parse_args().root),ensure_ascii=False,indent=2))
