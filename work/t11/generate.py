from assemble import *
from tts import *
import hashlib
def loc(s,sid,speed):
 return w/'wav'/(hashlib.sha256(f'{sid}|{speed}|{s}'.encode()).hexdigest()[:18]+'.npy')
def raw(s):
 return s.replace('·','').replace('“','').replace('”','').replace('阿莫代伊','阿莫代伊').replace('一百二十万','一百二十万')
def generate():
 deck=rd('story.json');num=int(sys.argv[1]);count=int(sys.argv[2])
 t=make();tick=time.time()
 (w/'wav').mkdir(exist_ok=True)
 for a in deck[num::count]:
  for i,s in enumerate(a['lines']):
   path=loc(s,58,1.04)
   if path.is_file():continue
   audio=t.generate(raw(s),sid=58,speed=1.04)
   ar=np.asarray(audio.samples,dtype=np.float32)
   if not np.isfinite(ar).all() or len(ar)<1000:raise ValueError((s,len(ar)))
   np.save(path,ar)
  print(a['num'],a['key'],round(time.time()-tick,2),flush=True)
if __name__=='__main__':generate()
