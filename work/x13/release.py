from pathlib import Path
import hashlib,shutil,struct,zipfile,os,json
w=Path('work/x13')
orig=Path('outputs')
stage=w/'release'
base=stage/'观点帖工作室'
out=orig/base.name
zname='观点帖工作室-模板与48张竖图.zip'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def dims(p):return struct.unpack('>II',p.read_bytes()[16:24])
assert sha(out/'观点帖模板.html')=='1c8e56af0430b93b5dc49f6ef3f05a9a7ec369e1b3ebf32174b87b7b52fa83a1'
assert len(list((base/'X帖子').glob('*.png')))==48
assert len(list((base/'竖图').glob('*.png')))==48
for p in (base/'竖图').glob('*.png'):assert dims(p)==(1080,1440)
for p in (base/'X帖子').glob('*.png'):assert dims(p)[0]==1080 and dims(p)[1]>350
assert sorted(p.name for p in (out/'竖图').glob('*'))==sorted(p.name for p in (base/'竖图').glob('*'))
files=[p for p in base.rglob('*') if p.is_file()]
with zipfile.ZipFile(orig/zname) as z:
 for p in out.rglob('*'):
  if not p.is_file():continue
  assert p.read_bytes()==z.read(str(p.relative_to(orig)).replace('\\','/')), p
with zipfile.ZipFile(stage/zname,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=3) as z:
 for p in files:z.write(p,p.relative_to(stage))
with zipfile.ZipFile(stage/zname) as z:
 assert z.testzip() is None and len(z.namelist())==len(files)
shutil.copyfile(orig/zname,w/'v12-archive.zip')
def install(p,dest):
 tmp=dest.with_name(dest.name+'.updating')
 dest.parent.mkdir(exist_ok=True,parents=True)
 shutil.copyfile(p,tmp);assert sha(tmp)==sha(p)
 os.replace(tmp,dest)
for p in files:
 q=orig/p.relative_to(stage)
 if not q.exists() or sha(p)!=sha(q):install(p,q)
install(stage/zname,orig/zname)
print(len(files),'files', (orig/zname).stat().st_size, 'bytes')
print([str(p) for p in (out/'同帖三种版式').glob('*')])
print('verified',all(sha(orig/p.relative_to(stage))==sha(p) for p in files))

