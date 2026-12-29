import sys
sys.path.insert(0,'work/v4/radar')
import interviews as v,refresh as r,curation as c
v.export()
d=r.prior(r.OUT)
r.OUT.write_text(r.render(d),encoding='utf-8')
a=v.attach(c.build())
print(len(a['nodes']),len(a['edges']),len(a['recent']['entries']),len(d['items']))

