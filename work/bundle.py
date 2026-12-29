import zipfile,hashlib,json
from pathlib import Path
d=Path('outputs')
files=[d/'AI情报工作台.html',d/'更新情报.cmd',d/'使用说明.txt']+list((d/'radar').glob('*.*'))
z=d/'AI情报工作台-完整包.zip'
with zipfile.ZipFile(z,'w',compression=zipfile.ZIP_DEFLATED) as bundle:
    for p in files:bundle.write(p,p.relative_to(d).as_posix())
with zipfile.ZipFile(z) as bundle:
    assert not bundle.testzip()
    assert all(bundle.read(p.relative_to(d).as_posix())==p.read_bytes() for p in files)
    print(bundle.namelist(),z.stat().st_size)
