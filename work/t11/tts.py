from pathlib import Path
import os,sys,subprocess as sp,time,numpy as np,json
w=Path(__file__).parent.resolve()
sys.path.insert(0,str(w/'pkgs'))
import sherpa_onnx as so
import imageio_ffmpeg as ii
ff=ii.get_ffmpeg_exe()
def make():
 m=w/'kokoro-multi-lang-v1_1'
 d=lambda f:str(m/f)
 c=so.OfflineTtsKokoroModelConfig(model=d('model.onnx'),voices=d('voices.bin'),tokens=d('tokens.txt'),lexicon=d('lexicon-zh.txt')+','+d('lexicon-us-en.txt'),data_dir=d('espeak-ng-data'),dict_dir=d('dict'))
 cfg=so.OfflineTtsConfig(model=so.OfflineTtsModelConfig(kokoro=c,num_threads=4,provider='cpu',debug=False),max_num_sentences=1)
 tts=so.OfflineTts(cfg)
 print(tts.sample_rate,tts.num_speakers,flush=True)
 return tts
def pack(arr,p,sr=24000,abr='64k'):
 sp.run([ff,'-hide_banner','-loglevel','error','-y','-f','f32le','-ar',str(sr),'-ac','1','-i','-','-codec:a','libmp3lame','-b:a',abr,str(p)],input=np.asarray(arr,'float32').tobytes(),check=True)
if __name__=='__main__':
 t=make()
 arr=[]
 for sid in [3,53,58,74,95]:
  t0=time.time()
  a=t.generate('假如明天多了十个工程师，你会让他们做什么？',sid=sid,speed=1.05)
  x=np.array(a.samples)
  print(sid,round(time.time()-t0,2),len(x)/a.sample_rate,flush=True)
  arr.extend([x,np.zeros(6800)])
 pack(np.concatenate(arr),w/'test.mp3')

