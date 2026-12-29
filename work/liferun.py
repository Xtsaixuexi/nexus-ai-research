from pathlib import Path
import json,sys
sys.path.insert(0,'outputs/radar')
import refresh as r
import lifecycle
r.HOSTS={'github.com'}
s=r.prior(r.OUT)
rows=[x for x in s['items'] if x['seen']==s['stamp']]
d=lifecycle.collect(rows,r.load('cases.json'),r.fetch,{})
Path('work/life-seed.json').write_text(json.dumps(d,ensure_ascii=False,indent=1),encoding='utf8')
for x in d['records']:print(x['url'],x['state'],x['checked'],x['error'],len(x['refs']),x.get('tracked'))
print({k:v for k,v in d.items() if k!='records'})
