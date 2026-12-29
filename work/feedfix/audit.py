from pathlib import Path
import json,re,html
from datetime import datetime, timezone,timedelta
from xml.etree import ElementTree as ET
import sys
sys.path.insert(0,'work/feedfix')
import extra,webfeed,researchfeed,ghfeed
base = Path('work')
Q=lambda n:(base/n).read_text(encoding='utf-8-sig')
D=json.loads(Path('outputs/AI情报工作台.html').read_text(encoding='utf8').split('<script id="state" type="application/json">')[1].split('</script>')[0])
items=[x for x in D['items'] if x['seen']==D['stamp']]
for x in items:
 if x['kind'] in ('发布','论文','视频','新仓','模型','数据集','X 线索') or '李沐' in x['source']:
  print(x['date'][:16],x['source'],x['title'][:35],x['url'][:78],x['extra'][:60],x.get('also',''))
for spec,n in [(extra.sources[0],9),(extra.sources[1],10),(extra.sources[5],14)]:
 src,link,topic,note=spec
 raw=Q('sample%d.txt'%n)
 dposts=set()
 for row in ET.fromstring(raw).findall('channel/item')[:16]:
  if datetime.now(timezone.utc)-extra.parsedate_to_datetime(row.findtext('pubDate'))>timedelta(days=14):continue
  data=html.unescape(row.findtext('{*}encoded') or '')
  for handle,post in re.findall(r'https?://(?:www\.)?(?:x|twitter)\.com/([a-zA-Z0-9_]{1,20})/status/(\d{16,22})',data):
   if handle.lower() in extra.names:
    dposts.add((handle.lower(),post))
 print('X',src,len(dposts),len(set(x[0] for x in dposts)),[x for x in list(dposts) if x[0] in ('googledeepmind','aiatmeta','boson_ai','karpathy','mli65')])
for n in ['scholar-papers','scholar-models','scholar-datasets']:
 print(n)
 for r in json.loads(Q(n))[:3]:
  print([(k,r.get(k)) for k in ['id','publishedAt','createdAt','lastModified','pipeline_tag']])
  if 'paper' in r:print([(k,r['paper'].get(k)) for k in ['id','publishedAt','createdAt','lastModified','pipeline_tag']])
