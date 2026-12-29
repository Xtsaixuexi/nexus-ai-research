from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import json,sys,hashlib,urllib.request as req,time
ROOT=Path(__file__).resolve().parent
base='https://huggingface.co/'
models={'en':('BAAI/bge-small-en-v1.5','5c38ec7c405ec4b44b94cc5a9bb96e735b38267a'),'zh':('Xenova/bge-small-zh-v1.5','75c43b069aac4d136ba6bc1122f995fedcfd2781')}
source="https://raw.githubusercontent.com/patronus-ai/financebench/main/data/financebench_open_source.jsonl"
def file(u,f,sha=''):
 f.parent.mkdir(parents=True,exist_ok=True)
 if f.exists() and (not sha or hashlib.sha256(f.read_bytes()).hexdigest()==sha):return
 for attempt in range(3):
  try:
   with req.urlopen(req.Request(u,headers={'User-Agent':'Nexus-Research/1.0'}),timeout=55) as resp:
    raw=resp.read()
   if sha:assert hashlib.sha256(raw).hexdigest()==sha
   f.write_bytes(raw);print(f.name,len(raw),hashlib.sha256(raw).hexdigest(),flush=True);return
  except Exception as ex:print(f.name,str(ex)[:150],flush=True);time.sleep(2)
 raise ValueError(f.name)
def pull(lang):
 repo,rev=models[lang];dir=ROOT/lang
 api=json.load(req.urlopen(base+'api/models/'+repo+'/revision/'+rev+'?blobs=true',timeout=15))
 assert api['sha']==rev
 for name in ['tokenizer.json','onnx/model.onnx']:
  a=next(v for v in api['siblings'] if v['rfilename']==name);print(lang,a,flush=True)
  file(base+repo+'/resolve/'+rev+'/'+name,dir/Path(name).name,a.get('lfs',{}).get('sha256'))
with ThreadPoolExecutor(max_workers=3) as ex:
 ts=[ex.submit(file,source,ROOT/'finance.jsonl','a5a2aa673e573e55675fc3c0f9aa38c1cf59d2abc91edb077534f71f10a71877'),ex.submit(pull,'en'),ex.submit(pull,'zh')]
 for f in ts:
  try:f.result()
  except Exception as e:print(repr(e))

