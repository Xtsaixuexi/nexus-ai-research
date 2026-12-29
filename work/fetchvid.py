import html,json,re,sys,urllib.request,urllib.parse
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
w=Path('work')
urls=json.loads((w/'v6urls.json').read_text(encoding='utf8-sig'.replace('utf8-','utf-8-')))
videos=Path('work/videos6.json')
prev=json.loads(videos.read_text(encoding='utf8')) if videos.exists() else {}
for p in [w/'v6/radar/interviews.json']+list(w.glob('archive2?.json')):
 d=json.loads(p.read_text(encoding='utf-8-sig'))
 for x in d['entries']:
    if not any(i in x['url'] for i in ['youtube.com','youtu.be','bilibili','podcasts.apple.com']):urls[x['id']]=x['url']
def get(k):
 u=urls[k]
 try:
    req=urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0'})
    with urllib.request.urlopen(req,timeout=13) as r:
        assert 'html' in r.headers.get('Content-Type','')
        s=html.unescape(r.read(4000000).decode('utf8','ignore').replace('\\\\u002F','/').replace('\\/','/'))
    found={}
    for m in re.finditer(r'(?:youtu\.be/|youtube(?:-nocookie)?\.com/(?:embed/|watch\?v=))([a-zA-Z0-9_-]{11})',s):
        found.setdefault(m[1],[]).append(s[m.start()-24:m.end()+22].replace('\n',' '))
    pub=re.search(r'(?:datePublished|article:published_time).{0,32}?(\d{4}-\d\d-\d\d)',s)
    rss=re.findall(r'href="([^"]+)"[^>]*type="application/rss\+xml"|type="application/rss\+xml"[^>]*href="([^"]+)"',s)
    prev[u]=dict(matches={id:[len(ms)]+ms[:2] for id,ms in found.items()},pub=pub[1] if pub else '',rss=rss)
    print(k,prev[u]['pub'],[(i,len(t)) for i,t in found.items()][:5],rss[:1] if k=='cn98' else '',flush=True)
 except Exception as e:print(k,str(e),flush=True)
with ThreadPoolExecutor(6) as pool:
 list(pool.map(get,[k for k,u in urls.items() if u not in prev and (not k.startswith('cn') or k=='cn98')]))
videos.write_text(json.dumps(prev,ensure_ascii=False,indent=1),encoding='utf8')
