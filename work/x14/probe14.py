import importlib.util,concurrent.futures,urllib.request, re
from pathlib import Path
print([importlib.util.find_spec(k)!=None for k in ['bs4','requests','lxml','httpx']])
def getkv(v):
 k,url=v
 try:
  data=urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0'}),timeout=18).read();Path('work/x14/'+k+'.html').write_bytes(data)
  s=data.decode('utf8','replace')
  m=re.search(r'((?:x|twitter).com/\w+/status/\d+)',s)
  print(k,len(s),len(set(re.findall('status/[0-9]+',s))),s[(m.start()-140 if m else 0):(m.end()+210 if m else 130)])
 except Exception as e: print(k,e)
with concurrent.futures.ThreadPoolExecutor(5) as ex:
 list(ex.map(getkv,{'wa21':'https://whatisthelatest.ai/top-10/2026-12-21/','wa19':'https://whatisthelatest.ai/top-10/2026-12-19/','ka':'https://xoutlier.com/u/karpathy','geek19':'https://geekxiao.com/ai-daily-report-2026-12-19/en/','xai':'https://xpaiming.com/en/daily?date=2026-12-18','win19':'https://app.winterresearch.com/b/ai/archive/2026-12-19.html','openai':'https://xoutlier.com/u/OpenAI','aix':'https://aicoder.com/zh/news','fx':'https://api.fxtwitter.com/boson_ai/status/2128304268134199645','embed':'https://publish.twitter.com/oembed?url=https://twitter.com/boson_ai/status/2128304268134199645&omit_script=true'}.items()))

