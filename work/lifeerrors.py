from pathlib import Path
import json,sys,re
sys.path.insert(0,'outputs/radar')
import refresh as r
import lifecycle as lf
r.HOSTS={'github.com'}
s=json.loads(Path('work/life-seed.json').read_text(encoding='utf8'))
for e in s['records']:
 if e['error']:
  u=e['url']
  try:
   raw=r.fetch(u);Path('work/life'+str(e['number'])+'.html').write_bytes(raw)
   d=lf.parse(u,raw)
   print(u,'ok')
  except Exception as ex:
   print(u,type(ex),ex)
   m=lf.JSON_BLOCK.search(raw.decode('utf8'))
   if m:
    o=json.loads(m[1])['payload']
    print(o.keys())
    try:
     q=o['pullRequestsLayoutRoute']['pullRequest']
     print('state',q['state'],q['createdTime'],q['number'])
    except Exception as ex:print(ex)
   else:print(re.findall('<title>(.*?)</title>',raw.decode('utf8'))[:1],len(raw))
