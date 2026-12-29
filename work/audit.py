from pathlib import Path
import sys,json,collections,re,datetime,zipfile
out=Path('outputs')
sys.path.insert(0,str(out/'radar'))
import refresh as R
doc=R.OUT.read_text(encoding='utf8')
snap=R.prior(R.OUT); print(snap['stamp'],snap['previous'])
live=[x for x in snap['items'] if x['seen']==snap['stamp']]
kinds=collections.Counter(x['kind'] for x in live)
print('last / archive',len(live),len(snap['items']),kinds)
print('sources',len(snap['stats']),'errors',[(x['source'],x['error']) for x in snap['stats'] if x['error']])
print('changes',collections.Counter(r['change'] for r in live))
print('week',sum((datetime.date.fromisoformat(snap['stamp'][:10])-datetime.date.fromisoformat(r['date'][:10])).days<7 for r in live))
assert len(live)==snap['live']
assert len(set(R.key(x) for x in snap['items']))==len(snap['items'])
assert all(R.safeurl(r['url']) and r['title'] and r['date']<=snap['stamp'] for r in live)
assert all(R.safeurl(r['ref']) for r in live if r['kind']=='X 线索')
assert any('李沐' in r['source'] for r in live) and any('Meta' in r['source'] for r in live)
assert set(['发布','提交','PR','议题','视频','博客','社区','论文','X 线索','模型','数据集','新仓'])==set(kinds)
assert len(R.load('cases.json'))==11
assert len(R.load('repos.json'))==18
print('repo sources with material',sum(1 for r in R.load('repos.json') if any(x['source']=='GitHub · '+r['repo'] for x in live)))
assert R.render(snap)==doc
n=R.datetime.now(R.TZ)
x=next(e for e in live if e['kind']=='PR')
tmp=R.combine([dict(x,url='https://example.com/one',title='</script><script>bad()'),dict(x,url='javascript:noop()'),dict(x,title='edited')],[],snap,n)
assert tmp['live']==2 and sum(t['change']=='新增' for t in tmp['items'])==1 and sum(t['change']=='变更' for t in tmp['items'])==1
assert '</script><script>bad()' not in R.render(tmp)
try:R.combine([],[],snap,n)
except RuntimeError:pass
else: raise AssertionError('failed to preserve offline')
print('ok')

