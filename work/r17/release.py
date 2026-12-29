from pathlib import Path
import sys,hashlib,os,zipfile,shutil,json
w=Path(__file__).resolve().parent
out=w.parent.parent/'outputs';stage=w/'stage'
manifest=json.loads((w/'manifest.json').read_text(encoding='utf8'))
def paths():
 for p in sorted(stage.rglob('*')):
  if p.is_file()and p.suffix not in {'.zip','.pyc'} and '__pycache__'not in p.parts:
   yield p.relative_to(stage).as_posix()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()if p.exists()else None
files=list(paths())
assert not set(manifest)-set(files)
def delta():
 return {k:sha(stage/k) for k in files if manifest.get(k)!=sha(stage/k)}
def validate(changed):
 for k,h in changed.items():
  if sha(out/k)not in (h,manifest.get(k)):raise ValueError('output changed during staging: '+k)
def archive():
 dest=w/'deliver.zip'
 with zipfile.ZipFile(dest,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=4)as z:
  for k in files:
   assert '.writing.' not in k and '.previous.' not in k and '.publishing'not in k
   z.write(stage/k,k,compress_type=zipfile.ZIP_STORED if Path(k).suffix.lower()in ('.png','.jpg','.mp3','.ogg','.mp4')else zipfile.ZIP_DEFLATED)
 with zipfile.ZipFile(dest)as z:
  assert z.namelist()==files
  assert z.testzip()==None
  for k in files:
   if k.endswith(('.cmd','.html','.md','.json','.py','.js','.css','.txt')):assert z.read(k)==(stage/k).read_bytes()
 print(len(files),'files, verified',round(dest.stat().st_size/(1024*1024),2),'MiB',flush=True)
 return dest
changed=delta()
print(len(changed),'changes',flush=True)
validate(changed)
if '--go' in sys.argv:
 target='AI情报工作台-完整包.zip'
 ready=archive()
 validate(changed)
 changes=list(changed)+[target];backup=w/'rollback';backup.mkdir(exist_ok=True)
 done=[]
 try:
  for k in changes:
   dst=out/k;orig=stage/k if k!=target else ready;back=backup/k;tmp=w/'active.part'
   dst.parent.mkdir(parents=True,exist_ok=True)
   if dst.exists():
    back.parent.mkdir(parents=True,exist_ok=True)
    shutil.copyfile(dst,back)
   shutil.copyfile(orig,tmp)
   if k!=target and sha(dst)not in (changed[k],manifest.get(k)):raise ValueError('concurrent edit '+k)
   os.replace(tmp,dst);done.append(k)
  for k in files:
   assert sha(out/k)==sha(stage/k),k
  assert sha(out/target)==sha(ready)
  print('ALL RELEASED',len(done),'verified',flush=True)
 except BaseException:
  for k in reversed(done):
   if (backup/k).exists():shutil.copyfile(backup/k,out/k)
   elif k in changed and sha(out/k)==changed[k]:(out/k).unlink()
  raise

