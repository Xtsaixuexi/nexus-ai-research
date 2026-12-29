"""Edited episode index. Preserve the date of each original episode or cited item."""
from datetime import date
from pathlib import Path
from urllib.parse import urlsplit
import csv,json
BASE=Path(__file__).resolve().parent
def read(name):return (BASE/name).read_text(encoding='utf-8-sig')
def data():
    d=json.loads(read('interviews.json'))
    d['names'].update(meta='Meta',hbench='Avatar Bench',duplexsys='Higgs Duplex',summit='SGLang Summit',dm='DeepMind',oai='OpenAI',ant='Anthropic')
    keys=set()
    def check(k,when,link,ids):
        if k in keys or not set(ids)<=set(d['names']):raise ValueError('访谈连接异常 '+k)
        if date.fromisoformat(when)>date(2026,12,21):raise ValueError('资料日期超出快照')
        if not link.startswith('https://') or not urlsplit(link).hostname:raise ValueError('出处异常 '+k)
        keys.add(k)
    for t in d['entries']:
        check(t['id'],t['date'],t['url'],t['hosts']+t['guests'])
        if t['alt'] and not t['alt'].startswith('https://'):raise ValueError('附加出处异常')
    for k,when,a,b,v,claim,url,title in d['facts']:check(k,when,url,[a,b])
    for name,title,seq,note,ask,related in d['groups']:
        route=seq.split()
        if not (len(route)%2 and set(route[::2])<=set(d['names']) and set(related.split()+route[1::2])<=keys):raise ValueError('专题路径异常 '+title)
        for i,k in enumerate(route[1::2]):
            pair=set(route[2*i:2*i+3:2])
            if not (any(e[0]==k and set(e[2:4])==pair for e in d['facts']) or any(t['id']==k and pair.intersection(t['hosts']) and pair.intersection(t['guests']) for t in d['entries'])):raise ValueError('没有证据 '+k)
    return d
def attach(atlas):
    d=data();nodes=atlas['nodes'];edges=atlas['edges']
    ids={x['id'] for x in nodes}
    for k,name in d['names'].items():
        if k not in ids:
            nodes.append(dict(id=k,name=name,kind='项目' if k in ('summit','duplexsys') else '人物',alias=name+{'tianqi':' Tianqi Chen','wang':' Meta','lian':' Meta'}.get(k,''),contact=None))
    def add(k,a,b,verb,claim,when,url,label,direct):
        edges.append(dict(a=a,b=b,verb=verb,claim=claim,talk=None,when=when.replace('-','.'),url=url,label=label,direct=direct,episode=k))
    for k,when,a,b,v,claim,url,title in d['facts']:
        add(k,a,b,v,claim,when,url,title,v=='论文合著')
    for t in d['entries']:
        for h in t['hosts']:
            for g in t['guests']:
                existing=next((e for e in edges if e['a']==h and e['b']==g and e['when']==t['date'].replace('-','.') and e['verb']=='公开访谈'),None)
                if existing:
                    existing['episode']=t['id'];continue
                direct=t['kind']=='访谈'
                verb='公开访谈' if direct else '专访署名'
                add(t['id'],h,g,verb,t['show']+' · '+t['what'],t['date'],t['url'],t['show'],direct)
    atlas['recent']=d
    return atlas
def standalone(d):
    shell=read('legacy.html')
    enc=json.dumps(d,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')
    shell=shell.replace('</style>', '#newTalks[hidden]{display:none!important}nav{flex-wrap:wrap;row-gap:4px}@media(max-width:520px){nav{column-gap:8px}nav button{font-size:12px;padding-left:0;padding-right:0}}</style>')
    shell=shell.replace('<section id="graph">','<section id="newTalks" hidden></section><section id="graph">')
    shell=shell.replace("['graph','list','log']","['graph','list','log','newTalks']").replace("['关系图','关注清单','交流记录']","['关系图','关注清单','交流记录','近期访谈']").replace('[maps.length,feeds.length,all.length]','[maps.length,feeds.length,all.length,RDATA.entries.length]')
    shell=shell.replace('function nav(i){','const RDATA='+enc+'\n'+read('interviews.js')+'\nfunction nav(i){')
    shell=shell.replace('nav(0);draw();directory();log()',"""draw();directory();log()
const interviewUI=mountRecent(document.getElementById('newTalks'),RDATA)
nav(window.self===window.top?3:0)
document.querySelector('nav button:last-child').style.cssText="color:#056653;font-weight:750"
""")
    return shell
def export():
    d=data()
    p=BASE.parent
    (p/'AI研究者与团队-关注清单和关系图.html').write_text(standalone(d),encoding='utf-8')
    (BASE/'network.html').write_text(standalone(d),encoding='utf-8')
    with (p/'近期访谈与人物连接.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f)
        w.writerow(['日期','90天内','类型','节目或证据','主持或主体','嘉宾或对象','主题','对读问题','内容与边界','可验证的延伸问题','从哪里看','原文','第二入口'])
        names=lambda fields:'、'.join(d['names'][n] for n in fields)
        for t in d['entries']:
            w.writerow([t['date'],'是' if t['date']>='2026-09-23' else '否',t['kind'],t['show'],names(t['hosts']),names(t['guests']),t['topic'],t['q'],t['what'],t['ask'],t['cue'],t['url'],t['alt']])
        for k,dt,a,b,v,what,u,title in d['facts']:w.writerow([dt,'是' if dt>='2026-09-23' else '否',v,title,names([a]),names([b]),'背景材料','',what,'','',u,''])
if __name__=='__main__':export()
