"""Build the offline, editable reading-priority benchmark."""
from datetime import date, timedelta
import re
from pathlib import Path
import interviews, deltas, weave
from refresh import pack, load, read, safeurl
FILE=Path(__file__).resolve().parent.parent/'AI交流Benchmark.html'
HOUSE=re.compile(r'(\b(?:fix|correct)\w* (?:a |the )?(?:typos?|spelling)|\btypos?\b|^(?:docs?|ci|chore|style)(?:\W|$)|^\[(?:ci|docs?|build)\])', re.I)
def noise(row):
    return bool(weave.ADMIN.search(row['title']) or HOUSE.search(row['title']))
def validate(archive,v):
    keys={t['id'] for t in archive['entries']}
    if keys!=set(v['ratings']):raise ValueError('访谈和打分存在缺项')
    for k,(idea,digits,claim,why) in v['ratings'].items():
        if idea not in v['ideas'] or not re.fullmatch('[012]{5}',digits) or not claim or not why:raise ValueError(k)
    for k,(_,_,_,_,pat,lead) in v['ideas'].items():
        re.compile(pat)
        if v['ratings'][lead][0]!=k:raise ValueError(k)
    for k,day,label,typ,note,url in v['proof']:
        if k not in v['ideas'] or not safeurl(url) or not date.fromisoformat(day):raise ValueError(label)
    if set(v['ideas'])!={p[0] for p in v['proof']}:raise ValueError('主题需有参照资料')
def signals(items,ideas,clock):
    now=deltas.instant(clock)
    patterns={k:re.compile(v[4],re.I) for k,v in ideas.items()}
    signals=[]
    for x in items:
        if x['kind'] in ('X 线索','新仓','数据集') or noise(x):continue
        try:day=date.fromisoformat(x['date'][:10])
        except ValueError:continue
        if not 0<=(now.date()-day).days<7:continue
        text=re.sub(r'[\u2010-\u2015_]','-',x['title'])
        ids=[k for k,p in patterns.items() if p.search(text)]
        if ids:
            signals.append(dict(ids=ids,**{k:x[k] for k in ('source','url','date','title','kind')}))
    return signals
def dataset(d):
    import candidates
    a=interviews.data()
    v=load('value.json')
    validate(a,v)
    obs=d['deltas']
    events=[dict(e,noise=noise(e)) for e in obs['events']]
    return dict(**v,paperCases=sorted(set(c['episode'] for c in load('journal_cases.json'))),history=load('history.json'),programs=d.get('programs',dict(rows=[],stats=[])),names=a['names'],entries=a['entries'],asof=obs['asof'],stamp=d['stamp'],events=events,
        truncated=obs['truncated'],live=d['live'],stats=d['stats'],total=len(d['items']),
        casts=candidates.build(d,a),signals=signals(d['items'],v['ideas'],obs['asof']),
        xrows=[{k:x.get(k,'') for k in ('title','date','url','source','ref')} for x in d['items'] if x['kind']=='X 线索'][:60])
def render(d):
    src=read('valueboard.html').replace('@@STYLE@@',read('valueboard.css')+'\n'+read('history.css')).replace('@@LOGIC@@',read('value_logic.js')).replace('@@APP@@',read('value_main.js')+'\n'+read('value_app.js')+'\n'+read('history.js')+'\n'+read('value_actions.js'))
    return src.replace('@@DATA@@',pack(dataset(d)))
def write(d):
    FILE.write_text(render(d),encoding='utf8')

