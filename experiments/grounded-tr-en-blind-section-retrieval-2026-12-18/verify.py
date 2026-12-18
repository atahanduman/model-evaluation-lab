import hashlib, json, pathlib
d=pathlib.Path(__file__).resolve().parent
def read(n): return json.loads((d/n).read_text(encoding='utf-8-sig'))
for manifest in ('frozen.json','rankings-frozen.json'):
    for path, value in read(manifest).items():
        assert hashlib.sha256((d/path).read_bytes()).hexdigest() == value, path
f,g,r=read('fixtures.json'),read('gold.json'),read('rankings.json')
assert len(f)==len(g)==len(r)==48
assert len({(row['family'],row['lang']) for row in f})==48
for arm, expected in [('overlap',(8,0,16,11,16)),('bm25',(1,0,16,8,16))]:
    n={}
    for tag,k in [('single',3),('conflict',3),('single',5),('conflict',5)]:
        rows=[(g[key]['required'],[x['id'] for x in r[key][arm][:k]]) for key in g if g[key]['stratum']==tag]
        assert len(rows)==16
        n[tag,k]=sum(set(gold).issubset(pred) for gold,pred in rows)
    missing=[key for key in g if g[key]['stratum']=='absent' or not g[key]['required']]
    assert len(missing)==16
    assert (*n.values(),sum(r[key][arm][0]['score']>0 for key in missing))==expected
print('PASS: frozen artifact hashes and paired retrieval counts')

