from pathlib import Path
import json,concurrent.futures
import urllib.request as req
base=Path("work")
d=json.loads((base/'benchmark.json').read_text(encoding='utf8'))
rows=d['rows']+d['excluded']
def compare(r):
 try:
  url=r['pr'].replace('https://github.com','https://api.github.com/repos').replace('/pull/','/pulls/')
  with req.urlopen(req.Request(url,headers={'User-Agent':'AIIntel-Replay/1.0'}),timeout=15) as h:x=json.load(h)
  print(r['pr'], (x['created_at'],x['merged_at'])==(r['opened'],r['merged']),x['merged_at'],r['merged'])
 except Exception as e: print(r['pr'],e)
with concurrent.futures.ThreadPoolExecutor(2) as pool:list(pool.map(compare,[r for r in rows if r['number'] in [51833,51483,6749,59209,68043,203621]]))
