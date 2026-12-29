from urllib.request import Request,urlopen
from pathlib import Path
import concurrent.futures as fut, json,re
prj=['huggingface/transformers','openai/openai-agents-python','vllm-project/vllm','mem0ai/mem0','pytorch/pytorch']
urls=[('api-versions','https://api.github.com/repos/huggingface/transformers/releases/latest'),('api-pr','https://api.github.com/repos/huggingface/transformers/pulls/51678'),('pr','https://github.com/huggingface/transformers/pull/51678'),('rel','https://github.com/huggingface/transformers/releases/tag/v5.26.0')]
urls.extend(('versions'+str(i),'https://github.com/'+p+'/releases') for i,p in enumerate(prj))
def go(a):
 slug,url=a;path=Path('work/bench-'+slug+'.txt')
 try:
  if not path.exists():
   h=urlopen(Request(url,headers={'User-Agent':'AIIntel-Replay/1.0'}),timeout=15);data=h.read().decode();path.write_text(data,encoding='utf8')
   print(a, h.status,len(data), h.headers.get('x-ratelimit-remaining'))
  data=path.read_text(encoding='utf8')
  if slug.startswith('versions'):print(url, re.findall('/releases/tag/([^"<>#? /]+)',data)[:12])
  elif slug=='pr':
   for x in ['createdAt','mergedAt','merged_at','created_at','openedAt','closedAt','merged this pull','title class','issue-body','discussion_r','application/json']:
    print(x,data.count(x),re.findall('.{0,45}'+x+'.{0,45}',data)[:2])
   print(re.findall('.{0,100}<relative-time.{0,80}',data)[:10])
 except Exception as e:print(a,e)
with fut.ThreadPoolExecutor(4) as e:list(e.map(go,urls))
