from pathlib import Path
import re,sys,json
from collections import Counter
from urllib.parse import urlsplit,parse_qs
p=Path('work/v6/radar')
def load(f):return json.loads(Path(f).read_text(encoding='utf-8-sig'))
def dump(f,d):Path(f).write_text(json.dumps(d,ensure_ascii=False,indent=1),encoding='utf8')
a=load('work/v5/radar/interviews.json')
v=load('work/v5/radar/value.json')
vs=load('work/videos6.json')
for filename in ['archive22','archive23','archive24','archive25','zhvideos6','gaps6']:
    b=load('work/'+filename+'.json')
    for k,name in b['names'].items():
        assert a['names'].get(k,name)==name
        assert name not in a['names'].values() or a['names'].get(k)==name,(k,name)
        a['names'][k]=name
    assert not set(v['ratings'])&set(b['ratings'])
    a['entries']+=b['entries'];v['ratings'].update(b['ratings'])
unique=set()
for t in a['entries']:
    k=t['id'];site=urlsplit(t['url']).hostname
    if k=='li':
        t.update(date='2024-10-25',url=t['alt'],alt=t['url'],cue='上交大计算机学院于 2024 年 10 月 25 日发布原视频，学院网站于 2025 年 5 月 8 日收录。')
    if k=='dw40':t['cue']='11:34 智能进步章节 · 逐字稿查 12 to 18 months'
    videos=[]
    def add(link,via):
        if not link:return
        u=urlsplit(link)
        if u.hostname in ['www.youtube.com','youtube.com','youtu.be']:
            i=parse_qs(u.query).get('v',[''])[0] if u.hostname!='youtu.be' else u.path.strip('/')
            if not re.fullmatch(r'[-A-Za-z0-9_]{11}',i):return
            base='https://www.youtube.com/watch?v='+i
            stamp=parse_qs(u.query).get('t',[''])[0].rstrip('s')
            sec=int(stamp) if stamp.isdigit() else 0
            site='YouTube'
        elif u.hostname=='www.bilibili.com' and '/video/BV' in u.path:
            base='https://www.bilibili.com'+u.path
            sec=0;site='哔哩哔哩'
        else:return
        if any(x['url']==base for x in videos):return
        if base in unique:raise ValueError(('duplicate',k,base))
        unique.add(base)
        if k=='zh25tian' and site=='YouTube':sec=6338
        if site=='YouTube' and not sec and k not in ('zh25kimi','zh23lee','zh23jia','y22ngo','y23tom'):
            m=re.search(r'(?<![:\d])(?:(\d{1,2}):)?(\d{1,2}):([0-5]\d)(?![:\d])',t['cue'])
            if m:sec=int(m[1] or 0)*3600+int(m[2])*60+int(m[3])
        start=base+('&t='+str(sec)+'s' if sec else '')
        videos.append(dict(site=site,url=base,via=via,sec=sec,start=start))
    add(t['url'],'视频发布页')
    if k!='neel':add(t.get('alt',''),'原节目对应视频')
    matches=vs.get(t['url'],{}).get('matches',{})
    if not videos:
        ids=[i for i,ms in matches.items() if (site=='twimlai.com' and 'lty-playbtn' in str(ms)) or
             (site in ['lexfridman.com','www.dwarkesh.com'] and ('embed/' in str(ms) or 'outube</a>' in str(ms) or ms[0]>100))]
        if len(ids)==1:
            add('https://www.youtube.com/watch?v='+ids[0],'原站播放链接')
            if not t.get('alt') or t['alt']=='https://twimlai.com/podcast/twimlai/':t['alt']=videos[0]['start']
    videos.sort(key=lambda x:not x['sec'])
    t['videos']=videos
    t['lang']='中文' if k.startswith(('zh','cn')) or k in ['li','y23zhang','y23wang'] else '英文'
    if k.startswith('cn'):t['cue']='第 '+k[2:]+' 期 · '+t['cue']
    if k=='y23chase':t['cue']+=' · 站内嵌入的是产品演示'
    t.setdefault('alt','')
a['entries'].sort(key=lambda t:t['date'],reverse=True)
ss=a['entries']
print('all',len(ss),'monthly coverage',len(set(t['date'][:7] for t in ss)))
print('year',Counter(t['date'][:4] for t in ss),'video',Counter(t['date'][:4] for t in ss if t['videos']),'language',Counter(t['lang'] for t in ss),'linked',len(unique),'cue',sum(any(x['sec'] for x in t['videos']) for t in ss))
print('no video',[t['id'] for t in ss if not t['videos']])
print('shows',Counter(t['show'] for t in ss))
print('types',set(t['kind'] for t in ss))
dump(p/'interviews.json',a);dump(p/'value.json',v)
sys.path.insert(0,str(p))
import interviews,valueboard
valueboard.validate(interviews.data(),v)

