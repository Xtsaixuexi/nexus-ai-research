from pathlib import Path
import hashlib,json,zipfile,sys,re,os,subprocess
w=Path(__file__).parent.resolve()
s=w/'stage'
p=s/'热点选题/喜剧版'
out=w.parent.parent/'outputs'
read=lambda f:f.read_text(encoding='utf-8-sig')
D=json.loads(read(p/'喜剧文案.json'))
sub=lambda s:re.sub(r'\s+','',s)
def ms(t):
 h,m,s,j=map(int,re.split('[:,]',t))
 return (h*3600+m*60+s)*1000+j
def check(k,d):
 f=p/'估时字幕'/(k+'.srt')
 txt=read(p/'自录口播'/(k+'.txt'))
 assert sub(txt)==sub(''.join(d['voice']))
 now=0;a=[]
 for i,para in enumerate(read(f).strip().split('\n\n')):
  no,sec,*words=para.splitlines();assert int(no)==i+1
  t1,t2=map(ms,sec.split(' --> '));assert now<=t1<t2;now=t2;a.extend(words)
 assert sub(''.join(a))==sub(txt),(k,sub(''.join(a)),sub(txt))
 assert abs(d['sec']*1000-now)<=6
for t in D:
 check(t['no'],t)
 if t.get('remix'):check(t['no']+'-改写',t['remix'])
print('66 subtitle pairs checked',flush=True)
for folder,ext,n in [('观点图','png',48),('夸张版','png',18),('两页反转','png',24),('自录口播','txt',66),('估时字幕','srt',66)]:
 files=list((p/folder).glob('*.'+ext));assert len(files)==n
 if ext=='png':
  for x in files:
   b=x.read_bytes();assert int.from_bytes(b[16:20],'big')==1080 and int.from_bytes(b[20:24],'big')==1440
ready=w/'comedy.zip'
with zipfile.ZipFile(ready,'w',zipfile.ZIP_DEFLATED)as z:
 for f in p.rglob('*'):
  if not f.is_file():continue
  z.write(f if f.name!='喜剧选题台.html'else w/'portable.html',f.relative_to(p).as_posix(),compress_type=zipfile.ZIP_STORED if f.suffix=='.png'else zipfile.ZIP_DEFLATED)
with zipfile.ZipFile(ready)as z:
 assert z.testzip()is None and len(z.namelist())==229
 assert 'portable=true'in z.read('喜剧选题台.html').decode('utf8')
 print('verified',len(z.namelist()),'files',ready.stat().st_size,flush=True)
if '--go'in sys.argv:
 dst=out/'喜剧选题-48条自录素材.zip'
 assert not dst.exists()
 subprocess.run([sys.executable,'-B','-X','utf8',str(w/'release.py'),'--go'],check=True)
 os.replace(ready,dst)
 with zipfile.ZipFile(dst)as z:assert z.testzip()is None
 print('mini release complete')
