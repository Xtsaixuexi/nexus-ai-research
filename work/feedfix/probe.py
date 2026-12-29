from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import urllib.request
urls={'la':'https://github.com/ggml-org/llama.cpp/releases','py':'https://github.com/pytorch/pytorch/releases','gr':'https://github.com/getzep/graphiti/releases','gh':'https://github.com/karpathy/autoresearch/pulls','ii':'https://github.com/karpathy/autoresearch/issues','yt':'https://www.youtube.com/watch?v=rrvx-L2UjwE'}
def get(n):
 try:
  req=urllib.request.Request(urls[n],headers={'User-Agent':'Mozilla/5.0'})
  x=urllib.request.urlopen(req,timeout=12).read()
  Path('work/feedfix/',n+'.html').write_bytes(x)
  print(n,len(x),flush=True)
 except Exception as e:print(n,str(e))
with ThreadPoolExecutor(3) as t:list(t.map(get,urls))
