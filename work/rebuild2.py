from pathlib import Path
import sys,json
sys.path.insert(0,str(Path(__file__).parent/'v2'/'radar'))
import refresh as r, evidence
p=r.OUT
d=r.prior(p)
if not d.get('themes'):d=evidence.report(d,{})
if not d.get('life'):d['life']=json.load(open('work/life-seed.json',encoding='utf-8-sig'))
p.write_text(r.render(d),encoding='utf-8')
print('state',d['stamp'],len(d['items']),d['live'],len(d['stats']),[s['source']+' '+s['error'] for s in d['stats'] if s['error']])
print(d['life'].get('verified'),d['life'].get('errors'),[(r['number'],r['state'],r.get('trackUntil')) for r in d['life']['records'] if r.get('fresh')])
print([t['name']+str(t['count']) for t in d['themes']])
