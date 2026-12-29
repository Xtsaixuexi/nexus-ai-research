from concurrent.futures import ThreadPoolExecutor
import re,urllib.request
urls='https://www.boson.ai https://karpathy.ai/ https://www.dwarkesh.com https://www.nopriors.com https://pytorch.org https://www.astonzhang.com https://www.mli.me https://deepmind.google/ https://www.anthropic.com https://ai.meta.com/ https://huggingface.co/bosonai https://www.youtube.com/@AIatMeta https://openai.com https://huggingface.co https://ai.meta.com/research/ https://www.youtube.com/@PyTorch'.split()
def check(url):
 try:
  r=urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0'}),timeout=10)
  raw=r.read().decode(errors='replace')
  links=list(dict.fromkeys(re.findall(r'https?://(?:www\.)?(?:twitter\.com|x\.com|youtube\.com)/(?:channel/|c/)?[a-zA-Z0-9_@.-]+',raw)))
  print(url,r.status, re.findall(r'<title>(.*?)</title>',raw)[:1],links[:15],flush=True)
 except Exception as e: print(url,str(e),flush=True)
with ThreadPoolExecutor(10) as t:list(t.map(check,urls))
