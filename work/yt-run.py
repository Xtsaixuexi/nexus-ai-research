import urllib.request,json,time,webfeed,pathlib
folder=pathlib.Path('work')
def get(url):
 r=urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0'}),timeout=10).read()
 return r
feeds=json.loads((folder/'webfeeds.json').read_text(encoding='utf8'))
start=time.time()
items,statuses=webfeed.collect(feeds,get)
print('records',len(items),time.time()-start,flush=True)
for c in statuses:
 print(c['source'],c['count'],c['error'],[(i['date'][:10], i['title'][:29],i['extra']) for i in items if i['source']==c['source']][:2],flush=True)
(folder/'web-seed.json').write_text(json.dumps(dict(items=items,statuses=statuses),ensure_ascii=False,indent=1),encoding='utf-8')
