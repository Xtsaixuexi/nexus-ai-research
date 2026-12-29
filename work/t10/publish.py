import shutil,zipfile,subprocess,struct,hashlib
from prepare import *
out=v.parent.parent/'outputs'
ds=read(w/'deck.json')
def check():
 print('checking',len(ds))
 assert len(ds)==34
 m=list(csv.reader((v/'访谈原话与视频.csv').open(encoding="utf-8-sig",newline="")))
 assert len(m)==35
 assert len(list(csv.reader((v/'访谈对读.csv').open(encoding="utf-8-sig"))))==18
 seen=set()
 for i,r in enumerate(ds):
  assert m[i+1][10]==r['link'] and m[i+1][-1]==r['src']
  assert r['url'] in r['link'] and re.match(r'https://www.youtube.com/watch\?v=[A-Za-z0-9_-]{11}&t=\d+s$',r['link']),r
  assert r['source'].startswith('https://')
  assert 3<=len(r['shots'])<=6
  assert len(r['en'].split())<=25 and len(r['zh'])>=14
  assert (v/r['src']).stat().st_size>90000
  assert struct.unpack('>II',(v/r['src']).read_bytes()[16:24])==(1080,1440)
  last=-1
  for f in r['shots']:
   jpg=w/(f['frame']+'.jpg')
   x=hashlib.sha256(jpg.read_bytes()).hexdigest()
   assert x not in seen and f['fromSec']>last and f['fromSec']>=r['sec'],(r['key'],f)
   seen.add(x);last=f['fromSec']
 assert len(seen)==150
 print('150 unique originals and 34 images OK')
def pack(name,paths):
 with zipfile.ZipFile(v/name,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=4) as z:
  for n in paths:z.write(v/n,arcname=n)
 with zipfile.ZipFile(v/name) as z:
  assert not z.testzip() and len(set(z.namelist()))==len(paths)
  for n in paths:assert z.read(n)==(v/n).read_bytes()
 print('OK',name,round((v/name).stat().st_size/1024/1024,1),'MiB')
def release():
 check()
 names=['双语原话长图与视频.zip','访谈叠屏与原片索引.zip']
 pack(names[0],['访谈原话长图.html','访谈原话与视频.csv','访谈对读.csv','访谈原话预览.png']+[r['src'] for r in ds])
 pack(names[1],['双语叠屏出处.csv','访谈视频总索引.csv']+[r['src'] for r in ds if r['key'][0]=='F'])
 subprocess.run([sys.executable,'-B','-X','utf8',str(w.parent/'release10.py')],check=True)
 for name in names:shutil.copy2(v/name,out/name)
 for r in ds:assert (out/r['src']).read_bytes()==(v/r['src']).read_bytes()
 print('Published screenshots and zips',flush=True)
if __name__=='__main__':release() if len(sys.argv)==1 else check()
