"""Rebuild the data analysis from local records. No HTTP or GPU dependencies."""
from pathlib import Path
from datetime import datetime, timedelta
from collections import defaultdict,Counter
from math import sqrt
from statistics import median,mean
import csv,json,re
ROOT=Path(__file__).resolve().parent.parent

def table(root,name):
    with (root/(name+'.csv')).open(encoding='utf-8-sig',newline='')as f:return list(csv.DictReader(f))
def rank(x):
    places=defaultdict(list)
    for i,k in enumerate(sorted(x),1):places[k].append(i)
    return [mean(places[k])for k in x]
def corr(x,y):
    if len(x)<2 or len(x)!=len(y):return None
    a,b=rank(x),rank(y)
    m=(len(x)+1)/2
    den=sqrt(sum((i-m)**2 for i in a)*sum((j-m)**2 for j in b))
    return sum((i-m)*(j-m)for i,j in zip(a,b))/den if den else None
def head_hits(x,y,k=2):
    # Independent random tie breaking within each equal-score group, in expectation.
    def w(values):
        cutoff=sorted(values,reverse=True)[k-1];fraction=(k-sum(v>cutoff for v in values))/values.count(cutoff)
        return [fraction if v==cutoff else float(v>cutoff)for v in values]
    return sum(a*b for a,b in zip(w(x),w(y)))
def papers(root):
    windows=table(root,'技术方向预测回放');rows=table(root,'技术方向逐刊分布')
    dirs=list(dict.fromkeys(r['主方向']for r in rows))
    codes=sorted({r['期刊代码'] for r in rows})
    ts=sorted({int(r['年份']) for r in rows});titles=table(root,'AI期刊论文数据')
    raw=Counter();hits=Counter()
    for x in titles:
        k=(int(x['统计日期'][:4]),x['期刊代码']);raw[k]+=1
        for z in x['题名命中方向'].split('、'):hits[(*k,z)]+=1
    p={}
    for r in rows:
        y=int(r['年份']);c=r['期刊代码'];z=r['主方向']
        v=(int(r['题名命中']),int(r['纳入数']))
        if (y,c,z)in p or v!=(hits[y,c,z],raw[y,c]):raise ValueError('题名与逐刊表不一致 '+str((y,c,z)))
        p[y,c,z]=v
    if len(p)!=len(ts)*len(codes)*len(dirs):raise ValueError('逐刊数据缺项')
    talks={(int(r['起始年']),r['方向']):int(r['年内主话题访谈数'])for r in windows}
    series=[]
    for z in dirs:
        a=[]
        for y in ts:
            nums=[p[y,c,z]for c in codes];h=sum(x for x,_ in nums);total=sum(n for _,n in nums)
            a.append(dict(year=y,topic=z,hits=h,total=total,cover=sum(k>0 for k,_ in nums),double=sum(k>=2 for k,_ in nums),
                     eq=100*mean(k/n for k,n in nums),pool=100*h/total,interviews=talks.get((y,z))))
        series.append(dict(topic=z,rows=a))
    def score(i,metric):
        cur=[s['rows'][i][metric]for s in series];nxt=[s['rows'][i+1][metric]for s in series]
        g=[v-u for u,v in zip(cur,nxt)];x=[s['rows'][i]['interviews']for s in series]
        def delete(j,a):return a[:j]+a[j+1:]
        sens=[corr(delete(j,x),delete(j,g))for j in range(len(dirs))]
        sens=[s for s in sens if s!=None]
        return dict(year=ts[i],end=ts[i+1],talks=sum(x),interest=corr(x,nxt),carry=corr(cur,nxt),growth=corr(x,g),
             low=min(sens,default=None),high=max(sens,default=None),top=head_hits(x,nxt),prior=head_hits(cur,nxt),best=dirs[g.index(max(g))],change=max(g))
    tests={k:[score(i,k)for i in range(len(ts)-1)]for k in ['eq','pool']}
    for r in tests['eq']:
        saved=next(v for v in windows if int(v['起始年'])==r['year'])
        for key,label in [('interest','访谈与次年排序相关'),('carry','当年与次年排序相关'),('growth','访谈与增量排序相关')]:
            if abs(r[key]-float(saved[label]))>0.0001:raise ValueError('预测回放复算失败 '+label)
    pairs=[]
    for x in table(root,'访谈与论文时间差'):
        def value(k):return int(x[k]) if x[k] else None
        lag=value('期刊减访谈天数')
        pairs.append(dict(name=x['嘉宾'],date=x['访谈日期'],lag=lag,early=value('早期减访谈天数'),relation=x['关系'],status=x['顺序'],paper=x['论文题名'],url=x['论文地址'],talk=x['影片定位']or x['原始节目'],prior=x['早期来源'],caveat=x['局限']))
    return dict(n=len(titles),cut=max(r['采集日期'] for r in titles),fixed=sum(v for (y,c),v in raw.items()if c in codes and y in ts),codes=codes,series=series,tests=tests,pairs=pairs,years=ts)

def source_health(d):
    now=datetime.fromisoformat(d['stamp']);live=[x for x in d['items']if x['seen']==d['stamp']]
    meta={s['source']:s for s in d['stats']}
    by=defaultdict(list)
    for x in live:by[x['source']].append(x)
    def row(s,attr):
        z=by[s];first=[x for x in z if x['change']=='新增'];lag=[];within=0
        for x in first:
            if x['kind']=='X 线索':continue
            dt=datetime.fromisoformat(x['date'])
            if dt.tzinfo is None:continue
            h=(now-dt).total_seconds()/3600
            if h>=0:
                lag.append(h)
                if h<=72:within+=1
        archive=[v for v in d['items'] if v['source']==s]
        return dict(name=s,group=attr.get('group','其他'),url=attr.get('url',''),raw=attr.get('count',0),reported=bool(attr.get('error')),
            live=len(z),n=len(first),recent=within,timed=len(lag),lag=median(lag)if lag else None,
            quoted=sum(x['kind']=='X 线索' for x in first),extra=sum(bool(x.get('extract'))for x in first),
            archive=len(archive),days=len({v['first'][:10] for v in archive}))
    rows=[row(s,attr) for s,attr in meta.items()]
    rows.extend(row(s,{'count':len(by[s])})for s in sorted(set(by)-set(meta)))
    rows.sort(key=lambda r:(-r['recent'],-r['n'],r['name']))
    groups=[]
    for k in dict.fromkeys(x['group']for x in rows):
        subset=[x for x in rows if x['group']==k]
        groups.append(dict(name=k,count=len(subset),**{f:sum(x[f]for x in subset) for f in ('live','n','recent','timed','quoted','raw','extra')}))
    days=len({v['first'][:10] for v in d['items']})
    return dict(rows=rows,groups=groups,days=days,raw=sum(r['raw']for r in rows),top5=sum(r['recent']for r in rows[:5]),
                recent=sum(r['recent']for r in rows),n=sum(r['n']for r in rows),timed=sum(r['timed']for r in rows),quoted=sum(r['quoted']for r in rows))

def interactions(d):
    p=d.get('pulse',{});a=[];valid=0;seen=set(p.get('readIds',[]))
    for r in p.get('rows',[]):
        u=r.get('cur')or {};v=r.get('prev')or {}
        if p.get('warning')or r.get('error')or not v or not u or u.get('at')!=p.get('stamp')or ('readIds'in p and r['id'] not in seen):continue
        valid+=1
        h=(datetime.fromisoformat(u['at'])-datetime.fromisoformat(v['at'])).total_seconds()/3600
        def diff(k):return u[k]-v[k] if type(u.get(k))is int and type(v.get(k))is int else None
        dv=diff('views');ds=diff('saves')
        if h<=0 or dv is None or dv<=0 or ds is None:continue
        a.append(dict(id=r['id'],handle=r['handle'],title=r.get('title',''),url=r['url'],start=v['at'],end=u['at'],hours=h,
                     views=dv,saves=ds,likes=diff('likes'),shares=diff('reposts'),hourly=dv/h,density=ds*1000/dv))
    a.sort(key=lambda r:-r['views'])
    def subset(t):
        x=[r for r in a if r['views']>=t]
        y=sorted(x,key=lambda r:-r['density'])
        return dict(min=t,n=len(x),declines=sum(r['saves']<0 for r in x),rho=corr([r['views']for r in x],[r['density']for r in x]),
                   median=median(r['density']for r in x)if x else None,lead=(y[0]['handle']if y else ''),
                   overlap=len({r['id']for r in x[:3]}&{r['id']for r in y[:3]})if len(x)>=3 else None)
    return dict(stamp=p.get('stamp'),valid=valid,rows=a,groups=[subset(t)for t in [1,1000,10000,50000]],measured=sum(bool(r.get('cur'))for r in p.get('rows',[])),total=len(p.get('rows',[])))

def compute(d,root=ROOT):
    import finance_analysis,bge_analysis
    fin=finance_analysis.compute(root)
    return dict(source=source_health(d),x=interactions(d),journals=papers(root),finance=fin,bge=bge_analysis.report(root,d))

