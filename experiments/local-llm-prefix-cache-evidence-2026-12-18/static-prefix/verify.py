import hashlib,json,statistics
from pathlib import Path
p=Path(__file__).resolve().parent
def load(n): return json.loads((p/n).read_text(encoding='utf-8-sig'))
for n,h in load('sha256.json').items():
 assert hashlib.sha256((p/n).read_bytes()).hexdigest()==h,n
rs=load('requests.json')
assert len(rs)==12
for r in rs:
 twin=[z for z in rs if (z['pair'],z['index'])==(r['pair'],r['index']) and z['mode']!=r['mode']]
 assert len(twin)==1 and twin[0]['prompt_sha256']==r['prompt_sha256']
 assert r['input_tokens']==2048 and r['output_tokens']==24
 assert (r['cache_n']==0 if r['mode']=='off' or r['phase']=='cold' else 1900<=r['cache_n']<2048)
for m in ('off','on'):
 for k in ('cold','warm'):
  a=[r for r in rs if r['mode']==m and r['phase']==k]
  assert len(a)==(2 if k=='cold' else 4)
  print(m,k,'n',len(a),{z:round(statistics.median(r[z] for r in a),3) for z in ('cache_n','ttft_ms','e2e_ms')})
