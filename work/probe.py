from concurrent.futures import ThreadPoolExecutor
import re,urllib.request,json
urls=['https://ai.meta.com/research/publications/','https://www.jiqizhixin.com/rss','https://www.solidot.org/index.rss','https://www.leiphone.com/feed','https://36kr.com/feed','https://www.infoq.cn/feed','https://www.oschina.net/news/rss','https://www.jiqizhixin.com/','https://www.boson.ai/blog','https://www.latent.space/feed','https://magazine.sebastianraschka.com/feed','https://simonwillison.net/atom/everything/','https://huggingface.co/api/papers/2612.29403','https://openreview.net/','https://www.interconnects.ai/feed','https://openai.com/news/rss.xml','https://www.deeplearning.ai/the-batch/','https://www.anthropic.com/engineering','https://github.com/karpathy.atom','https://github.com/mli.atom','https://github.com/facebookresearch.atom','https://github.com/facebookresearch/Mini-Frontier-Lab/issues']
def check(spec):
 idx,url=spec
 try:
  r=urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0'}),timeout=10)
  raw=r.read().decode(errors='replace')
  open('work/sample'+str(idx)+'.txt','w',encoding='utf8').write(raw)
  print(idx,r.status,len(raw),url, re.findall(r'<title>(.*?)</title>',raw)[:2], re.findall(r'<pubDate>(.*?)</pubDate>',raw)[:1],flush=True)
 except Exception as e: print(url,str(e),flush=True)
with ThreadPoolExecutor(9) as t:list(t.map(check,enumerate(urls)))
