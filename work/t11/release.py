from assemble import *
import csv,struct,zipfile,shutil,subprocess as sp,tempfile
from imageio_ffmpeg import get_ffmpeg_exe
import numpy as np
from concurrent.futures import ThreadPoolExecutor
root=w.parent.parent;out=root/'outputs';ff=get_ffmpeg_exe()
wt(v/'使用说明.md',(w/'notes.md').read_text(encoding='utf-8-sig'))
def check(r):
 a=v/r['mp3'];s=v/r['srt'];p=v/r['cover']
 assert all(z.exists()for z in [a,p,s])
 assert struct.unpack('>II',p.read_bytes()[16:24])==(1080,1920)
 samples=np.frombuffer(sp.check_output([ff,'-loglevel','error','-i',str(a),'-f','f32le','-ar','24000','-ac','1','-']),dtype=np.float32)
 assert abs(len(samples)/24-r['ms'])<90 and np.isfinite(samples).all()
 assert 0.02<np.sqrt(np.mean(samples**2))<.4
 parts=s.read_text(encoding='utf8').strip().split('\n\n')
 assert len(parts)==len(r['cues'])
 assert ''.join(''.join(t.splitlines()[2:])for t in parts)==r['script']
 assert r['cues'][0][0]==0 and r['cues'][-1][1]==r['ms']
 for j,k in enumerate(r['cues']):
  assert k[1]-k[0]>=850 and (j==0 or r['cues'][j-1][1]==k[0])
  assert max(map(len,k[2].splitlines()))<=20
 if 'film'in r:
  path=v/r['film']
  x=sp.run([ff,'-hide_banner','-threads','2','-i',str(path),'-f','null','-'],stdout=sp.DEVNULL,stderr=sp.PIPE,check=True).stderr.decode('utf8','replace')
  assert '1080x1920' in x and '25 fps'in x and 'Audio: aac'in x and 'Video: h264'in x
  mm=re.search(r'Duration: (\d+):(\d+):(\d+\.\d+)',x);assert mm
  t=int(mm[2])*60+float(mm[3]);assert abs(t-r['ms']/1000)<.15,(t,r['ms'])
 print(r['num'],end=' ',flush=True)
deck=rd('ready.json')
with ThreadPoolExecutor(max_workers=4) as pool:list(pool.map(check,deck))
print('audio visuals captions validated')
dz=rd('both.json');assert len(dz['rows'])==67 and len(dz['eval'])==12
for t in dz['eval']:
 for h in ('hits','reviews'):
  scores=[z[1]for z in t[h]]
  assert len(set(z[0]for z in t[h]))==67 and scores==sorted(scores,reverse=True)
for fn,sz in [('寄语证据库.csv',67),('口播与出处.csv',42),('寄语检索全量结果.csv',804)]:
 assert len(list(csv.reader((v/fn).open(encoding='utf8',newline=''))))==sz+1
build=Path(tempfile.mkdtemp(prefix='next-',dir=w))
for path in out.rglob('*'):
 if not path.is_file() or path.suffix in ['.zip','.pyc'] or '__pycache__' in path.parts or '抖音思考短片' in path.parts:continue
 dest=build/path.relative_to(out);dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(path,dest)
shutil.copytree(v,build/v.name)
entry='抖音思考短片/录音与寄语Benchmark.html'
changed=['AI交流Benchmark.html','radar/valueboard.html','使用说明.txt','项目说明.md']
for name in changed[:2]:
 file=build/name;s=file.read_text(encoding='utf8')
 if entry not in s:
  mark='<div class="row tools"><button data-act="export">'
  assert s.count(mark)==1
  wt(file,s.replace(mark,'<div class="row tools"><a href="'+entry+'#quotes" style="font-weight:600;color:#096758">寄语库与录音 ↗</a><button data-act="export">'))
for name in changed[2:]:
 file=build/name;s=file.read_text(encoding='utf8')
 if '录音与寄语Benchmark'not in s:
  line='新增「抖音思考短片/录音与寄语Benchmark.html」，可查 67 段寄语，听 42 篇试音，自己录音并导出个性化字幕。使用前请解压并保留同级素材目录。' if name.endswith('txt') else '[录音与寄语Benchmark]('+entry+')　·　[共鸣盲选]('+entry+'#blind)　·　[检索对照]('+entry+'#eval)'
  wt(file,s.replace('\n','\n\n'+line+'\n',1))
sp.run([sys.executable,'-B','-X','utf8',str(build/'radar/verify.py')],cwd=build,check=True)
def bundle(name,paths):
 dest=w/name
 files=list(p for p in paths if p.is_file()and '__pycache__'not in p.parts and p.suffix not in ('.pyc','.zip'))
 with zipfile.ZipFile(dest,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=4)as z:
  for p in files:z.write(p,arcname=p.relative_to(build).as_posix())
 with zipfile.ZipFile(dest)as z:
  assert not z.testzip() and len(z.namelist())==len(files)
  for file in files:
   assert z.read(file.relative_to(build).as_posix())==file.read_bytes()
 print(name,len(files),dest.stat().st_size,flush=True)
 return dest
small=bundle('再想一步-试音字幕与寄语Benchmark.zip',(build/v.name).rglob('*'))
big=bundle('AI情报工作台-完整包.zip',build.rglob('*'))
shutil.copytree(v,out/v.name,dirs_exist_ok=True)
for name in changed:shutil.copy2(build/name,out/name)
for f in (small,big):shutil.copy2(f,out/f.name)
print('Delivered',build)

