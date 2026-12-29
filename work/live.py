import json,refresh
r,s=refresh.collect()
print([(x['source'],x['error']) for x in s if x['error']])
snap=refresh.combine(r,s,{},refresh.datetime.now(refresh.TZ))
print(snap['live'],len(s))
open('work/first.json','w',encoding='utf-8').write(refresh.pack(snap))
