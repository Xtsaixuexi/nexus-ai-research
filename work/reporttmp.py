import refresh
d=refresh.prior(refresh.OUT)
print(d['stamp'],d['previous'])
for x in d['items']:
 if x['seen']==d['stamp'] and x['date'][:10]>='2026-12-18' and x['kind'] not in ('X 线索','新仓','数据集'):
  print(x["date"][:10],x["kind"],x["source"][:22],x['title'][:83])
