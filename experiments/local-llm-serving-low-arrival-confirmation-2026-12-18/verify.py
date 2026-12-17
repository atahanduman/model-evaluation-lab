import hashlib,json,re,statistics
from pathlib import Path
here=Path(__file__).resolve().parent
def load(n): return json.loads((here/n).read_text(encoding='utf-8-sig'))
def sha(n): return hashlib.sha256((here/n).read_bytes()).hexdigest()
for n,h in load("sha256.json").items(): assert sha(n)==h,n
rows=load("requests.json")
p=load("protocol.json")["protocol"]
assert len(rows)==12 and p["interarrival_s"]==24.0
for arm in ("short","document"):
 rr=[r for r in rows if r["arm"]==arm]
 assert len(rr)==6
 for r in rr:
  k=p[arm]
  assert r["status"]==200 and r["prompt_tokens"]==k["tokens"] and r["tokens"]==p["output_tokens"]
  assert r["cached_tokens"] in (0,None) and r["scheduled_s"]==24*r["index"]
  assert 0<=r["offered_s"]-r["scheduled_s"]<=.12
  assert r["slo"]==(r["ttft_ms"]<=k["ttft_ms"] and r["e2e_ms"]<=k["e2e_ms"])
 for j in range(2):
  rs=sorted((r for r in rr if r["repeat"]==j),key=lambda r:r["index"])
  assert len(rs)==3 and all(x["finish_s"]<y["offered_s"] for x,y in zip(rs,rs[1:]))
 print(arm, "median TTFT",round(statistics.median(r["ttft_ms"] for r in rr),3),"median E2E",round(statistics.median(r["e2e_ms"] for r in rr),3),"SLO",sum(r["slo"] for r in rr),"/",len(rr))
