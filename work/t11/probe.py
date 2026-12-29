import requests,concurrent.futures as con
def get(h):
 try:
  r=requests.get(h,timeout=14,stream=True)
  print(h[:120],r.status_code,r.headers.get("content-length"),r.url.split("/")[2],flush=True)
  if h.endswith('models') or '/api/' in h:
   print([e.get("rfilename",e.get('id'))for e in r.json().get('siblings',[])][:28] if type(r.json())==dict else [e['id'] for e in r.json()][:12],flush=True)
  r.close()
 except Exception as e: print(str(e)[:180])
urls=['https://github.com/k2-fsa/sherpa-onnx/releases/download/tts-models/kokoro-multi-lang-v1_1.tar.bz2','https://huggingface.co/api/models/csukuangfj/kokoro-multi-lang-v1_1','https://huggingface.co/api/models?search=kokoro-multi-lang-v1_1','https://github.com/k2-fsa/sherpa-onnx/releases/download/tts-models/vits-melo-tts-zh_en.tar.bz2','https://huggingface.co/api/models/csukuangfj/vits-melo-tts-zh_en','https://huggingface.co/api/models/hexgrad/Kokoro-82M-v1.1-zh','https://github.com/k2-fsa/sherpa-onnx/releases/download/tts-models/kokoro-multi-lang-v1_1-int8.tar.bz2']
with con.ThreadPoolExecutor(max_workers=6) as ex:list(ex.map(get,urls))
