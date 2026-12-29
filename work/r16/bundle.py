import re,json,sys,zipfile,os,hashlib,struct,shutil
from pathlib import Path
w=Path(__file__).parent.resolve()
s=w/'stage';p=s/'热点选题';out=w.parent.parent/'outputs'
items=json.loads((p/'选题数据.json').read_text('utf-8'))
def trim(v):return re.sub(r'\s','',v)
def sec(v):
 a,b,c=map(float,v.replace(',','.').split(':'));return 3600*a+60*b+c
def testmd(path):
 for u in re.findall(r'\]\(([^)]*)\)',path.read_text('utf-8-sig')):
  if not u.startswith(('https:','http:','#')):assert (path.parent/u.split('#')[0]).exists(),(path,u)
for md in [s/'AI数据分析报告.md',p/'首发六条拍摄单.md',p/'30期文案与证据.md']:testmd(md)
assert len(items)==30 and len(set(x['no']for x in items))==30
assert len(set(x['id']for x in items))==30 and len(set(x['title']for x in items))==30
lines=['再想一步　30 期自录素材','按编号对照口播、字幕和观点图。字幕为试读估时，录音后按你的声音校准。含 X 计数的稿件沿用本轮固定快照，互动数不代表发布后的表现。','可在完整项目中的热点选题台更换署名与图片风格。文案是个人解读，未作为嘉宾原话。','']
for i,x in enumerate(items,1):
 n=x['no'];assert n==f'{i:02}'
 pic=(p/'观点图'/f'{n}.png').read_bytes()
 assert struct.unpack('>II',pic[16:24])==(1080,1440)
 raw=(p/'口播'/f'{n}.txt').read_text('utf-8-sig')
 assert trim(raw)==trim(x['hook']+x['body'])
 cues=(p/'字幕'/f'{n}.srt').read_text('utf-8-sig').strip().split('\n\n');alltext='';last=-1
 for j,cue in enumerate(cues,1):
  ind,ts,phrase=cue.splitlines()
  assert int(ind)==j
  t0,t1=map(sec,ts.split(' --> '));assert last<=t0<t1;last=t1
  alltext+=phrase
 assert trim(raw)==trim(alltext),(n,raw,alltext)
 assert abs(last-x['sec'])<1
 lines+=[n+'　'+x['title']+'　/　'+str(x['sec'])+' 秒',x['thought'],x['caveat']]
 if 'alt'in x:lines+=['备用开场　'+x['alt'],x['cam'],x['ending']]
 for src in x['sources']:
  link=src['url']
  if link.startswith('../'):
   assert (p/link.split('#')[0]).exists(),link
   lines.append('完整项目内　'+src['title']+'　'+link[3:])
  else:
   assert link.startswith('https://'),link
   lines.append(src['title']+'　'+link)
 lines+=['']
temp=w/'热点选题-30期自录素材.zip'
with zipfile.ZipFile(temp,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=4)as z:
 z.writestr('从这里开始.txt',('\n'.join(lines)).encode('utf-8-sig'))
 z.write(p/'先拍这六条.png','先拍这六条.png')
 for folder in ('观点图','口播','字幕'):
  for q in sorted((p/folder).iterdir()):z.write(q,q.relative_to(p).as_posix())
with zipfile.ZipFile(temp)as z:assert len(z.namelist())==92 and z.testzip()==None
print('30 posts with synchronized text, valid intervals, links and dimensions. Verified 92 files',round(temp.stat().st_size/1024**2,2),'MiB')
if '--go' in sys.argv:
 assert (s/'AI前沿总览.html').read_bytes()==(out/'AI前沿总览.html').read_bytes()
 assert (p/'选题数据.json').read_bytes()==(out/'热点选题/选题数据.json').read_bytes()
 dest=out/temp.name
 if dest.exists() and temp.read_bytes()!=dest.read_bytes():
  shutil.copyfile(dest,w/'oldcontent.zip')
 shutil.copyfile(temp,w/'last.part');os.replace(w/'last.part',dest)
 assert dest.read_bytes()==temp.read_bytes()
 print('Posted to local outputs only.')

