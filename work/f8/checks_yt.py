import urllib.request,urllib.parse,json,re,sys
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
path=Path('work/f8')
cards={}
def one(k):
 url='https://www.youtube.com/watch?v='+k
 headers={'User-Agent':'Mozilla/5.0'}
 row={}
 try:
  with urllib.request.urlopen(urllib.request.Request('https://www.youtube.com/oembed?format=json&url='+urllib.parse.quote(url,safe=''),headers=headers),timeout=8) as r:
   t=json.loads(r.read(20000))
   row['title']=t['title'];row['channel']=t['author_name']
 except Exception as ex:row['err']=str(ex)
 try:
  with urllib.request.urlopen(urllib.request.Request(url,headers=headers),timeout=11) as h:
   x=h.read(6000000).decode('utf8','ignore')
   for tag in ('shortDescription','publishDate','uploadDate','lengthSeconds'):
    v=re.search(r'"'+tag+r'":("(?:[^"\\]|\\.)*")',x)
    if v:row[tag]=json.loads(v.group(1))
   if not row.get('publishDate'):
    row['meta']=re.findall(r'itemprop="(?:datePublished|uploadDate)" content="(.+?)"',x)[:2]
 except Exception as ex:row['err2']=str(ex)
 print(k, row.get('publishDate'),row.get('title','')[:24],row.get('err'),row.get('err2'),flush=True)
 cards[k]=row
with ThreadPoolExecutor(max_workers=4) as pool:list(pool.map(one,sys.argv[1:]))
(path/'checks_yt.json').write_text(json.dumps(cards,ensure_ascii=False,indent=1),encoding='utf8')
