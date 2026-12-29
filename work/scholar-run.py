import json,pathlib,urllib.request
from researchfeed import collect
folder=pathlib.Path(__file__).parent
config=json.loads((folder/'researchfeeds.json').read_text(encoding='utf-8'))
def fetch(url):
 req=urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0 (AI Research Reader 1.0)'})
 with urllib.request.urlopen(req,timeout=14) as r:
  return r.read(3_000_000)
items,statuses=collect(config,fetch)
(folder/'research-seed.json').write_text(json.dumps(dict(items=items,statuses=statuses),ensure_ascii=False,indent=2),encoding='utf-8')
print(statuses,len(items))
for r in items:print(r['date'][:10],r['topic'],r['title'][:93])
