import json,sys
from pathlib import Path
w=Path(__file__).parent
def read(f):return json.loads(f.read_text(encoding='utf-8-sig'))
def new(f,x):return (w/f).write_text(json.dumps(x,ensure_ascii=False,indent=1),encoding='utf8')
def make(file,label):
 ds=read(w.parent/(file+'10.json'))
 for i,v in enumerate(ds):
  v.update(key=label+str(i+1).zfill(2),keep=True)
  v['source_start']=v['start'];v['source_end']=v['end']
  v['start']=round(v['focus'])-4; v['end']=round(v['focus'])+4
 new(file+'.json',ds)
if __name__=='__main__':
 for f in sys.argv[1:]:make(f,"G" if f=="future" else f[0].upper())


