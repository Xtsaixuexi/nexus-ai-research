import json,sys,shutil,zipfile,subprocess,tempfile
from pathlib import Path
from datetime import datetime
root=Path(__file__).resolve().parent.parent
v2=root/'work/v2'; out=root/'outputs'
sys.path.insert(0,str(v2/'radar'))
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
held=['公开交流记录.csv','AI关注清单.csv','AI研究者与团队-关注清单和关系图.html']
for f in held:shutil.copy2(out/f,v2/f)
assert (v2/held[-1]).read_bytes()==(v2/'radar'/'network.html').read_bytes()
benchmark.as_csv(refresh.load('benchmark.json')['rows'],v2/'发版时间样本.csv')
files=[Path(f) for f in [*held,'AI情报工作台.html','使用说明.txt','更新情报.cmd','离线自检.cmd','项目说明.md','发版时间样本.csv']]
include="""benchmark.json benchmark.md benchmark.py benchmark_tests.py bias.js cases.json desk.css desk.js echoes.py evidence.py extra.py ghfeed.py life_tests.py lifecycle.py metrics.js network.html panel.html refresh.py repos.json researchfeed.py researchfeeds.json test_bias.cjs test_echoes.py test_feedquality.py test_metrics.cjs test_pipeline.py test_retention.py test_window.py top.html verify.py webfeed.py webfeeds.json window.py"""
files += [Path('radar')/p for p in include.split()]
assert all((v2/f).is_file() for f in files)
zname='AI情报工作台-完整包.zip'
with zipfile.ZipFile(v2/zname,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
    for name in files:z.write(v2/name,arcname=name.as_posix())
folder=Path(tempfile.mkdtemp(prefix='release-check-',dir=root/'work'))
with zipfile.ZipFile(v2/zname) as z:
    assert not z.testzip()
    z.extractall(folder)
    assert all((folder/f).read_bytes()==(v2/f).read_bytes() for f in files)
subprocess.run([sys.executable,'-B','-X','utf8',str(folder/'radar/verify.py')],cwd=folder,check=True)
for f in [*files,Path(zname)]:
    if f.as_posix() not in held:
        shutil.copy2(v2/f,out/f)
    assert (v2/f).read_bytes()==(out/f).read_bytes()
print('PASS. Checked archive with',len(files),'files. Folder',folder,flush=True)
print([f.name for f in out.iterdir()])
