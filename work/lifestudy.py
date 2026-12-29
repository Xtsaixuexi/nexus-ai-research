import re, json,sys
from pathlib import Path
sys.path.insert(0,'outputs/radar')
import refresh as r
r.HOSTS={'github.com'}
for path in ['karpathy/autoresearch/pull/658','getzep/graphiti/pull/2367']:
 try:
  raw=r.fetch('https://github.com/'+path).decode('utf8');Path('work/life'+path.split('/')[-1]+'.html').write_text(raw,encoding='utf8')
  obj=json.loads(re.search(r'<script[^>]*data-target="react-app.embeddedData"[^>]*>(.*?)</script>',raw,re.S)[1])['payload']['pullRequestsLayoutRoute']['pullRequest']
  print({k:obj[k] for k in ['number','state','closedTime','createdTime','mergedTime','title']})
 except Exception as e:print(str(e))
snap=r.prior(r.OUT)
for n in snap['items']:
 if n['seen']==snap['stamp'] and n['kind']=='PR':print(n['url'],n['title'][:36])
