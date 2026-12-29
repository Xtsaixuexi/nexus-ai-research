import sys,json,re
from get import W,date,pat,norm,items
from pathlib import Path
from bs4 import BeautifulSoup as Soup
import collections
qs={
'金融研究':'Financial analysis AI agents, investment research, interpreting financial statements, digging into company filings, spreadsheets, checking earnings data for hallucinations.',
'算力生意':'Capital spending, cash flow, financing risks, electricity and GPU rental prices, utilization of AI data centers and AI infrastructure investment.',
'低算力研究':'I have only one consumer GPU or a laptop. How can I study AI using open weight models like Meta, small models, quantization, local inference and low cost training?',
'自动科研':'AI for science, autonomous research, hypothesis testing, machine learning experiments, evaluation benchmarks, measuring progress, testing and reproducing scientific results.',
'编程与智能体':'AI programming assistants, coding agent tools for software engineers, test driven development, code review, how to check autonomous agent mistakes.',
'人生与未来':'Advice for people starting their career and PhD students, how to pick meaningful research, learning, failure, human judgment, motivation, future of jobs in the AI era.'}
def dumps(o,n):(W/n).write_text(json.dumps(o,ensure_ascii=False,indent=1),encoding='utf8')
D=json.loads((W/'pool.json').read_text(encoding='utf8'))
for n in range(22,0,-1):
 for key,selector in [('wa','a.t10-open'),('geek','a.aid-grid-title')]:
  doc=Soup((W/f'{key}{n}.html').read_text(encoding='utf8'),'html.parser')
  for a in doc.select(selector):
   m=re.search(pat,a['href'])
   if not m or m[2] not in D:continue
   b=D[m[2]];p=a.parent if key=='geek' else a.parent.parent
   if key=='wa':
    if 'met' not in b:b['met']=[t.get_text(strip=True)for t in p.select('.t10-m b')];b['day']=n
    b['why']=p.select_one('.t10-why').get_text(strip=True)
   else:b['sum']=a.get_text(' ',strip=True)+' '+p.select_one('.aid-grid-sum').get_text(' ',strip=True)
for k,b in D.items():
 b['url']=norm(b['a'],k);b['date']=date(k);b['desc']=b.get('why') or b.get('sum','')
for a,k in items((W/'more.txt').read_text(encoding='utf-8-sig')):
 if k in D:continue
 p=W/'fx'/(k+'.json')
 if not p.is_file():continue
 t=json.loads(p.read_text(encoding='utf8')).get('tweet')
 if t and t['text']:D[k]={'a':a,'url':norm(a,k),'date':date(k),'desc':t['text'][:1000],'sources':['https://api.fxtwitter.com/'+a+'/status/'+k]}
ds={k:x for k,x in D.items()if x['desc']};print('data',len(D),len(ds),flush=True)
dumps(ds,'desc.json')
sys.path[:0]=[str(Path('work/b9/deps').resolve()),str(Path('outputs/radar').resolve())]
from financebench import Encoder,MODELS
import numpy as np
bge=Encoder('en',Path('work/b9'),4)
vec,starts=bge.encode([x['desc'] for x in ds.values()],False)
mat=bge.encode(list(qs.values()),True)[0]
cos=np.maximum.reduceat(mat@vec.T,starts,axis=1)
assert cos.shape==(len(qs),len(ds))
for i,(k,x) in enumerate(ds.items()):
 x['scores']={q:round(float(cos[j,i]),6) for j,q in enumerate(qs)}
dumps(qs,'qs.json')
dumps(ds,'rank.json')
out=[];want={}
for q in qs:
 out.append('\n'+q)
 for i,(k,d) in enumerate(sorted(ds.items(),key=lambda z:-z[1]['scores'][q])[:12]):
  out.append(k+' '+d['date'][-2:]+' '+d['a']+' '+str(d.get('met',[''])[0])+' '+d['desc'][:108].replace('\n',' '))
  if i<6:want[k]=d
(W/'pick.txt').write_text('\n'.join(out),encoding='utf8')
print('picks',len(want),flush=True)
from get import pool,one
pool(one,[(x['a'],k)for k,x in want.items()],3)

