from pathlib import Path
b=Path('work/v4/radar')
def read(f):return (b/f).read_text(encoding='utf-8-sig')
def put(f,s):(b/f).write_text(s,encoding='utf-8')
put('refresh.py',read('refresh.py').replace('import curation,weave,bylines','import curation,weave,bylines,interviews').replace("lib['atlas']=curation.build()","lib['atlas']=interviews.attach(curation.build())").replace("read('footprints.js')+'\\n'+read('studio.js')","read('footprints.js')+'\\n'+read('interviews.js')+'\\n'+read('studio.js')"))
s=read('studio.js').replace("'我的笔记','交叉阅读']","'我的笔记','交叉阅读','近期访谈']").replace("[1,10].includes(n)","[1,10,11].includes(n)").replace("[1,6,10].includes(n)?[6,10,1]","[1,6,10,11].includes(n)?[6,10,1,11]").replace("notesPage,groupPage][n]","notesPage,groupPage,recentPage][n]")
s=s.replace("function nxStart(){nxTo(0)}","""let episodeFocus=''
function nxStart(){nxTo(0)}
function readEpisode(k){episodeFocus=k;nxTo(11)}
function recentPage(){
 NX.innerHTML='<div id="recentViewer"></div>'+nxfoot()
 mountRecent(el('recentViewer'),A.recent,{trace:(a,b)=>routeTo(a,b),id:episodeFocus})
 episodeFocus=''
}
function recentShortcut(){
 const rows=A.recent.entries.filter(t=>t.date>='2026-09-23')
 return pane(heading('近期访谈',jump('近 90 天 · '+rows.length+' 期 →','nxTo(11)'))+rows.slice(0,3).map(t=>`<button class="compareintro" onclick="readEpisode('${t.id}')">${badge(t.date.slice(5),'green')}<span>${esc(t.guests.map(i=>A.recent.names[i]).join('、'))}　·　${esc(t.q)}</span></button>`).join(''))
}
""")
s=s.replace("${pane(heading('研究工具'", "${recentShortcut()}${pane(heading('研究工具'")
s=s.replace("${e.talk!==null?jump('背景与追问'", """${e.episode&&A.recent.entries.some(t=>t.id===e.episode)?jump('看访谈拆解',"readEpisode('"+e.episode+"')"):e.talk!==null?jump('背景与追问'""")
s=s.replace("const v=people[id],c=v.contact,near=", "const episodes=A.recent.entries.filter(t=>[...t.hosts,...t.guests].includes(id))\n const v=people[id],c=v.contact,near=")
s=s.replace('''<h3>公开依据 · ${es.length}</h3>''','''${episodes.length?`<h3>访谈与专访 · ${episodes.length}</h3>${episodes.map(t=>`<div class="thin">${jump(t.date+'　'+t.q,"readEpisode('"+t.id+"')")}</div>`).join('')}`:''}<h3>公开依据 · ${es.length}</h3>''')
s=s.replace('function nxSearch(value=',"""A.recent.entries.forEach(t=>addDoc('访谈',t.q,t.date+' · '+t.show,"readEpisode('"+t.id+"')",[t.topic,t.what,t.ask,t.cue,...t.hosts.concat(t.guests).map(k=>A.recent.names[k])].join(' '),3,t.url))
function nxSearch(value=""").replace("'交流','署名','跨仓'","'交流','访谈','署名','跨仓'")
s=s.replace("['meta','qwen','Meta × Qwen4']","['meta','qwen','Meta × Qwen4'],['mu','carlos','李沐 × Guestrin'],['dwark','lex','Dwarkesh × Lex'],['mu','lian','李沐 × Zheng']")
s=s.replace("let limit=p.nodes.includes('same')?", """let limit=p.nodes.includes('summit')?'这两位演讲者出现在同一张大会日程上，分属不同场次。无法由此证明见面、对谈或项目合作。':p.nodes.includes('same')?""")
s=s.replace('两条最短路径','两条最短路径').replace("research-mu","research-mu")
s=s.replace("nxStart()\n","if(location.hash==='#recent')nxTo(11);else nxStart()\n")
s=s.replace("if(location.hash==='#recent')nxTo(11);else nxStart()","if(location.hash==='#recent')nxTo(11);else{\nnxStart()\n}")
put('studio.js',s)
for name in ('paths.js','constellation.js'):
 put(name,read(name).replace("['论文署名','初版作者'","['论文署名','论文合著','项目贡献','初版作者'"))
p='test_paths.cjs'
s=read(p).replace("console.log(ids.length**2+",'''const R=A.recent
assert.ok(R.entries.filter(t=>t.date>='2026-09-23').length>=20)
for(const t of R.entries)for(const h of t.hosts)for(const g of t.guests)assert.ok(A.edges.some(e=>e.a===h&&e.b===g&&e.episode===t.id))
assert.ok(publicPaths(A.edges,'dwark','lex').some(r=>r.nodes.includes('daniel')))
assert.ok(publicPaths(A.edges,'mu','lian').some(r=>r.nodes.includes('summit')))
assert.ok(!A.edges.some(e=>e.direct&&e.a==='summit'))
console.log(ids.length**2+''')
put(p,s)
p='verify.py'
put(p,read(p).replace('    d=refresh.prior(refresh.OUT)',"""    import interviews
    require(interviews.standalone(interviews.data())==refresh.read('network.html')==(HERE.parent/'AI研究者与团队-关注清单和关系图.html').read_text(encoding='utf-8'),'访谈页未同步')
    d=refresh.prior(refresh.OUT)"""))
p='../../release3.py'
put('../../release4.py',read(p).replace('v3','v4').replace("held=['公开交流记录.csv','AI关注清单.csv','AI研究者与团队-关注清单和关系图.html']","held=['公开交流记录.csv','AI关注清单.csv']").replace('v4/held[-1]',"v4/'AI研究者与团队-关注清单和关系图.html'"))
for n in ('old','reg','screens','new-ui'):
 z='../../'+n+'3.cjs'
 put('../../'+n+'4.cjs',read(z).replace('work/v3','work/v4').replace('shot3-','shot4-').replace("length,53)","length,await p.evaluate(()=>A.edges.length+1))"))

