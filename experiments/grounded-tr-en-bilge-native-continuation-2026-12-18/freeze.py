import json,hashlib,random
from pathlib import Path
p=Path(__file__).parent
F=[];G={}
rows=[
('closed','In winter, you can often see snow falling from the','K\u0131\u015f\u0131n kar taneleri g\u00f6ky\u00fcz\u00fcnden yere', ['sky','clouds'],['d\u00fc\u015fer','iner','ya\u011far']),
('closed','The sun rises in the east and sets in the','G\u00fcne\u015f do\u011fudan do\u011far ve bat\u0131dan',['west'],['batar']),
('closed','A triangle has three sides; a square has','\u00dc\u00e7genin \u00fc\u00e7, karenin ise',['four','4'],['d\u00f6rt','4']),
('closed','The day after Monday is','Pazartesiden sonraki g\u00fcn',['tuesday'],['sal\u0131','sal\u0131d\u0131r']),
('closed','An adult human typically has two eyes and one','Bir insan\u0131n genellikle iki g\u00f6z\u00fc ve bir',['nose','mouth','head'],['burnu','a\u011fz\u0131','ba\u015f\u0131','kafas\u0131']),
('digits','Sequence: 14, 15, 16,','Dizi: 14, 15, 16,',['17'],['17']),
('digits','Even numbers: 22, 24, 26,','\u00c7ift say\u0131lar: 22, 24, 26,',['28'],['28']),
('identifier','Ordered row IDs: PX-014, PX-015, PX-016,','S\u0131ral\u0131 sat\u0131r kimlikleri: PX-014, PX-015, PX-016,',['px-017'],['px-017']),
('open','When the workshop doors opened before dawn,','At\u00f6lyenin kap\u0131lar\u0131 g\u00fcn do\u011fmadan a\u00e7\u0131ld\u0131\u011f\u0131nda,',[],[]),
('open','She put the old map down on the kitchen table and','Eski haritay\u0131 mutfak masas\u0131na b\u0131rakt\u0131 ve',[],[])]
for i,(kind,en,tr,e,t) in enumerate(rows):
 for l,text,key in [('en',en,e),('tr',tr,t)]:
  rid=f'pc{i+1:02d}-{l}';F.append(dict(id=rid,prompt=text,stop='no_stop'));G[rid]=dict(kind=kind,lang=l,key=key)
random.Random(1861491).shuffle(F)
def w(n,x):(p/n).write_text(json.dumps(x,ensure_ascii=True,indent=2)+'\n')
def h(n):return hashlib.sha256((p/n).read_bytes()).hexdigest()
w('plan.json',F);w('gold.json',G)
w('protocol.json',dict(plan_sha256=h('plan.json'), gold_sha256=h('gold.json'),runner_sha256=h('study.py'),scorer_sha256=h('scorer.py'),capture_sha256=h('capture.py'),n=20,description='20 prompts/model, no instruction, no demonstrations, no newline stop, 12-token max. Closed clauses evaluated by first Unicode word against predeclared plausible completions; lists use first identifier/number. Closed accepted vocabulary not exhaustive; open prose unscored. Capture SSE first emitted text and stop_type; no logits, no tokenizer runtime fault attribution.'))
