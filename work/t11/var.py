from assemble import *
import numpy as np,csv
cache=w.parent/'b9'
sys.path.insert(0,str(cache/'deps'));sys.path.insert(0,str(w.parent.parent/'outputs/radar'))
from financebench import Encoder
data=rd('bench.json')
rows=data['rows'];qs=data['eval']
model=Encoder('zh',cache,4)
q=model.encode([x['q'] for x in qs],True,False)[0]
v0=model.encode([x['zh'] for x in rows],False,False)[0]
v1=model.encode([x['zh']+' '+x['context'] for x in rows],False,False)[0]
s=q@v1.T
for i,r in enumerate(qs):
 assert np.allclose(q[i]@v0.T,[dict(r['hits'])[x['key']] for x in rows],atol=.000025)
 r['reviews']=[[rows[j]['key'],round(float(s[i,j]),5)]for j in np.argsort(-s[i],kind='stable')]
 r['vRank']=min(j for j,(key,n)in enumerate(r['reviews'],1)if key in r['targets'])
print([r['vRank'] for r in qs])
for a in ['rank','vRank']:print(sum(x[a]==1 for x in qs),sum(x[a]<=5 for x in qs),sum(1/x[a] for x in qs)/len(qs))
k=v/'寄语检索全量结果.csv';csvrows=list(csv.reader(k.open(encoding='utf-8-sig',newline='')))
with k.open('w',encoding='utf-8-sig',newline='')as out:
 cw=csv.writer(out);cw.writerow(csvrows[0]+['加语境名次','加语境余弦','语境或编辑标题'])
 for a in csvrows[1:]:
  key=a[5];r=qs[int(a[0])-1];names=dict(r['reviews']);cw.writerow(a+[list(names).index(key)+1,names[key],next(y['context']for y in rows if y['key']==key)])
js(w/'both.json',data)
