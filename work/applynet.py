from pathlib import Path
base=Path('work/v3/radar')
def load(name):return (base/name).read_text(encoding='utf-8-sig')
def write(n,s):(base/n).write_text(s,encoding='utf-8')
p='refresh.py'
s=load(p).replace('import curation,weave','import curation,weave,bylines').replace("    lib['window']=","    lib['weave']['overlaps']=bylines.overlaps(data.get('items',[]))\n    lib['window']=")
s=s.replace("read('desk.js')+'\\n'+read('studio.js')","read('desk.js')+'\\n'+read('constellation.js')+'\\n'+read('bylines.js')+'\\n'+read('studio.js')")
write(p,s)
p='evidence.py'
s=load(p).replace('def index(data):','def index(data):\n    from weave import ADMIN').replace("            field=' '.join([x['title'],x['source']])","            if urlsplit(x.get('url','')).hostname=='github.com' and ADMIN.search(x['title']):continue\n            field=' '.join([x['title'],x['source']])")
write(p,s)
p='../../build3.py'
write(p,load(p).replace('t=r.render(d)',"d['themes']=r.evidence.index(d)\nt=r.render(d)"))
p='constellation.js'
s=load(p).replace(" const maxMobile=innerWidth<710\n // Small layouts stack the primary path. Desktop gets two rows of branch nodes.\n","")
s+="""
matchMedia('(max-width: 710px)').addEventListener('change',()=>{if(el('atPlot'))drawPaths()})
"""
write(p,s)
p='studio.js'
s=load(p)
a=s.index(" el('atPlot').innerHTML=`<div class=\"plotTop3\">")
b=s.index(" el('atOptions').innerHTML=heading",a)
raw=s[a:b]
linear=raw[raw.index('<div class="journey3'):raw.index('<div class="plotBottom3">')]
s=s[:a]+''' const canSky=route.nodes.length<=4&&(innerWidth>710||route.nodes.length<=3)
 const sky=canSky&&pathLayout==='network'
 const simple=`'''+linear+'''`
 el('atPlot').innerHTML=`<div class="plotTop3">${label('EVIDENCE PATH　/　'+e.length+' 步')}${canSky?`<div class="modes3">${nxbtn('关系网络',"neighborhoodMode('network')",sky)}${nxbtn('只看路径',"neighborhoodMode('path')",!sky)}</div>`:'点击节点查看依据'}</div>${sky?showNetwork(route):simple}<div class="plotBottom3">${sky?'实线为选中路径，虚线为相邻关系。点节点查看出处。':'路径可反向查阅，核验资料保留原始方向。'}${jump('导出路径 ↓','pathNote()')}</div>`
'''+s[b:]
s=s.replace("querySelectorAll('.leg3')","querySelectorAll('.leg3,.verb3')")
s=s.replace('每轮便宜四成，整通电话却更贵？','每轮模型费少四成，整通电话却更贵？').replace('一项三国客服试验把模型费用拆到每一轮和整通电话。','一项覆盖三国的客服研究分别计算了每轮和整通电话的模型费。')
s=s.replace("${pane(heading('跨来源对读'", "${overlapBlock(2)}${pane(heading('跨来源对读'")
s=s.replace("${pane(heading('回到原始报告')","${overlapBlock(6)}${pane(heading('延伸思考 · 编辑判断')")
s=s.replace(" ${x.repoConflict?", " ${W.overlaps.map((t,k)=>t.a===i||t.b===i?`<p>${jump('与另一篇论文有 '+t.names.length+' 个署名重合 →','overlapDetail('+k+')','outline')}</p>`:'').join('')}\n ${x.repoConflict?")
s=s.replace(' <div class="nxquiet">${W.rows[v].topics', ''' ${D.items[v].extract?.summary?`<p class="brief3">${esc(D.items[v].extract.summary)}</p>`:''}
 <div class="nxquiet">${W.rows[v].topics''')
s=s.replace('''<div class="nxline thin">${jump(e.verb+'　'+byId(reverseEnd(e,id))+' →',"routeTo('"+id+"','"+reverseEnd(e,id)+"')")}${link(e.url,'出处')}</div>''','''<div class="thin"><div class="nxline">${jump(byId(e.a)+' · '+e.verb+' · '+byId(e.b),"routeTo('"+id+"','"+reverseEnd(e,id)+"')")}${link(e.url,'出处')}</div><span class="nxquiet">${esc(e.claim)}</span></div>''')
s=s.replace("function nxSearch(value=''){","""W.overlaps.forEach((t,k)=>addDoc('署名',overlapTitle(t),t.names.length+' 个署名重合','overlapDetail('+k+')',t.names.join(' ')+' '+t.papers.join(' '),1))
function nxSearch(value=''){""").replace("'节点','拆解','交流','论文'","'节点','拆解','交流','署名','论文'")
write(p,s)

