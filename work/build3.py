import sys,json
from pathlib import Path
sys.path.insert(0,'work/v3/radar')
import refresh as r,enrich
p=r.OUT;d=r.prior(p)
if 'enrich' not in d:
    cache=json.loads(Path('work/enrich3/feeds/index.json').read_text(encoding='utf-8-sig'))
    d['enrich']=enrich.enrich(d,lambda u:(Path('work')/cache[u]).read_bytes())
for x in d['items']:
    if x['kind']=='论文':
        t=r.researchfeed.topic(x['title'])
        if t and x['topic']!=t:
            question=r.researchfeed.QUESTIONS[t]
            x['note']=x['note'].replace(r.researchfeed.QUESTIONS.get(x['topic'],'***'),question)
            x['topic']=t
d['themes']=r.evidence.index(d)
t=r.render(d)
p.write_text(t,encoding='utf-8')
print('render',len(t),d['stamp'],d.get('enrich'),len(d['items']))
print([x['title']+'//'+x.get('extra','') for x in d['items'] if x.get('repoConflict')])
