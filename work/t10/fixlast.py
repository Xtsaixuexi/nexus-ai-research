from prepare import *
p=w/'prepare.py'
s=loadstr(p)
s=s.replace("fr={f['jpg'].split('_')[1][0]:f for f in d['frames']}","fr={f['jpg'].split('_')[1][0]:f for f in d['frames']}")
s=s.replace("  a=d['align']", """  if k=='P03':
   extra=read(w/'P03b.json')['frames'];fr={str(i):r for i,r in enumerate(extra)};idx='12456'
  choices=read(w/'choices.json')
  if k in choices:
   extra=read(w/(k+'h.json'))['frames']
   fr={chr(48+int(f['jpg'].split('_')[1].split('.')[0])):f for f in extra};idx=choices[k]
   assert len(idx)==len(z)
  a=d['align']""")
put(p,s)
new('choices.json',{'G07':'012456'})
p=w/'render.cjs'
s=loadstr(p).replace('#P03 article:first-child img{width:189%;height:189%;left:-89%;top:-23%}', '#P03 article:first-child img{width:112%;height:112%;left:-6%;top:-2%}').replace('#G03 article:first-child img{width:148%;height:148%;left:-28%;top:-42%}', '#G03 article:first-child img{width:194%;height:194%;left:-56%;top:-77%}')
put(p,s)
p=w/'update.py'
put(p,loadstr(p).replace('「访谈原话与视频.csv」列出','「访谈对读.csv」列出 17 组对读。「访谈原话与视频.csv」列出'))

