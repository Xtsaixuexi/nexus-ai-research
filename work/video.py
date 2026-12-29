from concurrent.futures import ThreadPoolExecutor
import re,urllib.request,html,json
ids='kwSVtQ7dziU 2Fs6VZpsiMQ i2PJeaywDew -PztagF3wQE FollDsMrcsw -eOYWK6m3i8 AiLKV6KgPRM 5t1vTLU7s40 bc6uFV9CJGg fGKNUvivvnc 9-TVwv6wtGQ'.split()
def check(id):
 try:
  url='https://www.youtube.com/watch?v='+id
  r=urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0'}),timeout=16)
  raw=r.read().decode(errors='replace')
  data=re.findall(r'"shortDescription":("(?:[^"\\]|\\.)*")',raw)
  s=json.loads(data[0]) if data else ''
  print(id, re.findall(r'"publishDate":"(.*?)"',raw)[:1], re.findall('"ownerProfileUrl":"(.*?)"',raw)[:1],s[:1600] if id in ['2Fs6VZpsiMQ','i2PJeaywDew','FollDsMrcsw'] else s[:85],flush=True)
 except Exception as e: print(id,str(e),flush=True)
with ThreadPoolExecutor(10) as t:list(t.map(check,ids))
