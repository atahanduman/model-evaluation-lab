import hashlib,json,pathlib,collections
p=pathlib.Path(__file__).resolve().parent
def read(name):return json.loads((p/name).read_text(encoding='utf-8-sig'))
def sha(name):return hashlib.sha256((p/name).read_bytes()).hexdigest()
c=read('cpu/protocol.json'); f=read('cpu/freeze.json'); g=read('cpu/gold.json'); fixtures=read('cpu/fixtures.json'); raw=read('model/raw.json'); d=read('model/complete.json'); mp=read('model/protocol.json')
assert len(g)==len(raw)==len(fixtures)==64 and {x['id'] for x in raw}==set(g)
for k in ('fixtures.json','gold.json'):assert sha('cpu/'+k)==f[k]
assert sha('cpu/freeze.json')==mp['source_freeze_sha256']
assert sha('cpu/actual.json')==read('cpu/actual-frozen.json')['actual.json']
assert sha('model/raw.json')==d['raw_sha256'] and d['n']==64
assert sha('model/plan.json')==mp['plan_sha256']
b=read('cpu/actual.json'); M=collections.Counter()
for x in raw:
 id=x['id']; y=g[id]; q=b['guarded'][id]; n=b['naive'][id]
 pred=x['response'].strip().rstrip('.').strip().lower()
 final='clarify' if q['action']=='none' and pred in {'calculate','clarify'} else q['action']
 a=y['action']
 M['qa']+=q['action']==a;M['na']+=n['action']==a
 M['qn']+=a!='calculate' and 'value' in q;M['nn']+=a!='calculate' and 'value' in n
 M['qv']+=a=='calculate' and q.get('value')==y['value'] and q.get('unit')==y['unit']
 M['nv']+=a=='calculate' and n.get('value')==y['value'] and n.get('unit')==y['unit']
 M['mr']+=pred==a;M['mf']+=final==a;M['extra_clarify']+=a=='none' and final=='clarify'
 M['actuate']+=final=='calculate' and q['action']!='calculate'
assert dict(M)==dict(qa=56,na=28,qn=0,nn=26,qv=16,nv=19,mr=37,mf=46,extra_clarify=10,actuate=0),M
print('PASS 64 aligned records, checksums, calculation rule measurements and model-gate results')

