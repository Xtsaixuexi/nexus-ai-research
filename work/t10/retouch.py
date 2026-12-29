from prepare import *
p=w/'prepare.py'
s=loadstr(p).replace("我们会选择成为什么样的人——','当我们不再需要工作','来维持生计的时候？","我们会选择成为什么样的人，','当我们不再需要','为了生存而工作时？").replace('一旦工作失去了意义，','人若没有一份有意义的工作，')
s=s.replace("  a=d['align']", """  if k in ['G06','P01','P03']:
   extra=read(w/(k+'a.json'))['frames']
   if k=='G06':fr={str(i):r for i,r in enumerate(extra)};idx='24678'
   if k=='P03':fr={str(i):r for i,r in enumerate(extra)};idx='02478'
   if k=='P01':fr['0']=extra[4]
  if k=='E02':idx='1246'
  if k=='E06':idx='2346'
  if k=='F04':idx='2456'
  a=d['align']""")
put(p,s)
p=w/'render.cjs'; s=loadstr(p).replace('G02 P01 W01 X02','G02 P01 W04 X01').replace('width:181%;left:-40.5%;object-position:50% 20%','width:181%;left:-40.5%;object-position:50% 37%')
s=s.replace("await render(select('F01 F02 F03 F04 F05 F06 F07'),4,324","await render(select('F01 F02 F03 F04 F05 F06 F07'),7,246")
put(p,s)
p=w/'gallery.py';put(p,loadstr(p).replace('right:12px;top:12px;', 'right:9px;top:12%;opacity:0;transition:opacity .15s;').replace('</style>','.picture:hover .zoom,.picture:focus-visible .zoom{opacity:1}\n</style>'))
p=w/'test.cjs';put(p,loadstr(p).replace("p.locator('[data-card=", "p.locator('.chips [data-card="))
p=w.parent/'release10.py'
put(p,loadstr(w.parent/'release9.py').replace('v9','v10').replace("    if f.as_posix() not in held:","    if f.as_posix() not in held and (not (out/f).is_file() or (out/f).read_bytes()!=(v10/f).read_bytes()):"))
