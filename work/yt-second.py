from concurrent.futures import ThreadPoolExecutor
import re,urllib.request, pathlib
def check(t):
 f,i=t
 url=(f'https://www.youtube.com/xml/feeds/videos.xml?channel_id={i}' if i else f'https://www.youtube.com/@{f}/videos')
 try:
  r=urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0'}),timeout=12)
  d=r.read()
  pathlib.Path('work/yt-'+f+('.alt' if i else '.videos')).write_bytes(d)
  print(f, bool(i),r.geturl(),len(d),d[:80])
 except Exception as e:print(f,bool(i),str(e))
tasks=[]
for f in ['PyTorch','AIatMeta','googledeepmind','lexfridman','NoPriorsPodcast','AndrejKarpathy','mu_li']:
 id=re.search(rb'www.youtube.com/channel/(UC[A-Za-z0-9-_]{22})',pathlib.Path('work/yt-'+f+'.html').read_bytes())[1].decode()
 tasks.extend([(f,id),(f,'')])
with ThreadPoolExecutor(6) as p:list(p.map(check,tasks))
