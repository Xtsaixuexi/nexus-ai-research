from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
import struct, json
base=Path('outputs/观点帖工作室')
a=json.loads(Path('work/x12/e.json').read_text('utf8'))
assert len(a)==48
assert set(p.name for p in (base/'竖图').glob('*.png'))==set(i[1] for i in a)
for i in a:
 p=base/'竖图'/i[1]
 assert struct.unpack('>II',p.read_bytes()[16:24])==(1080,1440)
t=(base/'48篇观点帖.txt').read_text(encoding='utf-8-sig')
assert t.count('——  ')==48 and '二十分钟' in t and '改一个词' in t
f=base.parent/'观点帖工作室-模板与48张竖图.zip'
with ZipFile(f,'w',compression=ZIP_DEFLATED,compresslevel=4) as z:
 for p in base.rglob('*'):
  if p.is_file():z.write(p,p.relative_to(base.parent))
with ZipFile(f) as z:
 assert z.testzip() is None
 print('archive members',len(z.namelist()),'bytes',f.stat().st_size)
print('OK')
