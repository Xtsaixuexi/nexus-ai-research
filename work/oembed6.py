import urllib.request,urllib.parse,json
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
data=json.loads(Path('work/v6/radar/interviews.json').read_text(encoding='utf8'))
f=Path('work/oembed6.json')
rows={}
def check(u):
    try:
        url='https://www.youtube.com/oembed?format=json&url='+urllib.parse.quote(u,safe='')
        req=urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0'})
        with urllib.request.urlopen(req,timeout=6) as r:
            t=json.loads(r.read(15000))
            rows[u]=[t['title'],t['author_name']]
    except Exception as exc:rows[u]=[str(exc)]
qs=[v['url'] for e in data['entries'] for v in e['videos'] if v['site']=='YouTube']
with ThreadPoolExecutor(5) as pool:
    list(pool.map(check,qs[:6]))
    if any(len(r)==2 for r in rows.values()):list(pool.map(check,qs[6:]))
print('metadata',sum(len(x)>1 for x in rows.values()),len(rows))
f.write_text(json.dumps(rows,ensure_ascii=False),encoding='utf8')
