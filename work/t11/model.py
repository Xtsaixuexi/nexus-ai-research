from pathlib import Path
import requests,tarfile
w=Path(__file__).parent
m='kokoro-multi-lang-v1_1'
dest=w/(m+'.tar.bz2')
if not dest.exists() or dest.stat().st_size!=364855331:
 with requests.get('https://github.com/k2-fsa/sherpa-onnx/releases/download/tts-models/'+dest.name,stream=True,timeout=100) as r:
  r.raise_for_status()
  with dest.open('wb') as out:
   for chunk in r.iter_content(1024*1024):out.write(chunk)
print(dest.stat().st_size,flush=True)
with tarfile.open(dest,mode='r:bz2') as ar: ar.extractall(w,filter='data')
print([p.name for p in (w/m).iterdir()])

