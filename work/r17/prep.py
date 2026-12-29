import json,hashlib,shutil
from pathlib import Path
w=Path('work/r17')
out=w/'stage'
orig=Path('outputs')
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
files=[p for p in orig.rglob('*')if p.is_file() and p.suffix not in ['.zip','.pyc'] and '__pycache__'not in p.parts]
d={}
for p in files:
 name=p.relative_to(orig)
 t=out/name;t.parent.mkdir(parents=True,exist_ok=True)
 shutil.copyfile(p,t);d[name.as_posix()]=sha(t)
(w/'manifest.json').write_text(json.dumps(d,ensure_ascii=False),encoding='utf8')
print(len(files),'files',flush=True)



