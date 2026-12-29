import json,re,ghfeed
from pathlib import Path
read=lambda n:Path(__file__).with_name(n+'.html').read_text(encoding='utf-8')
for f in ['la','gr','py']:
 raw=read(f)
 print('body',f,re.findall(r'<article[^>]*>',raw)[:2],len(re.findall('<article',raw)))
 print('head',raw[raw.find('<article'):raw.find('<article')+1200])
 print('times', re.findall('<relative-time[^>]*>',raw)[:3])
 print('got',list(ghfeed.parse(raw.encode(),'','发布'))[:4])
 print('tags',re.findall(r'<a[^>]*href="(/[^"/]+/[^"/]+/releases/tag/[^"]+)"[^>]*>(.*?)</a>',raw,re.S)[:3])
for f,key in [('gh','repoPullsDashboardContentRoute'),('ii','issuesIndexContentRoute')]:
 raw=read(f); payload=ghfeed.embedded(raw)
 route=payload[key]
 print('routekeys',route.keys())
 print('fields',[(k,v) for k,v in route['results'][0].items() if k not in ('issue',)])
 obj=route['results'][0].get('issue',route['results'][0])
 print('obj',obj.keys())
 print('active',[(x.get('issue',x).get('state'),x.get('issue',x).get('number'),x.get('issue',x).get('updatedAt')) for x in route['results'][:8]])
raw=read('yt')
print('yt title',re.findall(r'<title>(.*?)</title>',raw)[:1],re.findall(r'"shortDescription":"(.*?)"',raw)[:1],re.findall(r'"author":"(.*?)"',raw)[:1])
