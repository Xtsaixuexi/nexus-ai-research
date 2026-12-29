from prepare import *
xp=[]
for k in ['P02','W06','W02','W03','W04','X01']:
 r=read(w/(k+'.json'))
 a=r['align'];r.update(key=k+'h',focus=int(a['begin'])-3,override=True,keep=True)
 if k=='P02':r.update(times=[220.2,221.82,223.91,225.24,226.44,228.1,229.1,229.48,229.83,230.26,230.65])
 xp.append(r)
new('hd.json',xp)
