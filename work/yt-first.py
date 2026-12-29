from concurrent.futures import ThreadPoolExecutor
import re, urllib.request, pathlib
def fetch(url):
 r=urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0'}),timeout=10)
 return r.read()
def test(s):
 url=s if s.startswith('https') else 'https://www.youtube.com/@'+s
 try:
  d=fetch(url)
  if not s.startswith('https'):
   id=re.search(rb'www.youtube.com/channel/(UC[A-Za-z0-9-_]{22})',d)[1].decode();url2='https://www.youtube.com/feeds/videos.xml?channel_id='+id
   print(s,id,flush=True)
   pathlib.Path('work/yt-'+s+'.html').write_bytes(d)
   d=fetch(url2)
  pathlib.Path('work/yt-'+s.replace('https://','').replace('/','_')+'.dat').write_bytes(d)
  print(s,len(d),str(d[:80]),re.findall(rb'(?:<published>|<pubDate>|<updated>)(.*?)<',d)[:4],flush=True)
 except Exception as e:print(s,repr(e),flush=True)
x='mu_li AIatMeta PyTorch DwarkeshPatel NoPriorsPodcast AndrejKarpathy OpenAI googledeepmind anthropic-ai lexfridman https://openai.com/news/rss.xml https://www.boson.ai/blog https://www.boson.ai/rss.xml https://deepmind.google/blog/rss.xml https://research.google/blog/rss/ https://ai.meta.com/blog/ https://www.anthropic.com/research https://www.anthropic.com/news https://pytorch.org/blog/feed/ https://www.dwarkesh.com/feed https://huggingface.co/blog/feed.xml https://blog.google/technology/ai/rss/ https://www.microsoft.com/en-us/research/feed/ https://www.anthropic.com/engineering'.split()
with ThreadPoolExecutor(max_workers=12) as ex:list(ex.map(test,x))
