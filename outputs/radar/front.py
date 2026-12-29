"""Portable, offline-first research desk. All rollups use the source snapshot clock."""
from pathlib import Path
from datetime import datetime, timedelta
from collections import Counter
import json, csv, re, hashlib
HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
FILE=ROOT/'AI前沿总览.html'
BRIEF=ROOT/'本轮更新简报.md'
def read(f):return (HERE/f).read_text(encoding='utf-8-sig')
def load(f):return json.loads(read(f))
def table(f):
    with (ROOT/f).open(encoding='utf-8-sig',newline='')as stream:return list(csv.DictReader(stream))
def panel():
    import finance_analysis
    return finance_analysis.compute(ROOT)['panel']
def age(stamp,x):
    try:
        d=datetime.fromisoformat(x['date'])
        return (stamp-d.replace(tzinfo=d.tzinfo or stamp.tzinfo)).total_seconds()/3600
    except (TypeError,ValueError,KeyError):return -1
def feed(d):
    now=datetime.fromisoformat(d['stamp'])
    items=[];bins=Counter()
    for r in d['items']:
        i={k:r.get(k,'')for k in ('source','kind','topic','date','first','seen','title','url','change','ref')}
        i['key']=hashlib.sha256((i['kind']+'|'+i['url']).encode()).hexdigest()[:20]
        i['live']=r['seen']==d['stamp']
        i['recent']=r['kind']!='X 线索' and 0<=age(now,r)<=72
        items.append(i)
        if i['live'] and i['kind']!='X 线索' and age(now,r)>=0:bins[i['date'][:10]]+=1
    days=[(now-timedelta(days=i)).date().isoformat()for i in reversed(range(7))]
    return items,[(k,bins[k]) for k in days]
def picks(items):
    selected=[]
    for kinds in [('视频','播客'),('论文',),('发布','博客','模型','数据集')]:
        for liveonly in (True,False):
            seq=[i for i in items if i['kind'] in kinds and i['live'] and (i['change']=='新增' or not liveonly)]
            if seq:
                selected.append(max(seq,key=lambda x:x['date']));break
    return selected
def suggestions(d):
    path=HERE/'front_topics.json'
    if not path.exists():return []
    o=load(path.name)
    if o.get('stamp')!=d['stamp'] or o.get('n')!=len(d['items']):return []
    index={(i['url'],i['title'],i['kind']) for i in d['items']}
    for t in o['rows']:
        for x in t['hits']:
            if (x['url'],x['title'],x['kind'])not in index:raise ValueError('专题候选与本地快照不一致')
    return o['rows']
def data(d):
    import insights
    analytics=insights.compute(d,ROOT)
    banks=analytics['finance'].pop('panel')
    lib=load('front_library.json');b=load('front_bge.json')
    items,days=feed(d)
    vids={x['编号']:dict(date=x['节目日期'],name=x['嘉宾'],title=x['标题或研究问题'],cue=x['章节线索'],url=x['优先观看']or x['YouTube']or x['原站或相关材料'])for x in table('访谈视频总索引.csv')}
    refs={r['id'] for r in lib['refs']}
    for t in lib['topics']:
        if not set(t['refs'])<=refs or not set(t['video'])<=vids.keys():raise ValueError('专题缺失材料 '+t['id'])
    pulse=d.get('pulse')or{}
    # Keep manually annotated links even after discovery entries age out of the live view.
    return dict(matches=suggestions(d),stamp=d['stamp'],previous=d.get('previous'),live=d['live'],items=items,stats=d['stats'],days=days,picks=picks(items),
                programs=len(d.get('programs',{}).get('rows',[])),pstats=d.get('programs',{}).get('stats',[]),runs=d.get('runs',[]),
                pulse=pulse,bge=b,lib=lib,videos=vids,panel=banks,analytics=analytics,journals=analytics['journals']['n'])
def render(d):
    s=json.dumps(data(d),ensure_ascii=False,allow_nan=False,separators=(',',':'))
    payload=s.replace('<',r'\u003c').replace('>',r'\u003e').replace('&',r'\u0026')
    tokens={'CSS':read('front.css')+'\n'+read('insights.css'),'JS':read('front.js').replace('/*ANALYSIS*/',read('insights.js')),'DATA':payload}
    return re.sub('@@(CSS|DATA|JS)@@',lambda m:tokens[m[1]],read('front.html'))
def link(title,url):
    safe=re.sub(r'[\[\]<>*_\\\r\n]',' ',title)
    return '['+safe+']('+url.replace('(','%28').replace(')','%29')+')'
def current_x(p,field,x):
    # R15 lacks per-scan IDs. Only use timestamps as fallback for those older snapshots.
    if not p.get('stamp') or p.get('warning'):return False
    if field in p and x['id'] not in p[field]:return False
    value=(x.get('cur') or {}).get('at') if field=='readIds' else x.get('lastTry')
    if field=='readIds' and x.get('error'):return False
    return value==p['stamp']
def brief(d):
    a=data(d);p=a['pulse'];b=a['bge'];rows=p.get('rows',[])
    new=[i for i in a['items'] if i['change']=='新增']
    lines=['# 前沿手记　'+d['stamp'][:10]+'　'+d['stamp'][11:16]+' 北京时间','','[打开总览](AI前沿总览.html)　·　[交流榜](AI交流Benchmark.html)　·　[跨库检索](AI前沿总览.html#search)','',
           f"本轮 {len(d['stats'])} 路中 {sum(bool(r['error']) for r in d['stats'])} 路报错。取得 {d['live']} 条，首次收录 {len(new)} 条，变更 {sum(i['change'] in ('变更','补充来源') for i in a['items'])} 条（含补充来源）。新收录中 {sum(i['recent'] for i in new)} 条标注时间在过去 72 小时内，仅有日期时按北京时间零点计算，排除仅有转述时间的 X 线索。",'','## 优先打开','']
    from desk_report import digest
    if a.get('analytics'):lines[-2:]=digest(a)+['','## 优先打开','']
    for i in a['picks']:lines.append('- '+i['date'][:10]+'　'+i['source']+'　'+link(i['title'],i['url']))
    lines+=['','每类取本轮最新一条新收录材料，缺少新增时用本轮其余材料补位。','','## X 互动复读','',p.get('warning','') or f"扫描找到 {p.get('discovered',0)} 个帖子 ID。新增线索 {p.get('added',0)} 条，计数读取成功 {p.get('ok',0)}/{p.get('attempted',0)}。未读到的数值留空。只展示本轮复读成功且两次浏览计数均可用的差值，采样间隔不同。",'']
    if p.get('warning'):rows=[]
    for s in ([] if p.get('warning') else p.get('stats',[])):
        if s['error']:lines.append('- '+link(s['label']+' '+s['day'],s['url'])+'　'+s['error'])
    for x in rows:
        if x.get('error') and current_x(p,'failedIds',x):
            lines.append('- '+link('@'+x['handle'],x['url'])+'　计数读取失败，'+x['error'])
        if not x.get('prev') or not current_x(p,'readIds',x) or any(z.get('views') is None for z in (x['cur'],x['prev'])):continue
        lines+=['- '+link('@'+x['handle']+' '+x['title'],x['url'])+f"　浏览 {x['cur']['views']-x['prev']['views']:+,}　{ x['prev']['at'][:16] } → {x['cur']['at'][:16]} UTC"]
    lines+=['','## 研究专题　编辑于 '+a['lib']['edition'],'']
    for t in a['lib']['topics']:lines.append('- '+link(t['title'],'AI前沿总览.html#topic/'+t['id'])+'　'+t['plan'])
    lines+=['','## 检索与复盘','',f"固定 {len(b['rows'])} 条。明确线索题首位命中 {b['stats']['hit1']}/{b['stats']['n']}，低线索题 {b['stress_stats']['hit1']}/{b['stress_stats']['n']}。这是查阅材料后设计的自测。",'','[查看时间回放和预测规则](AI前沿总览.html#verify)　·　[各模块状态](AI前沿总览.html#sources)','','## 按类别查看本轮新收录','']
    for k,n in Counter(i['kind'] for i in new).most_common():
        lines+=['### '+k+'　'+str(n),'']
        for i in sorted((r for r in new if r['kind']==k),key=lambda r:r['date'],reverse=True):
            lines+=['- '+i['date'][:10]+'　'+i['source']+'　'+link(i['title'],i['url'])]
        lines+=['']
    return '\n'.join(lines)+'\n'

if __name__=='__main__':
    import refresh,sys,os
    snap=refresh.prior(refresh.OUT)
    if '--topics' in sys.argv and not suggestions(snap):raise SystemExit('未找到本轮的专题结果。请先运行 front_topics.py。')
    refresh.publish(snap,snap)
    print('前沿页面和简报已同步。')
    if '--open' in sys.argv:os.startfile(str(FILE))

