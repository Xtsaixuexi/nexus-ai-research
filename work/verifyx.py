import urllib.request, re
from concurrent.futures import ThreadPoolExecutor
def get(addr):
 try:
  a=urllib.request.urlopen(urllib.request.Request(addr,headers={'User-Agent':'Mozilla/5.0'}),timeout=10).read().decode(errors='ignore')
  print(addr,[x for x in re.findall(r'.{0,34}(?:1922744035913130127|2128304268134199645|1956027795051831584|1956029421602623787|1947738722629492780|mli65).{0,44}',a,re.I)][:4])
 except Exception as e:print(addr,str(e))
with ThreadPoolExecutor(8) as p:list(p.map(get,['https://hotwired.news/voiceai/weeks/2026-W49/','https://www.techmeme.com/250515/h0725','https://ethanbholland.com/2025/08/15/multimodal-ai-news-week-ending-08-15-2025/','https://directory.libsyn.com/episode/index/show/eb8db28e-503a-471d-a9c6-2b39a3434c0d/id/37543550','https://www.crunchbase.com/person/mu-li-afe2']))
