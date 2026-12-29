from pathlib import Path
import json,sys,shutil,csv,io
w=Path(__file__).resolve().parent
v=w.parent/'v8'
s=v/'radar'
sys.path.insert(0,str(s))
def load(f):
 return json.loads(f.read_text(encoding='utf-8-sig'))
def dump(f,x):f.write_text(json.dumps(x,ensure_ascii=False,indent=1),encoding='utf8')
a=load(w.parent.parent/'outputs/radar/interviews.json')
gaps=load(w/'gaps.json')
for g in gaps:
 if not g['url']:continue
 u=g['url'];sec=g['start'] or 0;t=next(t for t in a['entries'] if t['id']==g['id'])
 site='YouTube' if 'youtube.com' in u else '哔哩哔哩'
 t['videos']=[dict(site=site,url=u,via='同场节目复核',sec=sec,start=u+('&t='+str(sec)+'s' if sec else ''),title=t['q'],channel=t['show'],check=g['note'])]
 if g['id']=='cn161':
  b='https://www.bilibili.com/video/BV1nioTBcEvj/'
  t['videos'].append(dict(site='哔哩哔哩',url=b,via='同场节目复核',sec=0,start=b,title=t['q'],channel=t['show'],check='哔哩哔哩同日发布版本'))
dump(s/'interviews.json',a)
for fn in ['studies.json','financebench.json','financebench.py','videos.json','gaps.json','quotes_yt.json','panel8.json']:
 shutil.copy2(w/fn,s/fn)
for fn in ('项目说明.md','使用说明.txt'):
 f=v/fn
 z=f.read_text(encoding='utf-8-sig')
 for l in z.splitlines():
  if '106' in l or '109' in l:print(l[:140])
for file,needle,line in [('valueboard.html','<a href="AI论文与思想追踪.html">','<a href="AI金融访谈研究台.html">AI × 金融 ↗</a>'),('papers.html','<a href="论文研究方法.md">','<a href="AI金融访谈研究台.html">AI × 金融 ↗</a>')]:
 f=s/file
 z=f.read_text(encoding='utf-8-sig')
 if line not in z:z=z.replace(needle,line+needle)
 f.write_text(z,encoding='utf8')
f=s/'studio.js'
z=f.read_text(encoding='utf-8-sig')
bar=next(l for l in z.splitlines() if '<a href="AI论文与思想追踪.html"' in l)
if 'AI金融访谈研究台.html' not in z:
 z=z.replace(bar,bar+'\n'+bar.replace('AI论文与思想追踪','AI金融访谈研究台').replace('AI 论文与思想追踪','AI × 金融').replace('13 本期刊 · 引用关系 · 预测回放','访谈叠屏 · 财报时点 · 检索实测').replace('浏览论文与证据','打开金融研究台').replace('#23534c','#172f45'))
f.write_text(z,encoding='utf8')
import refresh as r,interviews,video_index,valueboard,paper_lab
interviews.export()
video_index.FILE.write_bytes(video_index.csv_string().encode('utf-8-sig'));video_index.validate()
raw=r.prior(r.OUT)
r.OUT.write_text(r.render(raw),encoding='utf8');valueboard.write(raw)
papers=paper_lab.snapshot()
by={t['id']:t for t in a['entries']}
for t in papers['talks']:
 t['video']=(by[t['id']]['videos'] or [{}])[0].get('start','')
paper_lab.save(papers)
print('all linked')

