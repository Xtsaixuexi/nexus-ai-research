from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from urllib.request import Request,urlopen
import json, re, datetime as dt,time,sys
W=Path('work/x14')
(W/'fx').mkdir(exist_ok=True)
(W/'emb').mkdir(exist_ok=True)
pat=r'https?://(?:www\.)?(?:twitter|x)\.com/([A-Za-z_0-9]+)/status/(\d{18,20})'
def get(url,p):
 if p.is_file():return p.read_text(encoding='utf8')
 try:
  with urlopen(Request(url,headers={'User-Agent':'Mozilla/5.0'}),timeout=12) as r:s=r.read().decode('utf8')
  if p.suffix=='.json':json.loads(s)
  p.write_text(s,encoding='utf8')
  return s
 except Exception as e:print(type(e).__name__,p.stem,str(e)[:80],flush=True);return ''
def date(k):
 return dt.datetime.fromtimestamp((((int(k)>>22)+1288834974657)/1000),dt.timezone.utc).isoformat()[:10]
def norm(a,k):return 'https://x.com/'+a+'/status/'+k
def one(item):
 a,k=item
 return get('https://api.fxtwitter.com/'+a+'/status/'+k,W/'fx'/(k+'.json'))
def emb(item):
 a,k=item
 return get('https://publish.twitter.com/oembed?url=https://twitter.com/'+a+'/status/'+k+'&omit_script=true',W/'emb'/(k+'.json'))
def pool(f,args,th=4):
 with ThreadPoolExecutor(th) as ex:
  for _ in ex.map(f,args):pass
def page(t):
 src,d=t;ds='2026-12-%02d'%d
 url={'wa':'https://whatisthelatest.ai/top-10/'+ds+'/','geek':'https://geekxiao.com/ai-daily-report-'+ds+'/en/','win':'https://app.winterresearch.com/b/ai/archive/'+ds+'.html'}[src]
 txt=get(url,W/f'{src}{d}.html')
 return url,txt
def pages(tasks):
 seen={}
 pool(page,tasks,3)
 for t in tasks:
  url,s=page(t)
  for a,k in re.findall(pat,s):
   if date(k)<'2026-12-01' or date(k)>'2026-12-22' or a=='i':continue
   x=seen.setdefault(k,dict(a=a,sources=[]))
   if url not in x['sources']:x['sources'].append(url)
 return seen
def items(s):return list(dict.fromkeys(re.findall(pat,s)))
if __name__=='__main__':
 if sys.argv[1]=='pages':
  data=pages([(src,n) for src in ('wa','geek') for n in range(22,0,-1)])
  (W/'pool.json').write_text(json.dumps(data),encoding='utf8')
  print('pool',len(data),flush=True)
 elif sys.argv[1]=='add':
  ss=(W/'more.txt').read_text(encoding='utf-8-sig')
  x=items(ss);print('fetch',len(x),flush=True);pool(one,x)
 elif sys.argv[1]=='emb':
  pool(emb,items((W/'e.txt').read_text(encoding='utf-8-sig')))

