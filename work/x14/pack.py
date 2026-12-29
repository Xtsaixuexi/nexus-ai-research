from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
import csv,struct,json,shutil
w=Path('work/x14');d=w/'stage'/'X热帖Benchmark';out=Path('outputs')/d.name
f=json.loads((w/'data.json').read_text('utf8'))
assert len({x['id'] for x in f['raw']})==72
assert len(f['art'])==16 and len(f['posts'])==36 and len(f['pairs'])==9
assert len([x for x in f['posts'].values()if x['hot']=='高热'])==18
assert len([x for x in f['posts'].values()if x['date']>='2026-12-16'])==16
assert all(x['id']in {k[0] for k in f['candidates']}for x in f['raw'])
assert len({x[0]for x in f['candidates']})==679
assert all(len(z[3])==6 and min(z[3])>-1 and max(z[3])<1 for z in f['candidates'])
for folder in ['黑底短帖','竖图']:
 images=list((d/folder).glob('*png'))
 assert len(images)==16
 for p in images:
  width,h=struct.unpack('>II',p.read_bytes()[16:24]);assert width==1080 and (h==1440 if folder=='竖图' else 400<h<2000)
for i,p in enumerate(sorted(d.glob('*.csv'))):
 with p.open('r',encoding='utf-8-sig',newline='')as src:
  table=list(csv.reader(src));assert len(table)-1==[36,72,9,679][i] and len(set(map(len,table)))==1
files=[p for p in d.rglob('*')if p.is_file()and not p.name.startswith('12条')]
assert len(files)==40,len(files)
z=w/'X热帖Benchmark-20261222.zip'
with ZipFile(z,'w',compression=ZIP_DEFLATED,compresslevel=6)as a:
 for p in files:a.write(p,p.relative_to(d.parent))
with ZipFile(z)as a:assert a.testzip()is None
for p in files:
 q=out/p.relative_to(d);q.parent.mkdir(exist_ok=True,parents=True);shutil.copyfile(p,q)
 assert p.read_bytes()==q.read_bytes()
shutil.copyfile(z,out.parent/z.name)
print(len(files),'files verified',z.stat().st_size);print([p.name for p in out.iterdir()])
