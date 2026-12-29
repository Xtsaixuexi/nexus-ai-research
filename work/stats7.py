from pathlib import Path
import json,sys,collections
sys.path.insert(0,'work/v7/radar')
import paper_lab as v
d,q=v.build(Path('work/cr7'));papers=d['papers']
Path('work/s7.json').write_text(v.app.pack(d),encoding='utf8')
print('raw',sum(x['total'] for x in d['audit']),len(papers),'tags',sum(1 for p in papers if p['tags']),'cites',sum(1 for p in papers if p['cites'] is not None))
print('gaps',[x for x in d['audit'] if x['total']!=x['unique']])
print('titles',collections.Counter(x['code'] for x in papers));print('dates',collections.Counter(len(x['date']) for x in papers))
print('pred',[(x['year'],x['interview'],x['prior'],x['sensitivity']) for x in d['tests']])
print('samples',d['tests'][0]['points'])
print('timing',collections.Counter(x['status'] for x in d['cases']))
print([(x['episode'],x['status'],x['pubGap'],x['earlyGap']) for x in d['cases'] if x['pubGap'] and x['pubGap']>0])
byid={x['id']:x for x in papers}
for t in d['cases']:
  x=byid.get(t['doi'] or t['link'])
  print(t['episode'],t['date'],x['date'] if x else 'absent',x['title'][:30] if x else t['title'])
print('dropped',sum([collections.Counter(x['reason']) for x in d['audit']],collections.Counter()))
print('sizes',len(v.app.pack(d)))
