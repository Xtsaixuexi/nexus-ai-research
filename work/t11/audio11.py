from assemble import *
from generate import *
import functools,math
hz=24000
def stamp(ms):
 s,mm=divmod(round(ms),1000)
 return f'{s//3600:02}:{s//60%60:02}:{s%60:02},{mm:03}'
voc=set()
for line in (w/'kokoro-multi-lang-v1_1/dict/jieba.dict.utf8').read_text(encoding='utf8').splitlines():
 s=line.split(' ')[0]
 if 2<=len(s)<6:voc.add(s)
voc|=set('哈萨比斯 黄仁勋 阿莫代伊 肖尔托 道格拉斯 一百二十万 十个工程师 六十万 下一个 人工智能 工程师 佩雷尔 二十个 十八个月 付费 续租 写清楚 帕特尔'.split())
def cost(s,i):
 x,y=s[i-1],s[i]
 if x in '，。？！；、':return -14 if x!='、' else -6
 if y in '，。？！；、”·' or x in '“·':return 200
 if x in '一二三四五六七八九十百千' and y in '一二三四五六七八九十百千万年个月天页份名小时度晚':return 100
 return (12 if x in '也把这种第和在到对没的会有每最跟就你我很一可让哪' else 0)+(14 if y in '的了是着过里得吗吧' else 0) + max([8*(b-a) for a in range(max(0,i-4),i) for b in range(i+1,min(i+4,len(s))+1)if s[a:b] in voc]or[0])
def wrap(s):
 if len(s)<=13:return s
 a=min(range(max(3,len(s)-14),min(15,len(s)-2)),key=lambda i:cost(s,i)+abs(i-len(s)/2)*2)
 return s[:a]+'\n'+s[a:]
def split(s):
 if len(s)<=24:return [s]
 a=min(range(6,len(s)-5),key=lambda i:cost(s,i)+abs(i-len(s)/2)*1.7+max(0,i-25,len(s)-i-25)*2)
 return split(s[:a])+split(s[a:])
def trim(ar):
 mx=np.max(abs(ar));ii=np.flatnonzero(abs(ar)>0.018*mx)
 a=ar[max(0,ii[0]-1800):ii[-1]+2000].copy()
 n=300
 a[:n]*=np.linspace(0,1,n);a[-n:]*=np.linspace(1,0,n)
 gain=0.115/(np.mean(a**2)**.5+1e-8)
 return (.94*np.tanh(a*gain/.94)).astype('float32')
def timing(audio,s,bits):
 n=len(audio)
 if len(bits)==1:return [0,n]
 env=np.mean(abs(audio[:n//240*240].reshape(-1,240)),axis=1)
 env=np.convolve(env,np.ones(6)/6,'same')
 wt=lambda s:sum((1.2 if c=='，' else 0.4 if c in '·“”？。' else 1) for c in s)
 out=[0];chars=''
 for step in bits[:-1]:
  chars+=step
  center=round(len(env)*wt(chars)/wt(s))
  radius=min(int(.13*len(env)),56)
  rng=range(max(center-radius,out[-1]//240+60),min(len(env)-56,center+radius))
  if not len(rng):out.append(center*240);continue
  idx=min(rng,key=lambda i:abs(i-center)*.00045+min(env[i],.045))
  out.append(idx*240)
 return out+[n]
def to_srt(cues):
 return '\n\n'.join(str(j+1)+'\n'+stamp(c[0])+' --> '+stamp(c[1])+'\n'+c[2] for j,c in enumerate(cues))+'\n'
def makeaudio(a):
 paths=[loc(s,58,1.04)for s in a['lines']]
 if not all(p.is_file()for p in paths):return
 clips=[np.zeros(round(hz*.12))];starts=[];cues=[]
 for ix,(s,p) in enumerate(zip(a['lines'],paths)):
  ar=trim(np.load(p))
  bits=split(s)
  cuts=timing(ar,s,bits)
  st=sum(len(x) for x in clips)
  starts.append(round(st/hz*1000))
  for q,part in enumerate(bits):
   k=round((st+cuts[q])/hz*1000)
   if cues:cues[-1][1]=k
   cues.append([0 if not cues else k,0,wrap(part),ix])
  clips.extend([ar,np.zeros(round((.6 if ix==len(paths)-1 else .26 if ix in (0,len(paths)-2) else .16)*hz))])
 audio=np.concatenate(clips)
 length=int(len(audio)/hz*1000)
 cues[-1][1]=length
 n=a['num'];voice=v/'01_旁白试音'/f'{n}-{a["key"]}.mp3';srt=v/'02_参考字幕'/f'{n}-{a["key"]}.srt'
 voice.parent.mkdir(exist_ok=True,parents=True)
 pack(audio,voice,abr='128k')
 wt(srt,to_srt(cues))
 assert ''.join(z[2].replace('\n','')for z in cues)==a['script']
 x=a|dict(cues=cues,ms=length,mp3=voice.relative_to(v).as_posix(),srt=srt.relative_to(v).as_posix(),starts=starts)
 js(w/'clips'/(n+'.json'),x)
 print(n,round(length/1000,2),len(cues),min(z[1]-z[0] for z in cues),flush=True)
 return x
if __name__=='__main__':
 deck=rd('story.json')
 for a in deck:
  if len(sys.argv)>1 and a['num'] not in sys.argv[1:]:continue
  if (w/'clips'/(a['num']+'.json')).exists() and len(sys.argv)==1:continue
  makeaudio(a)

