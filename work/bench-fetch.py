from pathlib import Path
import concurrent.futures, html, re, time, json
from urllib.request import urlopen, Request
from urllib.error import HTTPError
VERSIONS=[
('huggingface/transformers','v5.27.0'),('openai/openai-agents-python','v0.28.0'),('vllm-project/vllm','v0.35.0'),('pytorch/pytorch','v2.16.0')]
path=Path('work/bench-cache');path.mkdir(exist_ok=True)
def collect(url):
 f=path/(url.split('github.com/')[-1].replace('/','_')+'.html')
 if f.exists():return f.read_text(encoding='utf8')
 for retry in range(2):
  try:
   with urlopen(Request(url,headers={'User-Agent':'AIIntel-Replay/1.0'}),timeout=16) as r:
    data=r.read().decode('utf8')
   f.write_text(data,encoding='utf8')
   return data
  except HTTPError as e:
   print(url,'http',e.code,flush=True);return ''
  except Exception as e:
   print(url,'network',e,flush=True);time.sleep(2)
 return ''
def ids(r,t):
 h=t.split('data-test-selector="body-content"')[-1].split('data-view-component="true" class="Box-footer')[0]
 ids=re.findall(' (?:href|data-hovercard-url)="(?:https://github.com)?/'+re.escape(r)+'/pull/(\\d+)(?:/hovercard|[#?][^"]*)?"',h)
 return list(dict.fromkeys(ids))
urls=[]
for r,v in VERSIONS:
 url='https://github.com/'+r+'/releases/tag/'+v;t=collect(url)
 ns=ids(r,t)
 if not ns:
  print(r,'FAIL',len(t));continue
 sample=[ns[i*(len(ns)-1)//15] for i in range(16)]
 print(r,len(ns),sample,flush=True)
 urls.extend('https://github.com/'+r+'/pull/'+num for num in sample)
with concurrent.futures.ThreadPoolExecutor(4) as e:
 for url,t in zip(urls,e.map(collect,urls)):
  print(url,len(t),'hasMerged',bool(re.search('"mergedTime":"20',t)),flush=True)
