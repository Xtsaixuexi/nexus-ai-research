from pathlib import Path
import json,sys
w=Path(__file__).resolve().parent
h=w.parents[1]/'outputs/radar'
sys.path.insert(1,str(h))
import bge_analysis as a,front_bge as b,refresh
raw=a.read(w/'raw.json')
snap=refresh.prior(refresh.OUT)
assert raw['stamp']==snap['stamp']
doc=a.archive(h.parent,snap,raw['rows'],raw['q'],raw['scores'],raw['stats'])
(w/'bge_analysis.json').write_text(json.dumps(doc,ensure_ascii=False,allow_nan=False,separators=(',',':')),encoding='utf8')
r=a.summarize(doc)
print({k:v for k,v in r.items() if k not in ('groups','topics')})
for gr in r['groups']:print({k:v for k,v in gr.items()if k!='cases'})
print(a.signature(h.parent,snap)==doc['signature'])
