from pathlib import Path
import re,json
t=Path("work/bench-pr.txt").read_text(encoding="utf8")
for x in re.findall('<script ([^>]*)>(.*?)</script>',t,re.S):
 if 'createdTime' not in x[1]:continue
 a=x[1].index('createdTime'); print(x[0],x[1][a:a+1100],x[1][:90])
 def nested(j,keys=''):
  if isinstance(j,dict):
   if 'createdTime' in j:print(keys,list(j.keys()))
   else:
    for k,v in j.items():nested(v,keys+'.'+k)
 nested(json.loads(x[1]))
