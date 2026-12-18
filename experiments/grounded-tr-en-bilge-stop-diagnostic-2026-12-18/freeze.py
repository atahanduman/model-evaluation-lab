import hashlib,json,random,re
from pathlib import Path
p=Path(__file__).parent
def w(n,x): (p/n).write_text(json.dumps(x,ensure_ascii=True,indent=2)+'\n')
def h(n):return hashlib.sha256((p/n).read_bytes()).hexdigest()
F=[];G={}
# Four code families and four numeric, bilingual, with/without early newline.
for i,(v,other) in enumerate([('ZY-8549',''),('WF-2635',''),('HK-7352',''),('VM-5418',''),('71','26'),('84','37'),('39','58'),('63','17')]):
 for j,l in enumerate(('en','tr')):
  if i<4:
   text=(f'Copy the exact value once, without explanation.\nValue: {v}\nCopy:',f'De\u011feri hi\u00e7 de\u011fi\u015ftirmeden bir kez yaz, a\u00e7\u0131klama ekleme.\nDe\u011fer: {v}\nKopya:')[j]
  else:
   text=(f'Record: reserve units {other}; active units {v}.\nGive only the number of active units.\nAnswer:',f'Kay\u0131t: yedek birim say\u0131s\u0131 {other}; etkin birim say\u0131s\u0131 {v}.\nYaln\u0131zca etkin birim say\u0131s\u0131n\u0131 yaz.\nYan\u0131t:')[j]
  for stop in ('newline','no_stop'):
   rid=f'bdiag{i}-{l}-{stop}'
   F.append(dict(id=rid,prompt=text,stop=stop))
   G[rid]=dict(kind='copy' if i<4 else 'number',lang=l,stop=stop,value=v)
random.Random(181285).shuffle(F)
w('plan.json',F);w('gold.json',G)
w('protocol.json',dict(plan_sha256=h('plan.json'),gold_sha256=h('gold.json'),runner_sha256=h('study.py'),scorer_sha256=h('scorer.py'),stop_capture_sha256=h('capture.py'),n=32,windows=16,design='Same prompt and model settings except newline stop on/off within case. 8 synthetic families x 2 languages x 2 stop settings, per model. No examples/answer suffix; value occurs in source by necessity. Single distinct target or distractor-shaped atom for content, strict trim exact, blank/default zero separately. Server-provided stop type only.'))
