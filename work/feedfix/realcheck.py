import json,importlib.util
from pathlib import Path
from collections import Counter
import ghfeed,researchfeed,extra,webfeed
here=Path(__file__).parent
work=here.parent
root=work.parent/'outputs'/'radar'
def oldmodule(name):
 spec=importlib.util.spec_from_file_location('old'+name,root/(name+'.py'))
 m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
oldgh,oldrx,oldx,oldweb=[oldmodule(n) for n in ['ghfeed','researchfeed','extra','webfeed']]
for n,repo in [('la','ggml-org/llama.cpp'),('gr','getzep/graphiti'),('py','pytorch/pytorch')]:
 raw=(here/(n+'.html')).read_bytes()
 prev=list(oldgh.parse(raw,repo,'发布'));now=list(ghfeed.parse(raw,repo,'发布'))
 print('RELEASE',n,len(prev),len(now),now[0][3]);assert len(now)==10
for n,kind in [('gh','PR'),('ii','议题')]:
 raw=(here/(n+'.html')).read_bytes()
 prev=list(oldgh.parse(raw,'karpathy/autoresearch',kind));now=list(ghfeed.parse(raw,'karpathy/autoresearch',kind))
 print(kind,len(prev),len(now));assert now[:2]==prev[:2]
config = json.loads((root/'researchfeeds.json').read_text(encoding='utf-8-sig'))
cached={v['endpoint']:(work/('scholar-'+n)).read_bytes() for n,v in zip(['rss','rssCL','papers','models','datasets','hn','qbit'],config)}
oldrows,oldstatus=oldrx.collect(config,cached.__getitem__);rows,status=researchfeed.collect(config,cached.__getitem__)
print('research',len(oldrows),len(rows),[x for x in status if x['error']])
print('date pivot',sum(x['kind']=='论文' and len(x['date'])==10 for x in rows),sum(x['kind']=='社区' and 'GitHub' in x['extra'] for x in rows))
print('old new topics',[(a['topic'],b['topic'],b['title'][:34]) for b in rows for a in oldrows if a['url']==b['url'] and a['topic']!=b['topic']])
assert all(not x['error'] for x in status)
assert all(x['date'][:10]=='2026-12-18' for x in rows if '2612.30884' in x['url'])
cached={v[1]:(work/('sample'+n+'.txt')).read_bytes() for n,v in zip(['9','10','3','6','11','14'],extra.sources)}
prev,ps=oldx.collect([],cached.__getitem__);rows,status=extra.collect([],cached.__getitem__)
for key in ('Latent Space','Sebastian Raschka','Interconnects'):
 for x in prev,rows:
  posts=[r for r in x if r['kind']=='X 线索' and r['source'].startswith(key)]
  print(key,len(posts),len(set(i['url'].split('/')[3] for i in posts)),sum('aiatmeta' in i['url'].lower() for i in posts))
print('X',len(prev),len(rows),[x for x in status if x['error']])
assert all(not x['error'] for x in status)
cfg=json.loads((root/'webfeeds.json').read_text(encoding='utf-8-sig'))[:1]
r,s=webfeed.collect(cfg,lambda url:(work/'yt-mu_li.dat').read_bytes())
print('李沐',len(r),r[0]['title'])
assert len(r)==5 and 'pU556FTWRkE' in r[0]['url']
