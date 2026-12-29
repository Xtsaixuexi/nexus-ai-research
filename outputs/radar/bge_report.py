"""Create an offline, exact-search report from the full score matrices. Standard library only."""
from pathlib import Path
from collections import Counter
import csv,json,io,math
import bge_data as db
R=db.BASE
OUT=R.parent
REPORT=OUT/'BGE全量检索.html'
SUM=R/'financebench.json'
SCORES=R/'bge_scores.json'
NAMES={'sec':'SEC 原始日期','cal':'SEC 加注自然季度','fb':'FinanceBench','fa':'FinAgent 短摘','video':'访谈与视频'}
def encode(rows):
    f=io.StringIO(newline='')
    csv.writer(f,lineterminator='\r\n').writerows(rows)
    return f.getvalue().encode('utf-8-sig')
def items(p):
    bank=p['bank']
    for i,(q,scores) in enumerate(zip(p['items'],p['scores'],strict=True)):
        assert len(scores)==len(bank) and all(math.isfinite(t) and abs(t)<1.00001 for t in scores)
        order=sorted(range(len(bank)),key=lambda j:-scores[j])
        positions={bank[j]['id']:k for k,j in enumerate(order,start=1)}
        pos=[positions[x] for x in q.get('gold',[])]
        yield q,scores,order,pos
def metric(xs):
    if not xs:return None
    return dict(n=len(xs),hit1=sum(min(z)==1 for z in xs),hit5=sum(min(z)<=5 for z in xs),
      all5=sum(max(z)<=5 for z in xs),mrr=round(sum(1/min(z) for z in xs)/len(xs),5))
def summarize(data):
    out=[]
    for k in NAMES:
        p=data[k]; n=len(p['items']);m=len(p['bank']);st=p['stats']
        assert st['pairs']==n*m and st['dots']==n*sum(st['chunk_counts'])
        a=dict(id=k,name=NAMES[k],n=n,bank=m,pairs=n*m,dots=st['dots'],chunks=st['chunks'],model=p['model'],dimension=st['dimension'])
        if k!='video':
            vals=[(q['year'],pos) for q,s,o,pos in items(p)]
            a.update(metric([v for _,v in vals]))
            a.update(years={str(y):metric([v for year,v in vals if year==y]) for y in sorted({y for y,_ in vals})},
                     single=metric([v for _,v in vals if len(v)==1]),multi=metric([v for _,v in vals if len(v)>1]))
        out.append(a)
    f,b=data['sec'],data['cal']
    assert [x['id'] for x in f['bank']]==[x['id'] for x in b['bank']] and f['items']==b['items']
    variants=Counter((max(a[-1])<=5,max(c[-1])<=5) for a,c in zip(items(f),items(b),strict=True))
    return dict(methods=out,gain=variants[False,True],loss=variants[True,False],both=variants[True,True],
        neither=variants[False,False],pairs=sum(x['pairs']for x in out),dots=sum(x['dots']for x in out))
def export(data,summary):
    rows=[['语料','分组','问题数','候选数','问题与候选对','实际点积次数','首位命中数','前五任一命中数','前五全部找齐数','全部找齐比例','MRR']]
    detail=[['语料','编号','归组年份','公司','问题或题号','证据数','最高标注排名','全部找齐排名','标注排名及编号','首条候选','首条得分','实际逐条比较数','按分数前五名']]
    for a in summary['methods']:
        t=data[a['id']]
        for group,g in [('全部',a),('单份',a.get('single')),('多份',a.get('multi')),*a.get('years',{}).items()]:
            if not g:continue
            rows.append([a['name'],group,g['n'],a['bank'],g['n']*a['bank'],g['n']*a['chunks'],g.get('hit1'),g.get('hit5'),g.get('all5'),round(g['all5']/g['n'],6)if 'all5'in g else None,g.get('mrr')])
        for q,s,o,pos in items(t):
            ids=[t['bank'][j]['id'] for j in o[:5]]
            detail.append([a['name'],q['id'],q.get('year'),q.get('company'),q.get('text',q['id']),len(pos) or '',min(pos,default=''),max(pos,default=''),
                ' | '.join(f'{n} — {x}' for n,x in zip(pos,q.get('gold',[]))),ids[0],s[o[0]],len(s),' | '.join(ids)])
    return {OUT/'BGE年度评测.csv':encode(rows),OUT/'BGE逐题结果.csv':encode(detail)}
def render(data,z):
    import refresh
    shell=refresh.read('bge.html').replace('@@STYLE@@',refresh.read('finance.css')+'\n'+refresh.read('bge.css')).replace('@@APP@@',refresh.read('bge.js'))
    return shell.replace('@@DATA@@',refresh.pack(dict(summary=z,data=data)))
def save():
    d=db.read(SCORES);s=summarize(d)
    SUM.write_text(json.dumps(s,ensure_ascii=False,indent=1),encoding='utf8')
    for f,raw in export(d,s).items():f.write_bytes(raw)
    REPORT.write_text(render(d,s),encoding='utf8')
    print(s['pairs'],s['dots'])
if __name__=='__main__':save()
