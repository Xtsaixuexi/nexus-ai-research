from assemble import *
import subprocess as sp
from imageio_ffmpeg import get_ffmpeg_exe
ff=get_ffmpeg_exe()
for a in rd('ready.json'):
 if not a.get('film') or (len(sys.argv)>1 and a['num'] not in sys.argv[1:]):continue
 out=v/a['film'];out.parent.mkdir(exist_ok=True)
 data=''
 for j,z in enumerate(a['cues']):
  data+=f"file 'still/{a['num']}_{j}.png'\nduration {(z[1]-z[0])/1000:.3f}\n"
 data+=f"file 'still/{a['num']}_{j}.png'\n"
 p=w/(a['num']+'.ffconcat');wt(p,data)
 sp.run([ff,'-loglevel','error','-y','-f','concat','-safe','0','-i',str(p),'-i',str(v/a['mp3']),'-vf','fps=25,format=yuv420p','-c:v','libx264','-threads','6','-preset','veryfast','-crf','17','-tune','stillimage','-c:a','aac','-b:a','128k','-ar','48000','-metadata','title='+a['title'],'-metadata','comment=含 AI 合成旁白，作者转述与评论','-movflags','+faststart','-t',str(a['ms']/1000),str(out)],check=True)
 print(a['num'],out.stat().st_size,flush=True)

