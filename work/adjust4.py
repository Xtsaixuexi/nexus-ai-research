from pathlib import Path
b=Path('work/v4/radar')
def edit(f,fn):
 p=b/f;s=fn(p.read_text(encoding='utf-8-sig'));p.write_text(s,encoding='utf-8')
def ui(s):
 s=s.replace('const keys=[...new Set([...route.filter((_,i)=>i%2),...refs.split(\' \')])]','''const keys=[...new Set([...route.filter((_,i)=>i%2),...refs.split(' ')])].sort((a,b)=>docs[b].date.localeCompare(docs[a].date))''')
 s=s.replace('姓名和连线均可追溯。','点击人物可以跨节目追访。').replace('只看这条线的访谈 ↓','筛选相关访谈 ↓')
 s=s.replace('这里没有李沐与 Guestrin 直接对谈的依据。','这里没有李沐与 Guestrin 直接对谈的依据。')
 s=s.replace('const bundle=peek?', 'const bundle=peek?')
 s=s.replace('t.show,t.date,names(who(t)),t.q',"""t.show,t.date,names(who(t)),t.guests.includes('smola')?'Boson AI 李沐的合伙人 Smola'.replace(' 李沐的合伙人',''):'',t.guests.includes('kp')?'Karpathy Andrej':t.guests.includes('mark')?'扎克伯格 Meta':t.guests.includes('wang')?'王 Alexandr Wang Meta':t.guests.includes('yann')?'杨立昆 LeCun AMI Labs':'',t.q""".replace("'Boson AI 李沐的合伙人 Smola'.replace(' 李沐的合伙人','')","'Boson AI Smola'"))
 s=s.replace('当前范围内没有匹配节目。李沐近期的公开演讲与署名见上方专题，无法据此认定有采访。','当前范围内没有匹配节目。可调整时间、主题或姓名。李沐的近期公开材料另见上方「李沐与 Boson」。')
 s=s.replace('.chain a{font-size:10px;flex:0 1 35px}', '.chain a{font-size:10px;flex:0 1 38px}').replace('.chain .dot{font-size:11px;flex-basis:53px;padding:7px 3px}', '.chain .dot{font-size:11px;flex-basis:57px;padding:7px 2px}')
 s=s.replace('const keys=[...new Set([...route.filter((_,i)=>i%2),...refs.split(\' \')])]\\n','''const keys=[...new Set([...route.filter((_,i)=>i%2),...refs.split(' ')])].sort((a,b)=>docs[b].date.localeCompare(docs[a].date))
''')
 s=s.replace('target.attachShadow','target.attachShadow')
 s=s.replace('录音日期。','录音日期。')
 s=s.replace('const show=items.filter', 'const show=items.filter')
 return s
edit('interviews.js',ui)
edit('interviews.py',lambda s:s.replace("if k not in ids:", "if k not in ids:").replace("alias=name+(' Tianqi Chen' if k=='tianqi' else '')","alias=name+{'tianqi':' Tianqi Chen','wang':' Meta','lian':' Meta 郑连民'}.get(k,'')").replace(" Meta 郑连民"," Meta").replace("    shell=shell.replace('<section", """    shell=shell.replace('</style>', '#newTalks[hidden]{display:none!important}nav{flex-wrap:wrap;row-gap:4px}@media(max-width:520px){nav{column-gap:8px}nav button{font-size:12px;padding-left:0;padding-right:0}}</style>')
    shell=shell.replace('<section"""))
edit('studio.js',lambda s:s.replace("['mu','lian','李沐 × Zheng']","['mu','lian','李沐 × Zheng'],['mark','wang','Zuckerberg × Wang']"))
edit('test_paths.cjs',lambda s:s.replace('>=20)','>=23)'))

