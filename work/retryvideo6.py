import json,urllib.parse,urllib.request
from pathlib import Path
p=Path('work/oembed6.json')
d=json.loads(p.read_text(encoding='utf8'))
for u in [u for u,a in d.items() if len(a)==1]:
 print(u,d[u])
 for url in ['https://www.youtube.com/oembed?url='+urllib.parse.quote(u,safe='')+'&format=json','https://www.youtube.com/oembed?url='+u+'&format=json']:
    try:
        with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0'}),timeout=8) as r: j=json.loads(r.read(20000))
        d[u]=[j['title'],j['author_name']];print(d[u]);break
    except Exception as e:print(str(e))
p.write_text(json.dumps(d,ensure_ascii=False),encoding='utf8')

