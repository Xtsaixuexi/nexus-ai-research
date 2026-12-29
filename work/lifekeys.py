import json,re
from pathlib import Path
for n in ['688','668','51678']:
 print(n)
 obj=json.loads(Path('work/life'+n+'.json').read_text(encoding='utf8'))
 for k,v in obj.items():
  if k=='repoLayoutRoute':continue
  print(k, list(v))
  for a,b in v.items():
   if isinstance(b,dict):print(' ',a,list(b)[:22])
 pr=obj.get('pullRequestsLayoutRoute',{}).get('pullRequest')
 if pr:
  print('pr',str(pr)[:1300])
  raw=Path('work/life'+n+'.html').read_text(encoding='utf8')
  print('meta tags')
  print([i[:220] for i in re.findall('<meta[^>]+>',raw) if re.search('time|date|schema|author|name="octolytics-dimension',i,re.I)][:20])
  for m in list(re.finditer('datetime="|mergedAt|merged_at|closedAt|createdAt|created_at',raw))[:4]:
   print(raw[m.start()-110:m.start()+131])
