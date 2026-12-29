import json,sys,shutil,zipfile,subprocess,tempfile
from pathlib import Path
from datetime import datetime
root=Path(__file__).resolve().parent.parent
v8=root/'work/v8'; out=root/'outputs'
sys.path.insert(0,str(v8/'radar'))
import refresh,benchmark
prev=refresh.prior(out/'AI情报工作台.html')
snap=refresh.prior(refresh.OUT)
data={refresh.key(r):r for r in snap['items']}
before={refresh.key(r):r for r in prev['items']}
assert all(k in data and data[k]['first']==r['first'] for k,r in before.items())
print('preserved',len(before),'known keys and first timestamps','current',len(data))
print('themes',len(snap['themes']),'archive',len(snap['items']),'recent',snap['live'])
print('PR state checks',snap['life']['attempted'],'errors',snap['life']['errors'])
assert refresh.render(snap)==refresh.OUT.read_text(encoding='utf8')
held=['公开交流记录.csv','AI关注清单.csv']
for f in held:shutil.copy2(out/f,v8/f)
assert (v8/'AI研究者与团队-关注清单和关系图.html').read_bytes()==(v8/'radar'/'network.html').read_bytes()
benchmark.as_csv(refresh.load('benchmark.json')['rows'],v8/'发版时间样本.csv')
files=[f.relative_to(v8) for f in sorted(v8.rglob('*')) if f.is_file() and '__pycache__' not in f.parts and f.suffix not in ('.zip','.pyc')]
assert all(f.suffix in {'.txt','.md','.html','.cmd','.csv','.py','.cjs','.js','.json','.css','.png'} for f in files)
assert set(f for f in (out/'radar').iterdir() if f.is_file() and not (v8/'radar'/f.name).exists())==set()
assert all((v8/f).is_file() for f in files)
zname='AI情报工作台-完整包.zip'
with zipfile.ZipFile(v8/zname,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
    for name in files:z.write(v8/name,arcname=name.as_posix())
folder=Path(tempfile.mkdtemp(prefix='release-check-',dir=root/'work'))
with zipfile.ZipFile(v8/zname) as z:
    assert not z.testzip()
    z.extractall(folder)
    assert all((folder/f).read_bytes()==(v8/f).read_bytes() for f in files)
subprocess.run([sys.executable,'-B','-X','utf8',str(folder/'radar/verify.py')],cwd=folder,check=True)
for f in [*files,Path(zname)]:
    if f.as_posix() not in held:
        (out/f).parent.mkdir(parents=True,exist_ok=True)
        shutil.copy2(v8/f,out/f)
    assert (v8/f).read_bytes()==(out/f).read_bytes()
print('PASS. Checked archive with',len(files),'files. Folder',folder,flush=True)
print([f.name for f in out.iterdir()])
