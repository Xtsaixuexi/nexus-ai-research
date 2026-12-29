from concurrent.futures import ThreadPoolExecutor
import sys, re, json
from pathlib import Path
sys.path.insert(0,'outputs/radar')
import refresh as r
r.HOSTS={'github.com'}
urls={url for x in r.load('cases.json') for _,url in x['links'] if re.fullmatch('https://github.com/[^/]+/[^/]+/(?:(?:issues|pull)/[0-9]+|releases/tag/[^/]+)',url)}
# Examples from code case timelines may also include issues. 
def sample(url):
    number=url.rsplit('/',1)[-1]
    save=Path('work/life'+number+'.html')
    try:
        if not save.exists():save.write_bytes(r.fetch(url))
        raw=save.read_text(encoding='utf-8')
        print(url, len(raw), re.findall('data-target="([^"]*embeddedData)"',raw), re.findall('<title>(.*?)</title>',raw)[:1])
    except Exception as e:print(url,e)
with ThreadPoolExecutor(4) as p:list(p.map(sample,urls))
