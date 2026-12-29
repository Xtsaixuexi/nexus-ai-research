// Nexus 3. Local editorial layer. Core experiments and historical reader live in desk.js and panel.html.
const A=L.atlas,W=L.weave,chapters=L.notes,people=Object.fromEntries(A.nodes.map(x=>[x.id,x]))
const names=['研究简报','同题地图','发版回放','预测实验','情报库','机会发现','关系探索','深度拆解','实验室','我的笔记','交叉阅读','近期访谈']
const mainTabs=[0,6,7,5,8,4]
const noteKey='reading.v3',memKey='aid2.'+noteKey
const label=(s,c='')=>`<span class="ey3 ${c}">${esc(s)}</span>`
const pane=(h,extra='')=>`<section class="nxpanel nxpad ${extra}">${h}</section>`
const heading=(title,side='')=>`<div class="nxline hd3"><h2>${esc(title)}</h2>${side}</div>`
const popClose=()=>{if(el('pop').open)el('pop').close()}
const code3=i=>String(i+1).padStart(2,'0')
const byId=id=>people[id].name
const glyphs={人物:'人',团队:'组',访谈:'访',项目:'项',作品:'文',账号:'@'}
const nButton=(id,txt,cls='nxaction')=>jump(txt||byId(id),"entity('"+id+"')",cls)
const gButton=(id,txt,cls='nxaction')=>jump(txt||W.groups[id].name,'readGroup('+id+')',cls)
const cButton=(id,txt,cls='nxaction')=>jump(txt||L.cases[id].title,'readStory('+id+')',cls)
const linkList=arr=>arr.map(([txt,url])=>link(url,txt)).join('')
const categories=[['全部',[]],['自动科研',[0,3,4,7,8]],['智能体',[11,13,12]],['记忆系统',[2,5,14]],['语音产品',[6,9,12]],['模型与算力',[1,10,15,16]]]
let noteShelf=read(noteKey,{}),spotlight=3,readingId=12,readingFilter=0,localGroup=0,selectedArticle=-1
if(!noteShelf||Array.isArray(noteShelf)||typeof noteShelf!=='object')noteShelf={}
const isWritten=s=>!!s&&(!!s.body||!!s.stage&&s.stage!=='需要补证')
const hasText=i=>isWritten(noteShelf[i])
const when3=x=>x.seen===D.stamp?(x.change||'本轮收录'):'历史'
const kind3=x=>x.kind==='议题'?'Issue':x.kind
function nxTop(n){
 nxPage=n
 let tab=[1,10,11].includes(n)?6:[2,3].includes(n)?8:n===9?7:n
 el('nxlinks').innerHTML=mainTabs.map(i=>nxbtn(names[i],'nxTo('+i+')',i===tab)).join('')
}
let episodeFocus=''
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

function nxTo(n){
 popClose()
 if(n===4){go(0);return}
 document.body.classList.add('nx-mode');nxTop(n)
 window.scrollTo(0,0)
 ;[home,mapView,replay,journal,null,flowView,atlasPage,readerPage,labPage,notesPage,groupPage,recentPage][n]()
 const band=[1,6,10,11].includes(n)?[6,10,1,11]:[2,3,8].includes(n)?[8,2,3]:[7,9].includes(n)?[7,9]:[]
 if(band.length)NX.insertAdjacentHTML('afterbegin',`<div class="sub3">${band.map(i=>nxbtn(i===6?'人物与项目':i===8?'动手实验':i===7?'研究专题':i===9?'我的笔记 · '+queueStories.filter(hasText).length:names[i],'nxTo('+i+')',n===i)).join('')}${n===6?jump('关注清单与对话 ↗','go(4)'):''}</div>`)
}
const queueStories=[12,6,13,0,14,1,3,11,7,16,5,10,15,2,4,8,9]
const leads=[
 ['语音与商业','每轮模型费降了四成，整通电话却更贵？','一项覆盖三国的客服研究分别计算了每轮和整通电话的模型费。换个分母，就会改变是否值得上线的判断。',12,'算一笔账','costLab()'],
 ['关系追踪','李沐和 Meta，公开证据能连到哪一步？','一条线从论文精读出发，另一条经过《动手学深度学习》的合著者。逐段查看证据，区分解读、署名和合作。',6,'查看关系路径',"routeTo('mu','meta')"],
 ['评测复现','程序没排序，评测为什么还给满分？','一个候选程序可能改变了下一个候选的输入。用 720 种排列交换次序，看看对照组会发生什么。',0,'运行实验','sortLab()'],
 ['智能体日志','同一条日志，工具到底运行了吗？','同一位测试者在两个 SDK 仓库报告了日志歧义。用 30 条合成记录，算出只看返回文字和错误标记，至少会判错几次。',11,'运行实验','traceLab()']
]
const leadOrder=[3,0,1,2]
const icon3=(n)=>['M5 12h14m-6-6 6 6-6 6','M5 8v12l7-4 7 4V4H5z','M3 17l6-6 4 4 8-10m-6 0h6v6','M3 5h7v14H3zm11 0h7v14h-7z'][n]
const mark3=(k=0)=>`<svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="${icon3(k)}"/></svg>`
function heroPlot(j){
 if(j===3){
  const a=traceDemo(),before=traceBound(a,['output','error']),after=traceBound(a,['output','error','started'])
  const cell=(row,t)=>`<span class="hBar"><span>${t}</span><b>${row.best} <small>/ ${row.n}</small></b></span><span class="hCells">${Array.from({length:row.n},(_,i)=>`<i class="${i<row.best?'':'missed'}"></i>`).join('')}</span>`
  return `<button class="costgraphic demoTrace" aria-label="运行日志实验" onclick="traceLab()"><span class="nxline">${label('实验 01　/　最多能判对几条')}<span class="base3">合成样本</span></span>
  ${cell(before,'仅返回文字和错误标记')}${cell(after,'增加「是否进入工具」')}<span class="nxline caption3"><span><i></i> 可判对　<i class="missed"></i> 至少判错　·　每格一条</span>${mark3(0)}</span></button>`
 }
 if(j!==0){
  let g=j===1?[['mu','李沐'],['llama','Llama 3'],['aston','Aston Zhang'],['meta','Meta']]:[['','共享 · A 先'],['','共享 · B 先'],['','隔离 · A 先'],['','隔离 · B 先']]
  if(j===2)return `<div class="hbox">${label('B 的通过次数　/　四组对照')}<div class="probe3">${g.map(([a,b],i)=>`<button onclick="sortLab(${i})"><small>${b}</small><b>${i?1:720}<i> / 720</i></b></button>`).join('')}</div></div>`
  return `<div class="heronet"><svg viewBox="0 0 100 100" preserveAspectRatio="none"><g stroke-width=".42" fill="none" stroke="#8bdfbd"><path d="M16 48Q20 20 50 20T84 48"/><path stroke="#e9b46e" d="M16 48Q20 80 50 80T84 48"/></g></svg>${g.map(([id,l],i)=>nButton(id,l,'node3 n'+i)).join('')}</div>`
 }
 return `<button class="costgraphic" aria-label="查看每通电话成本怎么算" onclick="costLab()"><span class="nxline">${label('MODEL COST　/　模型费')}<span class="base3">以原流程为 1</span></span>
 <span class="costAxis"><i>0</i><i>0.5</i><i>1.0</i><i>1.5</i><i>2.0</i></span>
 <span class="plot3"><span class="baseline3"></span><span class="cb3 cbA"><span>单轮</span><b>0.6×</b></span><span class="cb3 cbB"><span>整通</span><b>1.8×</b></span></span>
 <span class="nxline caption3"><span>预印本中的成本分析，数值取近似</span>${mark3(0)}</span></button>`
}
function changeLead(j){
 spotlight=(j+leads.length)%leads.length
 let [k,t,d,id,cta,fn]=leads[spotlight],i=spotlight
 el('lead3').innerHTML=`<div class="featurecopy"><div class="badgebar">${label('本期精读　/　'+k)}<span class="topstamp">2026.12</span></div><h2>${esc(t)}</h2><p>${esc(d)}</p>
 <div class="actline">${i===3?jump('运行实验　→',fn,'inkbtn solid'):i===1?jump(cta+'　→',fn,'inkbtn solid'):cButton(id,'读完整拆解　→','inkbtn solid')}${i===3?cButton(11,'看两份报告','inkbtn'):i===1?jump('看精读目录','talkDetail(11)','inkbtn'):jump(cta,fn,'inkbtn')}</div>
 <div class="pager3">${leadOrder.map((n,k)=>`<button title="${esc(leads[n][1])}" aria-label="精读 ${k+1}" aria-pressed="${i===n}" onclick="changeLead(${n})"></button>`).join('')}<span>0${leadOrder.indexOf(i)+1} / 04</span></div></div><div class="featureviz">${heroPlot(i)}</div>`
}
function summaryHome(){
 let feed=current.filter(x=>x.change&&x.kind!=='X 线索')
 let seen=new Set(),a=[...feed,...week.filter(hit),...week].filter(x=>{if(seen.has(x.source)||W.rows[D.items.indexOf(x)]?.admin||/^(?:docs?\b|typo|chore|bump|update dependencies)|signed the CLA/i.test(x.title)||x.kind==='X 线索')return false;seen.add(x.source);return true}).slice(0,5)
 return pane(heading('本轮线索',jump('查看 '+changes.length+' 条变化 →',"go(0,0,'diff')"))+a.map(x=>itemRow(D.items.indexOf(x))).join('')+'<p class="nxnote">按变化和关注词选取，每路最多一条。历史或本轮重复收录会单独标记。</p>')
}
function storyRow(i,j){
 let n=chapters[i],c=L.cases[i]
 return `<button class="storyrow" onclick="readStory(${i})"><span class="seq3">${code3(j)}</span><span><span class="badgebar">${badge(c.theme,j%2?'blue':'green')}<small>${n.refs.length} 份材料${hasText(i)?'　·　有笔记':''}</small></span><strong>${esc(c.title)}</strong><span class="blurb3">${esc(n.what)}</span></span>${mark3()}</button>`
}
function home(){
 NX.innerHTML=`<div class="landing3"><div class="nxline"><div class="nxline title3"><h1>研究简报</h1><span class="clock3">${time}　北京时间</span></div><button class="nxstatus" onclick="go(6)"><i class="${errors.length?'warn':''}"></i>${D.stats.length-errors.length} / ${D.stats.length} 路无报错　·　${current.length} 条收录　↗</button></div></div>
 <a href="AI交流Benchmark.html" style="display:flex;align-items:center;gap:16px;flex-wrap:wrap;background:#073e36;color:#fcfaef;padding:14px 22px;border-radius:14px;margin:0 0 16px;text-decoration:none"><b>AI 交流 Benchmark</b><span style="font-size:13px;color:#ceecdd">跨年比较 · 视频库 · 技术观点</span><b style="margin-left:auto;font-size:14px">查看跟踪优先级　↗</b></a>
 <a href="AI论文与思想追踪.html" style="display:flex;align-items:center;gap:16px;flex-wrap:wrap;background:#23534c;color:#fcfaef;padding:14px 22px;border-radius:14px;margin:0 0 16px;text-decoration:none"><b>AI 论文与思想追踪</b><span style="font-size:13px;color:#ceecdd">13 本期刊 · 引用关系 · 预测回放</span><b style="margin-left:auto;font-size:14px">浏览论文与证据　↗</b></a>
 <a href="AI金融访谈研究台.html" style="display:flex;align-items:center;gap:16px;flex-wrap:wrap;background:#172f45;color:#fcfaef;padding:14px 22px;border-radius:14px;margin:0 0 16px;text-decoration:none"><b>AI × 金融</b><span style="font-size:13px;color:#ceecdd">访谈叠屏 · 财报时点 · 检索实测</span><b style="margin-left:auto;font-size:14px">打开金融研究台　↗</b></a>
 <section class="feature3" id="lead3"></section>
 <div class="layout3"><div class="nxstack">${pane(heading('值得拆开的四个问题',jump('全部 '+chapters.length+' 篇 →','nxTo(7)'))+[6,11,14,1].map(storyRow).join(''),'stories3')}
 ${summaryHome()}${echoStrip(true)}</div>
 <div class="nxstack">${pane(heading('沿证据找关系',jump('探索 →','nxTo(6)'))+`<button class="mini3" onclick="routeTo('mu','meta')"><span class="nxline"><b>李沐</b><small>两条最短路径</small><b>Meta</b></span><span class="mini3net"><i></i><u>精读 Llama 3</u><u>合著人 Aston</u><i></i></span><span>谁解读过论文，谁参与了研究？</span></button>`)}
 ${recentShortcut()}${pane(heading('研究工具',jump('实验室 →','nxTo(8)'))+[['日志可辨识性','导入样本','traceLab()'],['评测污染','720 组排列','sortLab()'],['选优偏差','12,000 次模拟','biasLab()'],['发版回放',study.rows.length+' 条记录','nxTo(2)'],['我的预测',forecasts.length+' 条判断','nxTo(3)']].map(([t,v,f])=>`<button class="tool3" onclick="${f}"><span>${t}</span><small>${v}　↗</small></button>`).join(''))}
 ${overlapBlock(2)}${pane(heading('跨来源对读',jump('全部 →','nxTo(10)'))+W.bridges.slice(0,4).map(b=>`<button class="compareintro" onclick="readGroup(${b.topic})">${badge(W.groups[b.topic].name,'green')}<span>${esc(W.groups[b.topic].question)}</span></button>`).join(''))}</div></div>`+nxfoot()
 changeLead(spotlight)
}
function itemRow(i,why=''){
 const x=D.items[i]
 return `<div class="ir3"><div class="badgebar">${badge(kind3(x),'blue')}<small>${esc(x.source)}　·　${agoDate(x.date)}</small>${x.change?badge(x.change,'green'):x.seen!==D.stamp?badge('历史'):''}</div><button class="irTitle" onclick="nxCard(${i})">${esc(x.title)}</button><div class="nxline">${why?`<span class="nxquiet">${esc(why)}</span>`:itemTeaser(x)}${jump('查看依据 →','nxCard('+i+')')}</div></div>`
}
function itemTeaser(x){
 const i=D.items.indexOf(x),r=W.rows[i];if(!r)return ''
 return `<div class="badgebar">${r.chapters.slice(0,1).map(j=>cButton(j,'精读 · '+L.cases[j].theme)).join('')}${r.topics.slice(0,2).map(([j])=>gButton(j)).join('')}${x.extract?.summary?badge('附摘录'):''}</div>`
}


let atlasFrom='mu',atlasTo='meta',routeMode='all',routeIndex=0,atlasPaths=[],pinNode='',routeEdge=0
const quickPairs=[['mu','meta','李沐 × Meta'],['mu','higgs','李沐 × Higgs'],['kp','dm','Karpathy × DeepMind'],['yann','meta','LeCun × Meta'],['oai','ant','OpenAI × Anthropic'],['meta','qwen','Meta × Qwen4'],['mu','carlos','李沐 × Guestrin'],['dwark','lex','Dwarkesh × Lex'],['mu','lian','李沐 × Zheng'],['mark','wang','Zuckerberg × Wang']]
const edgeEnds=e=>[e.a,e.b]
const incident=id=>A.edges.map((e,i)=>({...e,i})).filter(e=>edgeEnds(e).includes(id))
const reverseEnd=(e,id)=>e.a===id?e.b:e.a
function routeTo(a,b,mode='all',ix=0){atlasFrom=a;atlasTo=b;routeMode=mode;routeIndex=ix;pinNode='';routeEdge=0;nxTo(6)}
function routeChange(a,b){atlasFrom=a;atlasTo=b;pinNode='';routeIndex=routeEdge=0;drawPaths()}
function atlasOpts(cur){
 return [...new Set(A.nodes.map(n=>n.kind))].map(k=>`<optgroup label="${k}">${A.nodes.filter(n=>n.kind===k).map(n=>`<option value="${n.id}" ${cur===n.id?'selected':''}>${esc(n.name)}</option>`).join('')}</optgroup>`).join('')
}
function atlasPage(){
 NX.innerHTML=nxIntro('关系探索','从人物走到团队、论文和项目。每一段都能打开依据，路径可以双向查阅。',jump('导出 '+A.edges.length+' 条关系 ↓','edgeCSV()','outline'))+
 `<div class="nxbtns" id="pairpick"></div><div class="atlas3"><div class="nxpanel"><div class="nxcell"><div class="atcontrol3"><label>起点<select aria-label="关系起点" id="from3" onchange="routeChange(this.value,atlasTo)"></select></label>${jump('⇄','routeChange(atlasTo,atlasFrom)','outline')}<label>终点<select aria-label="关系终点" id="to3" onchange="routeChange(atlasFrom,this.value)"></select></label></div>
 <div class="nxline"><div class="nxbtns" id="scope3"></div><span class="nxquiet">${A.nodes.length} 个节点　·　${A.edges.length} 条依据</span></div></div>
 <div id="atPlot"></div><div class="nxpad" id="atOptions"></div></div>
 <div class="nxpanel nxpad evidence3" id="atSide"></div></div>
 <div class="nxpanel nxpad gap"><div class="nxline hd3"><div><h2>公开交流与作品</h2><p class="nxquiet">按资料日期整理，点击看原话出处和后续问题。</p></div><select id="talkType" aria-label="交流类别" onchange="showTalks(this.value)">${['所有类别',...new Set(A.talks.map(t=>t['类别']))].map(s=>`<option>${esc(s)}</option>`).join('')}</select></div><div class="talks3" id="talks3"></div></div>`+nxfoot()
 drawPaths();showTalks('所有类别')
}
function showTalks(k){
 el('talks3').innerHTML=A.talks.map((t,i)=>k!=='所有类别'&&k!==t['类别']?'':`<button onclick="talkDetail(${i})"><small>${esc(t['日期'])}　·　${esc(t['类别'])}</small><strong>${esc(t['问题'])}</strong><span>${esc(t['参与者'])}</span></button>`).join('')
}
function talkDetail(i){
 let t=A.talks[i],ids=[...new Set(A.edges.filter(e=>e.talk===i).flatMap(edgeEnds))]
 let connected=W.rows.flatMap((r,k)=>r.talks.includes(i)?[k]:[])
 showDialog('公开资料 · '+t['类别'],`<p class="nxquiet">${esc(t['日期'])}　${esc(t['参与者'])}</p><h3>${esc(t['问题'])}</h3><p>${esc(t['内容'])}</p>
 <div class="nxcalc"><b>值得追问</b><p>${esc(t['延伸方向'])}</p></div><div class="badgebar">${ids.map(n=>nButton(n,null,'outline')).join('')}</div>
 <div class="links row gap">${linkList(t.refs)}</div><p class="nxquiet">${esc(t['核验说明'])}</p>${connected.map(k=>itemRow(k)).join('')}`)
}
function drawPaths(){
 el('from3').innerHTML=atlasOpts(atlasFrom);el('to3').innerHTML=atlasOpts(atlasTo)
 el('pairpick').innerHTML=quickPairs.map(([a,b,t])=>nxbtn(t,"routeTo('"+a+"','"+b+"')",a===atlasFrom&&b===atlasTo)).join('')
 el('scope3').innerHTML=[['all','全部关系'],['direct','仅直接交流与共事'],['papers','署名与作品']].map(([f,t])=>nxbtn(t,"routeMode='"+f+"';routeChange(atlasFrom,atlasTo)",f===routeMode)).join('')
 atlasPaths=publicPaths(A.edges,atlasFrom,atlasTo,routeMode)
 const route=atlasPaths[routeIndex]
 if(!route){
  const msg=atlasFrom===atlasTo?'请选择两个不同的节点':'当前范围没有找到六步以内的路径'
  el('atPlot').innerHTML=`<div class="blank3"><strong>${msg}</strong><p>资料有边界，不能因此断定现实中没有联系。</p><div class="actline">${routeMode==='all'?jump('试试李沐与 Meta',"routeTo('mu','meta')",'inkbtn solid'):jump('展开全部关系','routeTo(atlasFrom,atlasTo)','inkbtn solid')}${nButton(atlasFrom,'看起点资料','inkbtn')}</div></div>`
  el('atOptions').innerHTML=`<p class="nxquiet">只采用已收录的原始资料，不会把共同关键词、相似标题或同一媒体引用当成人物关系。</p>`
  el('atSide').innerHTML=neighborList(atlasFrom);return
 }
 const e=route.edges.map(i=>A.edges[i])
 const canSky=route.nodes.length<=4&&(innerWidth>710||route.nodes.length<=3)
 const sky=canSky&&pathLayout==='network'
 const simple=`<div class="journey3 ${route.nodes.length>4?'long3':''}">${route.nodes.map((n,i)=>{
 const node=people[n]
 return `<div class="stop3"><button aria-label="${esc(node.name)}" onclick="entity('${n}')"><span class="orb3 kind${node.kind}">${glyphs[node.kind]}</span><strong>${esc(node.name)}</strong><small>${node.kind}</small></button>${e[i]?`<button class="leg3 ${i===routeEdge?'selected':''}" onclick="showStep(${i})"><span>${e[i].verb}</span></button>`:''}</div>`}).join('')}</div>`
 el('atPlot').innerHTML=`<div class="plotTop3">${label('EVIDENCE PATH　/　'+e.length+' 步')}${canSky?`<div class="modes3">${nxbtn('关系网络',"neighborhoodMode('network')",sky)}${nxbtn('只看路径',"neighborhoodMode('path')",!sky)}</div>`:'点击节点查看依据'}</div>${sky?showNetwork(route):simple}<div class="plotBottom3">${sky?'实线为选中路径，虚线为相邻关系。点节点查看出处。':'路径可反向查阅，核验资料保留原始方向。'}${jump('导出路径 ↓','pathNote()')}</div>`
 el('atOptions').innerHTML=heading('可走的路径',`<span class="nxquiet">按步数从少到多，最多 6 条</span>`)+atlasPaths.map((p,j)=>`<button aria-pressed="${j===routeIndex}" class="pathRow3" onclick="routeIndex=${j};routeEdge=0;drawPaths()"><span>${code3(j)}</span><span>${esc(p.nodes.map(byId).join('　›　'))}</span><small>${p.edges.length} 步</small></button>`).join('')
 showStep(routeEdge)
}
function showStep(n){
 routeEdge=n;const p=atlasPaths[routeIndex],es=p.edges.map(j=>A.edges[j])
 document.querySelectorAll('.leg3,.verb3').forEach((l,i)=>l.classList.toggle('selected',i===n))
 let limit=p.nodes.includes('summit')?'这两位演讲者出现在同一张大会日程上，分属不同场次。无法由此证明见面、对谈或项目合作。':p.nodes.includes('same')?'两份报告来自同一账号，不能当作两方独立确认，也不能推断两个项目有合作。':p.nodes.includes('robot')?'同一个账号在两个仓库提交过内容。文档贡献不能证明两个项目存在技术依赖。':p.nodes.includes('mu')&&p.nodes.includes('meta')?'这条链能解释李沐的公开作品如何连到 Meta。现有材料没有证明李沐与 Meta 团队直接交流或合作。':es.length>1?'中间节点解释了资料之间的联系，不能把途中任何一段的关系传递给两个端点。':'只保留来源明示的关系，不推断当前任职、背书或商业合作。'
 el('atSide').innerHTML=(p.nodes.includes('same')?`<div class="actline">${cButton(11,'对照两份报告 →','outline')}${jump('运行日志实验','traceLab()','nxblue')}</div><br>`:'')+heading('逐段核实',badge('路径 '+code3(routeIndex),'green'))+es.map((e,j)=>`<article class="proof3 ${j===n?'on':''}"><div class="nxline"><small>${code3(j)}　${esc(e.when||'日期未标')}</small>${badge(e.verb,j===n?'green':'')}</div><h3>${esc(byId(e.a))} · ${esc(byId(e.b))}</h3><p>${esc(e.claim)}</p><div class="nxline">${link(e.url,e.label)}${e.episode&&A.recent.entries.some(t=>t.id===e.episode)?jump('看访谈拆解',"readEpisode('"+e.episode+"')"):e.talk!==null?jump('背景与追问','talkDetail('+e.talk+')'):''}</div></article>`).join('')+`<div class="nxcalc alert"><b>证据到哪里为止</b><p>${limit}</p></div>`+neighborList(p.nodes[Math.min(n+1,p.nodes.length-1)])
}
function neighborList(id){
 return `<div class="nxquiet gap">从 ${esc(byId(id))} 继续看</div><div class="badgebar">${incident(id).map(e=>{const n=reverseEnd(e,id);return jump(byId(n)+' ↗',"routeTo('"+id+"','"+n+"')",'outline')}).join('')}</div>`
}
function entity(id){
 const episodes=A.recent.entries.filter(t=>[...t.hosts,...t.guests].includes(id))
 const v=people[id],c=v.contact,near=W.rows.flatMap((x,i)=>x.nodes.includes(id)?[i]:[]),es=incident(id)
 showDialog(v.name+' · '+v.kind,`<p>${esc(c?.['关注重点']||v.alias)}</p><div class="links row">${c?['YouTube','X','核对来源','X 回复或候选账号线索'].map(t=>c[t]?link(c[t],id==='mu'&&t==='X'?'X 候选账号':t):'').join(''):''}</div>
 <div class="actline gap">${footprintNode(id)}${jump('设为起点',"routeTo('"+id+"',atlasTo)",'nxblue')}${jump('设为终点',"routeTo(atlasFrom,'"+id+"')",'outline')}</div>${episodes.length?`<h3>访谈与专访 · ${episodes.length}</h3>${episodes.map(t=>`<div class="thin">${jump(t.date+'　'+t.q,"readEpisode('"+t.id+"')")}</div>`).join('')}`:''}<h3>公开依据 · ${es.length}</h3>
 ${es.map(e=>`<div class="thin"><div class="nxline">${jump(byId(e.a)+' · '+e.verb+' · '+byId(e.b),"routeTo('"+id+"','"+reverseEnd(e,id)+"')")}${link(e.url,'出处')}</div><span class="nxquiet">${esc(e.claim)}</span></div>`).join('')}
 ${near.length?`<h3 class="gap">收录资料 · ${near.length}</h3><p class="nxquiet">按原文链接、频道和托管仓库关联。社区讨论不代表官方观点。这里先列出 8 条。</p>${near.slice(0,8).map(i=>itemRow(i)).join('')}${jump('在本地搜索更多','nxSearch('+JSON.stringify(v.name)+')')}`:''}`)
}
function pathNote(){
 const p=atlasPaths[routeIndex],out=['# '+p.nodes.map(byId).join(' → '),'','资料快照 '+D.stamp,'']
 for(const i of p.edges){let e=A.edges[i];out.push('## '+byId(e.a)+' · '+e.verb+' · '+byId(e.b),e.when,e.claim,e.url,'')}
 out.push('## 限制与待验证问题',el('atSide').querySelector('.alert p').innerText,'','未核对的中间步骤和反例待补充。')
 nxFile('公开关系路径.md',out.join('\n'),'text/markdown')
}
function edgeCSV(){nxCSV('公开关系与出处',[['主体','关系','对象','原始证据','日期','原文','直接交流或共事'],...A.edges.map(e=>[byId(e.a),e.verb,byId(e.b),e.claim,e.when,e.url,e.direct?'是':'未据此认定'])])}


function readStory(i){
 readingId=i
 if(readingFilter&&!categories[readingFilter][1].includes(i))readingFilter=0
 nxTo(7)
}
function readerPage(){
 const i=readingId,n=chapters[i],c=L.cases[i],s=noteShelf[i]||{}
 const listing=queueStories.filter(j=>!readingFilter||categories[readingFilter][1].includes(j))
 const anchors=[...new Map([...n.refs,...c.links].map(([title,url])=>[url,title]))].map(([u,t])=>[t,u])
 const relatives=W.rows.flatMap((r,j)=>r.chapters.includes(i)?[j]:[])
 const aside=`<div class="nxpanel readingIndex"><div class="nxcell"><div class="nxline hd3"><b>研究目录</b><small>${listing.length} 篇</small></div>
 <div class="nxbtns">${categories.map(([name,ids],k)=>nxbtn(name,'readingFilter='+k+';readStory('+(ids[0]??12)+')',readingFilter===k)).join('')}</div></div>
 <div class="chapterList">${listing.map(j=>`<button aria-pressed="${i===j}" onclick="readStory(${j})"><small>${L.cases[j].theme}${hasText(j)?' · 已记':''}</small><span>${esc(L.cases[j].title)}</span></button>`).join('')}</div></div>`
 let exp=({11:['测日志可辨识性','traceLab()'],0:['运行排序对照','sortLab()'],3:['运行选优模拟','biasLab()'],10:['查看发版回放','nxTo(2)'],12:['试算每次解决的成本','costLab()']})[i]
 const preset=({1:['yann','meta'],3:['kp','dm'],6:['mu','hbench'],7:['mu','meta'],9:['mu','higgs'],10:['meta','qwen'],11:['oai','ant'],8:['meta','cuda']})[i]
 NX.innerHTML=`<div class="reader3">${aside}<div class="nxstack">
 <div class="mSelect3"><select aria-label="切换研究文章" onchange="readingFilter=0;readStory(+this.value)">${queueStories.map(j=>`<option value="${j}" ${i===j?'selected':''}>${esc(L.cases[j].theme+' · '+L.cases[j].title)}</option>`).join('')}</select></div>
 <article class="nxpanel article3">
 <div class="nxline"><div class="badgebar">${badge(c.theme,'green')}<small>研究笔记　·　2026 年 12 月　·　${n.refs.length} 份核心材料</small></div>${jump('导出研究笔记 ↓','exportStudy('+i+')')}</div>
 <h1>${esc(c.title)}</h1><p class="deck3">${esc(n.what)}</p>
 <div class="quick3">${exp?jump(exp[0]+'　→',exp[1],'nxblue'):''}${preset?jump('看相关路径',"routeTo('"+preset[0]+"','"+preset[1]+"')",'outline'):''}${jump('记录我的判断',"el('reflection3').scrollIntoView({block:'center'});el('thought3').focus()",'outline')}${jump('原始专题与状态','dossier('+i+')','outline')}</div>
 <section><h2>01　机制拆解</h2><p>${esc(n.mechanism)}</p></section>
 <section class="quote3"><h2>原始材料给了哪些证据？</h2><p>${esc(n.evidence)}</p><div class="links row">${linkList(n.refs)}</div></section>
 <section><h2>02　还可能有什么解释？</h2><p>${esc(n.counter)}</p></section>
 <section><h2>03　我的解读</h2><p>${esc(n.view)}</p></section>
 <section class="test3"><h2>04　用普通电脑怎么验证</h2><p>${esc(n.pilot)}</p><strong>什么结果会让我改变判断</strong><p>${esc(n.decision)}</p><small>这是实验建议。页面演示和文献结果另行标明。</small></section>
 <section><h2>关联阅读</h2>${n.related.map(z=>`<div class="thin">${cButton(z.id,L.cases[z.id].title+' →')}<p>${esc(z.why)}</p></div>`).join('')}</section>
 <details><summary>原始材料与延伸链接 · ${anchors.length}</summary><div class="links row gap">${linkList(anchors)}</div><p class="nxquiet">正文依据标注的资料整理。其他链接用于交叉核查，日期、模型版本与分母可能不同。</p>${relatives.map(j=>itemRow(j)).join('')}</details>
 <section id="reflection3"><div class="nxline"><h2>我的判断</h2><select id="decide3" aria-label="研究判断" onchange="rememberThought(${i})">${['值得复现','需要补证','暂不继续','已做实验'].map(x=>`<option ${(s.stage||'需要补证')===x?'selected':''}>${x}</option>`).join('')}</select></div><p class="nxquiet">填写笔记或选择非默认判断后自动保存到当前浏览器。</p>
 <textarea id="thought3" aria-label="个人研究笔记" maxlength="6000" placeholder="我目前相信什么？依据在哪？出现什么结果会改变我的判断？" oninput="rememberThought(${i})">${esc(s.body||'')}</textarea>
 <div class="nxline"><small role="status" id="saved3">${s.at?'已保存　'+ndate(s.at,true):'输入后自动保存'}</small>${jump('我的笔记 →','nxTo(9)')}</div></section></article>
 <div class="nxline">${jump('← 上一篇','readStory('+listing[(listing.indexOf(i)+listing.length-1)%listing.length]+')','outline')}${jump('下一篇 →','readStory('+listing[(listing.indexOf(i)+1)%listing.length]+')','nxblue')}</div>
 </div></div>`+nxfoot()
 if(el('thought3')){const row=NX.querySelector('.chapterList [aria-pressed=true]');if(row)row.parentNode.scrollTop=Math.max(0,row.offsetTop-110)}
}
function rememberThought(i){
 const val={body:el('thought3').value,stage:el('decide3').value,at:new Date().toISOString()}
 try{
  let fresh=JSON.parse(localStorage.getItem(memKey)||'{}')
  fresh[i]=val;localStorage.setItem(memKey,JSON.stringify(fresh));noteShelf=fresh
  el('saved3').textContent=hasText(i)?'已保存　'+ndate(val.at,true):'已清空'
  const countBtn=NX.querySelector('.sub3 button:nth-child(2)');if(countBtn)countBtn.textContent='我的笔记 · '+queueStories.filter(hasText).length
 }catch{noteShelf[i]=val;el('saved3').textContent='无法持久保存，请立即导出备份'}
}
function exportStudy(i){
 const c=L.cases[i],n=chapters[i],s=noteShelf[i]||{}
 const parts=['# '+c.title,n.what,...[['机制',n.mechanism],['报告的证据',n.evidence],['另一种解释',n.counter],['编辑解读',n.view],['低算力复现建议',n.pilot],['改变判断的条件',n.decision],['我的判断 · '+(s.stage||'未记录'),s.body||'待记录'],['相关问题',n.related.map(v=>'- '+L.cases[v.id].title+'　'+v.why).join('\n')],['一手材料',n.refs.map(([t,u])=>'- ['+t+']('+u+')').join('\n')]].flatMap(([t,x])=>['## '+t,x]),'资料快照 '+D.stamp+'。报告口径与建议实验分开记录。']
 nxFile('Nexus-'+c.theme+'-'+code3(i)+'.md',parts.join('\n\n'),'text/markdown;charset=utf-8')
}
function notesPage(){
 let ids=queueStories.filter(hasText).sort((a,b)=>String(noteShelf[b].at).localeCompare(noteShelf[a].at))
 NX.innerHTML=nxIntro('我的笔记','笔记存放在当前浏览器，移动网页前请导出。导入只补充空白笔记。',`<div class="actline">${jump('导出 JSON','noteBackup()','nxblue')}${jump('恢复备份',"el('noteInput').click()",'outline')}<input id="noteInput" type="file" hidden accept=".json" onchange="noteRestore(this.files[0])"></div>`)+pane(ids.length?ids.map(i=>`<div class="thin"><div class="badgebar">${badge(noteShelf[i].stage,'green')}<small>${ndate(noteShelf[i].at,true)}</small></div><h3>${esc(L.cases[i].title)}</h3><p style="white-space:pre-wrap">${esc(noteShelf[i].body)}</p><div class="actline">${cButton(i,'继续编辑 →')}${jump('下载 Markdown','exportStudy('+i+')')}</div></div>`).join(''):`<div class="empty">还没有个人笔记。打开一篇拆解，试着写下最可能推翻它的证据。<div>${cButton(12,'开始阅读 →')}</div></div>`)+nxfoot()
}
function noteBackup(){nxFile('Nexus-个人笔记.json',JSON.stringify({schema:'nx3',notes:queueStories.filter(hasText).map(i=>({...noteShelf[i],id:i,title:L.cases[i].title}))},null,2),'application/json')}
async function noteRestore(f){
 if(!f)return
 try{
  if(f.size>2e6)throw Error()
  let r=JSON.parse(await f.text()),out={...noteShelf},count=0
  if(r.schema!=='nx3'||!Array.isArray(r.notes))throw Error()
  for(let s of r.notes){
   if(!s||!queueStories.includes(s.id)||L.cases[s.id].title!==s.title||typeof s.body!=='string'||s.body.length>6000||!['值得复现','需要补证','暂不继续','已做实验'].includes(s.stage)||!Number.isFinite(Date.parse(s.at)))throw Error()
   if(!isWritten(out[s.id])){out[s.id]={body:s.body,stage:s.stage,at:s.at};count++}
  }
  localStorage.setItem(memKey,JSON.stringify(out));noteShelf=out;nxTo(9);showDialog('恢复完成','新增 '+count+' 条，已有记录保留。')
 }catch{showDialog('未能导入','请检查备份格式和浏览器本地存储设置。')}
}
const costInputs=[['每轮模型费',0.1,0.06,0.01],['每通轮数',5,15,1],['转人工比例 %',20,12,1],['每次人工费',5,5,.5],['多一次回拨的比例 %',10,12,1],['最终解决率 %',80,82,1]]
function costLab(){
 showDialog('语音客服 · 单位成本试算',`<p>模型费采用文献中约 0.6 倍与 1.8 倍的相对关系来设例。所有输入均为可改的假设，单位为元。转人工、回拨和解决率未使用实测绝对值。</p>
 <div class="costinputs"><small>业务假设</small><b>原流程</b><b>新流程</b>${costInputs.map(([k,a,b,step],i)=>`<span>${k}</span>${[a,b].map((v,j)=>`<input type="number" step="${step}" min="${i===1?1:0}" max="${k.includes('%')?100:100000}" id="amt${i}x${j}" value="${v}" aria-label="${j?'新':'原'}${k}" oninput="costUpdate()">`).join('')}`).join('')}</div><div id="costout" aria-live="polite"></div>
 <details><summary>假设与公式</summary><p>每通费用 = 每轮模型费 × 轮数 + 转人工比例 × 每次人工费。每件成本 = 每通费用 ×（1 + 回拨比例）。每次解决成本 = 每件成本 ÷ 解决率。</p><p>假设同一件事最多回拨一次，两次费用相同，未含固定成本。解决率按原始事件计。这里用于敏感性分析，不能预测具体公司的利润。</p></details><div class="actline gap">${jump('恢复示例','costLab()','outline')}${cButton(12,'阅读研究依据 →')}</div>`)
 costUpdate()
}
function costUpdate(){
 const e=el('costout'),inp=[0,1].map(j=>costInputs.map((_,i)=>el('amt'+i+'x'+j)))
 if(inp.flat().some(t=>!t.value||t.validity.badInput||t.validity.rangeOverflow||t.validity.rangeUnderflow)){e.innerHTML='<p class="nxcalc alert">请输入有效非负数。轮数至少为 1，比例不超过 100%。</p>';return}
 const [x,y]=inp.map(row=>compareCost(...row.map(t=>t.valueAsNumber)))
 const val=x=>x===null?'无法估算':'¥ '+x.toFixed(2)
 e.innerHTML=`<div class="nxcalc costinputs">${[['整通模型费','model'],['含人工的每通费用','contact'],['每件事的成本','cost'],['每次解决成本','resolved']].map(([n,k])=>`<span>${n}</span><b>${val(x[k])}</b><b>${val(y[k])}</b>`).join('')}</div><p>${!x.resolved||y.resolved==null?'基准费用或解决率为零，无法比较百分比。':'按以上假设，每次解决成本'+(y.resolved===x.resolved?'变化为':y.resolved>x.resolved?'上升':'下降')+Math.abs(100*(y.resolved/x.resolved-1)).toFixed(1)+'%。'}</p>`
}
function labPage(){
 const labs=[['日志可辨识性','只看日志，至少会错几次？','用 30 条合成记录观察哪些结果无法区分。也可以导入脱敏样本，计算正确率上限和条件熵。','traceLab()',11],['评测污染','改变输入隔离方式','运行 720 组排列，交换两个程序的运行顺序，检查错误通过次数。','sortLab()',0],['选优偏差','在随机噪声中挑冠军','调整候选数量，观察初筛误报和独立复测的差距。','biasLab()',3],['单位经济性','每解决一件事花多少钱？','修改每轮费用、转人工率和回拨率，比较两套客服流程。','costLab()',12]]
 NX.innerHTML=nxIntro('动手实验','四个可在浏览器复算的实验。它们检验机制和假设，实际产品效果仍需实测。')+`<div class="nxgrid labs3">${labs.map(([category,t,d,act,i],j)=>pane(`${label('0'+(j+1)+' / '+category)}<h2 class="gap">${t}</h2><p>${d}</p><div class="actline gap">${jump('开始实验 →',act,'nxblue')}${cButton(i,'阅读依据')}</div>`)).join('')}</div><div class="layout3">${pane(heading('从提案到发布',jump('回看时间轴 →','nxTo(2)'))+`<div class="nxmini"><div><b class="nxmetric">${study.summary.atLeast24h} / ${study.summary.n}</b><p>发布前一天已创建</p></div><div><b class="nxmetric">${study.summary.afterMerge24h} / ${study.summary.n}</b><p>发布前一天已合并</p></div></div><p class="nxquiet">仅回放已发布的历史样本，未测量真实预警率。</p>`)}${pane(heading('记录自己的判断')+`<p>当前 ${ghRows.filter(canPredict).length} 个提案可预测。提交后按后续手动更新判分。</p><div class="gap">${jump('进入预测实验 →','nxTo(3)')}</div>`)}</div>`+nxfoot()
}


const cues3={'播客':['单集简介与时间标记用于检索，未自动收听。','打开原始节目核对主持人、嘉宾和完整表述，再纳入交流榜。'],'论文':['论文报告了什么基线和实验规模？摘要不能代替方法、附录和独立复现。','把最接近的两个基线放到同一预算下，先检查测试集与评价口径。'],'视频':['先看频道、上传日期与原始节目。视频说明不能代表完整对话。','找到对应时间戳，再查讲者引用的论文、版本或产品文档。'],'X 线索':['这条标题和日期属于引用文章。账号来自链接路径，尚未直接读取帖子内容。','先打开引用上下文再看原帖，区分回复、转发和原创。'],'议题':['这是一次公开报告。复现条件、版本和作者身份都可能限制其代表性。','检查相同错误是否有来自其他账号的复现，再看关联提案。'],'PR':['维护者可能要求改动或关闭。合并记录和发行版引用需要分别核实。','先读代码差异，再找失败用例和修复前后的对照。'],'发布':['发布日期不等于首次可用时间，预发布版也可能被撤回。','对照发行说明和相关提交，复核默认是否开启。'],'模型':['模型卡和仓库创建日期只说明索引可见。','核对许可、权重下载条件和推理所需内存。'],'数据集':['索引更新时间不说明样本质量。','核对数据来源、许可、时间切分与重复样本。'],'提交':['一次提交未必进入稳定版本。','在发行说明里找对应改动和回滚记录。'],'新仓':['仓库描述由维护方提供，时间取仓库更新时刻。','查看近期维护、使用说明与外部用户报告。']}
function itemDetail(i){
 const x=D.items[i],r=W.rows[i],ex=x.extract
 const cue=cues3[x.kind]||['摘要或标题只能定位原始材料。应先分清团队自述与外部验证。','核对发布时间和具体版本，再查是否有可复查的独立结果。']
 const group=r?.topics?.[0]?.[0],compare=group!=null?W.groups[group]:null
 const neighbors=compare?compare.pool.filter(j=>j!==i&&W.rows[j].org!==r.org&&D.items[j].kind!==x.kind).slice(0,2):[]
 const echoes3=W.echo.filter(e=>e.pool.includes(i))
 return `<div class="nxquiet">${esc(when3(x))}　·　${esc(x.source)}　·　${esc(r.basis||'')}</div>
 ${ex?`<div class="excerpt3">${ex.summary?`<p>${esc(ex.summary)}</p>`:''}${ex.authors.length?`<div class="nxquiet">署名节选 · 最多 12 位<br>${esc(ex.authors.join(' · '))}</div>`:''}<div class="links row">${link(ex.url,ex.via+' · 摘录出处')}${ex.code.map(u=>link(u,'原索引代码链接')).join('')}</div></div>`:''}
 ${footprintLink(i)}${W.overlaps.map((t,k)=>t.a===i||t.b===i?`<p>${jump('与另一篇论文有 '+t.names.length+' 个署名重合 →','overlapDetail('+k+')','outline')}</p>`:'').join('')}
 ${x.repoConflict?'<p class="nxcalc alert">索引列出的代码仓库可能与其他论文重名，已暂缓展示。请通过原论文核实。</p>':''}
 ${r.chapters.map(j=>`<div class="nxcalc success"><b>专题解读</b><p>${esc(chapters[j].what)}</p>${cButton(j,L.cases[j].title+' →')}</div>`).join('')}
 <div class="badgebar">${r.talks.map(j=>jump('相关交流 · '+A.talks[j]['日期'],'talkDetail('+j+')','outline')).join('')}${r.nodes.map(id=>nButton(id,byId(id)+' ↗','outline')).join('')}</div>
 ${r.nodes.length?'<small>按资料链接、频道或仓库关联，社区提交不代表团队观点。</small>':''}
 <div class="nxcalc"><b>阅读提示</b><p>${esc(cue[0])}</p><p>${esc(compare?.question||cue[1])}</p></div>
 ${r.topics.length?`<b>为什么关联</b><div>${r.topics.map(([k,b,v])=>`<div class="nxline">${gButton(k)}<small>${b}命中「${esc(v)}」</small></div>`).join('')}</div>`:''}
 ${neighbors.length?`<p><b>同题异源 · 待对照</b></p>${neighbors.map(j=>`<div>${jump(kind3(D.items[j])+'　'+D.items[j].title,'nxCard('+j+')')}</div>`).join('')}`:''}
 ${echoes3.map(t=>`<p>${jump('同文引用 · '+t.pool.length+' 条　'+citationTitle(t),'showCitations('+W.echo.indexOf(t)+')')}</p>`).join('')}`
}
function readGroup(k){localGroup=k;nxTo(10)}
function groupPage(){
 let groups=W.groups,g=groups[localGroup],b=W.bridges.find(v=>v.topic===localGroup)
 const cross=(v)=>`<div class="nxline">${badge(kind3(D.items[v]),'green')}<small>${esc(W.rows[v].org)}　${agoDate(D.items[v].date)}</small></div><button class="irTitle" onclick="nxCard(${v})">${esc(D.items[v].title)}</button>
 ${D.items[v].extract?.summary?`<p class="brief3">${esc(D.items[v].extract.summary)}</p>`:''}
 <div class="nxquiet">${W.rows[v].topics.filter(t=>t[0]===localGroup).map(([,field,w])=>field+'匹配「'+esc(w)+'」').join('')}</div>${jump('核对材料 →','nxCard('+v+')')}`
 NX.innerHTML=nxIntro('交叉阅读','把近 30 天不同发布组、不同类型的材料放在一起。匹配只提出一个问题，不能证明彼此引用。',jump('如何配对','crossHelp()','outline'))+
 `<div class="nxbtns">${groups.map((t,j)=>nxbtn(t.name+' '+t.pool.length,'readGroup('+j+')',j===localGroup)).join('')}</div>
 <div class="comparison3 nxpanel nxpad gap"><div class="nxline">${label('对照问题　/　'+g.name)}<small>${g.orgs} 个来源组　·　${g.kinds.length} 种类型</small></div><h2>${esc(g.question)}</h2>
 ${b?`<div class="pair3"><div>${cross(b.a)}</div><div>${cross(b.b)}</div></div>`:'<p class="nxquiet">当前材料不足以形成跨来源、跨类型对照。保留原始条目供检查。</p>'}
 <p class="nxquiet">${g.chapters.map(j=>cButton(j,'延伸阅读 · '+L.cases[j].theme+' →')).join('　　 ')}</p></div>
 <div class="layout3"><div>${pane(heading('全部匹配资料',badge(g.pool.length+' 条'))+g.pool.map(i=>itemRow(i,W.rows[i].topics.filter(z=>z[0]===localGroup).map(([,f,v])=>f+'匹配「'+v+'」').join(' '))).join(''))}</div>
 <div class="nxstack">${overlapBlock(6)}${footprintBlock()}${pane(heading('延伸思考 · 编辑判断')+`<p>${esc(chapters[g.chapters[0]]?.view||'选择材料，查阅报告中的假设。')}</p><div class="gap">${g.chapters.map(j=>`<div>${cButton(j)}</div>`).join('')}</div>`)}
 ${pane(heading('X 引用归组')+`<p class="nxquiet">按同一引用文章去重，独立于当前话题。仅显示文章标题和原帖入口，包含历史资料。</p>`+W.echo.map((t,j)=>`<div class="thin">${jump(t.pool.length+' 条　'+citationTitle(t),'showCitations('+j+')')}</div>`).join(''))}</div></div>`+nxfoot()
}
function crossHelp(){showDialog('从同题到可验证的假设',`<p>主题词按中英文标题和指定 GitHub 仓库匹配。先找至少一项标题命中的材料，再找另一种发布组、另一种资料类型的对照。优先保留与精读有原文链接的条目。</p><p>论文索引归为一组，GitHub 按托管仓库归类，签署协议、依赖更新等维护信息在配对时尽量跳过。X 引用不进入主题配对。</p><p>两条材料可能比较不同版本、不同任务或完全不同的模型。先看具体证据能否支持同一个判断，再决定是否值得实测。</p>`)}
function citationTitle(t){
 const article=D.items.find(v=>v.url===t.url)
 const match=t.pool.map(j=>D.items[j]).find(v=>v.ref===t.url)
 return article?.title||match?.title.replace(/^.+? · /,'')||t.url.replace(/^https:\/\//,'')
}
function showCitations(i){
 const r=W.echo[i]
 showDialog('同一篇文章的 X 引用',`<p>${link(r.url,citationTitle(r))}</p><p class="nxquiet">共 ${r.pool.length} 条。这里只核对了引用链接，文章中的多次引用无法替代独立验证。</p>${r.pool.map(j=>`<div class="nxline thin">${link(D.items[j].url,D.items[j].title.split(' · ')[0])}${jump('看记录','nxCard('+j+')')}</div>`).join('')}`)
}
let findScope='全部',findTake=15
const folded=s=>String(s??'').normalize('NFKC').toLowerCase().replace(/[._/‐–—-]/g,' ').replace(/\s+/g,' ').trim()
const searchDocs=[]
function addDoc(k,title,side,action,body,rank=0,addr=''){
 searchDocs.push({k,title,side,action,text:folded([title,side,body].join(' ')),first:folded(title),rank,addr})
}
A.nodes.forEach(v=>addDoc('节点',v.name,v.kind,"entity('"+v.id+"')",v.alias+' '+(v.contact?.['关注重点']||''),4))
chapters.forEach((n,i)=>addDoc('拆解',L.cases[i].title,L.cases[i].theme,'readStory('+i+')',[n.what,n.mechanism,n.view,n.evidence,n.counter,n.pilot,n.decision,L.cases[i].q].join(' '),3))
A.talks.forEach((t,i)=>addDoc('交流',t['问题'],t['日期']+'　'+t['参与者'],'talkDetail('+i+')',[t['主题'],t['内容'],t['延伸方向']].join(' '),2))
D.items.forEach((x,i)=>{
 const r=W.rows[i]
 addDoc(x.kind==='X 线索'?'X 引用':x.kind==='论文'?'论文':x.kind==='视频'?'视频':x.kind==='播客'?'播客':isgh(x)?'GitHub':'其他',x.title,[x.kind,x.source,agoDate(x.date),when3(x)].join(' · '),'nxCard('+i+')',[x.url,x.extra,x.extract?.summary,...(x.extract?.authors||[]),...r.nodes.map(id=>people[id].alias),...r.topics.map(([j])=>W.groups[j].name)].join(' '),x.seen===D.stamp?1:0,x.url)
})
W.overlaps.forEach((t,k)=>addDoc('署名',overlapTitle(t),t.names.length+' 个署名重合','overlapDetail('+k+')',t.names.join(' ')+' '+t.papers.join(' '),1))
footprintData().forEach((t,k)=>addDoc('跨仓','@'+t.name,t.count+' 个仓库 · '+t.rows.length+' 条记录','footprintDetail('+k+')',t.rows.map(r=>r.repo).join(' '),2))
A.recent.entries.forEach(t=>addDoc('访谈',t.q,t.date+' · '+t.show,"readEpisode('"+t.id+"')",[t.topic,t.what,t.ask,t.cue,...t.hosts.concat(t.guests).map(k=>A.recent.names[k])].join(' '),3,t.url))
function nxSearch(value=''){
 findScope='全部';findTake=15
 showDialog('检索研究台',`<input type="text" id="nxfind" value="${esc(value)}" placeholder="试试 李沐、低比特推理、Graphiti 或 #692" aria-label="全文搜索" oninput="findTake=15;nxResults()"><div id="nxresults"></div>`)
 nxResults();el('nxfind').focus()
}
function nxResults(){
 const q=folded(el('nxfind').value.replace(/#(?=\d)/g,'')),parts=q.split(' ').filter(Boolean)
 const hits=searchDocs.filter(t=>parts.every(v=>t.text.includes(v))).map(t=>({...t,score:t.rank+(q&&t.first===q?100:0)+(q&&t.first.includes(q)?20:0)+parts.filter(v=>t.first.includes(v)).length*5})).sort((a,b)=>b.score-a.score)
 const filtered=hits.filter(t=>findScope==='全部'||t.k===findScope)
 el('nxresults').innerHTML=`<div class="nxbtns gap">${['全部','节点','拆解','交流','访谈','署名','跨仓','论文','视频','播客','GitHub','X 引用','其他'].map(k=>nxbtn(k+' '+(k==='全部'?hits.length:hits.filter(t=>t.k===k).length),"findScope='"+k+"';findTake=15;nxResults()",k===findScope)).join('')}</div>
 <div class="nxline"><small>命中 ${filtered.length} 条，含历史和来源别名</small>${jump('跨平台检索 →','nxFindMore()')}</div>${filtered.slice(0,findTake).map(t=>`<div class="thin"><div class="badgebar">${badge(t.k,'green')}<small>${esc(t.side)}</small></div>${jump(t.title,t.action,'irTitle')}${t.addr?link(t.addr,'原文'):''}</div>`).join('')||'<p>本地范围没有匹配。试试更短的词或切换分类。</p>'}${filtered.length>findTake?jump('继续显示','findTake+=20;nxResults()','outline'):''}`
}
function nxFindMore(){external=el('nxfind').value.trim()||'AI research';go(2)}
if(location.hash==='#recent')nxTo(11);else{
nxStart()
}

