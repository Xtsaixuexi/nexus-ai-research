from pathlib import Path
from datetime import datetime as D
from statistics import median
from collections import Counter
import json,re
for f in Path('work/bench-cache').glob('*releases_tag*'):
 t=f.read_text(encoding='utf8')
 released=re.search(r'released this\s*<relative-time[^>]*datetime="([^"]+)',t)[1]
 prefix=f.name.split('releases_tag')[0]
 count=Counter()
 samples=[]
 for p in Path('work/bench-cache').glob(prefix+'pull*'):
  raw=p.read_text(encoding='utf8')
  e=json.loads(re.search('<script [^>]*data-target="react-app.embeddedData"[^>]*>(.*?)</script>',raw,re.S)[1])['payload']['pullRequestsLayoutRoute']
  pr=e['pullRequest']
  if pr['number']==6811:continue
  if not count: print(prefix,pr['number'],pr['state'],pr['mergedTime'], pr['closedTime'], list(e.keys())[:20])
  count[pr['state']]+=1
  if pr['mergedTime']:
   hours=lambda k: (D.fromisoformat(released.replace('Z','+00:00'))-D.fromisoformat(pr[k].replace('Z','+00:00'))).total_seconds()/3600
   samples.append([hours('createdTime'),hours('mergedTime')])
   if samples[-1][1]<0:print('negative',pr['number'],pr['mergedTime'],released)
 print(released, count, [median(x) for x in zip(*samples)],min((q[0] for q in samples),default=0))
