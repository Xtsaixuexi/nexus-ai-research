from pathlib import Path
import json,re
base=Path("work")
d=json.loads((base/'benchmark.json').read_text(encoding='utf8'))
for r in d['rows']+d['excluded']:
 h=(base/'bench-cache'/(r['pr'].split('/github.com/')[-1].replace('/','_')+'.html')).read_text(encoding='utf8')
 times=re.findall(r'<relative-time\b[^>]*datetime="([^"]+)"',h)
 merge=re.findall(r'.{0,150}'+re.escape(r['merged'] or '!!!')+'.{0,60}',h)
 if not times or times[0]!=r['opened'] or (r['merged'] and r['merged'] not in times):print('mismatch',r['pr'],r['opened'],r['merged'],times[:1],len(merge))
print(d['rows'][0],d['rows'][-1],d['observed'])
print(sorted((len(r['title'].split()),r['pr'],r['title']) for r in d['rows'])[-4:])
