import hashlib,json,pathlib,collections
d=pathlib.Path(__file__).resolve().parent
def get(n): return json.loads((d/n).read_text(encoding='utf-8-sig'))
def sha(n): return hashlib.sha256((d/n).read_bytes()).hexdigest()
res=get('result.json'); p=get('protocol.json'); raw=get('requests.json')
assert res['protocol_sha256']==sha('protocol.json') and res['requests_sha256']==sha('requests.json')
assert len(raw)==32 and len({(r['arm'],r['repeat'],r['index']) for r in raw})==32
g=collections.defaultdict(collections.Counter)
for r in raw:
    q=p[r['profile']]
    assert r['profile']==p['profiles'][r['index']]
    assert r['scheduled_s']==p['interarrival_s']*r['index']
    verified=r['status']==200 and r['ttft_ms']<=q['ttft_ms'] and r['e2e_ms']<=q['e2e_ms']
    assert bool(r['slo'])==verified
    a=g[r['arm'],r['profile']]; a['offered']+=1; a[str(r['status'])]+=1; a['slo']+=verified
for arm in ['shared','class-routing']:
    for name, want in [('short',(10,6,4,0)),('document',(6,6,0,0))]:
        a=g[arm,name]; assert tuple(a[k] for k in ['offered','200','429','slo'])==want
assert sum(a['200']+a['429'] for a in g.values())==len(raw)
print('PASS: 32 all-offer outcomes, equal trace, SLO numerators, artifact hashes')

