const NX=el('nx'),study=L.bench,life=D.life||{},ghRows=life.records||[],tracks=D.themes||[];
let nxPage=0,nxTrack=0,daysBack=7,ghTab='专题';
const ndate=(d,year=false)=>d?new Date(Date.parse(d)+8*3600000).toISOString().slice(year?0:5,16).replace('T',' '):'时间未知'
const agoDate=d=>d.length>10?d.slice(5,16).replace('T',' '):d.slice(5)
const badge=(s,c='')=>`<span class="nxtag ${c}">${esc(s)}</span>`
const jump=(label,action,cls='nxaction')=>`<button class="${cls}" onclick="${esc(action)}">${esc(label)}</button>`
const nxbtn=(name,act,on)=>`<button aria-pressed="${!!on}" onclick="${esc(act)}">${esc(name)}</button>`

const ghState=r=>r?(r.state==='open'?(r.draft?'草稿':r.kind==='议题'?'开放议题':'开放提案'):r.state==='merged'?'已合并':r.state==='closed'?('已关闭'):'未核实'):'未核实'
const stateChip=r=>badge(((!r.fresh||life.warning)&&r.checked?'上次 · ':'')+ghState(r),r.fresh&&!life.warning?(r.state==='merged'?'purple':r.state==='open'?'green':''):'gold')
const shortRepo=r=>r.repo.split('/').at(-1)
const livePR=ghRows.filter(r=>r.kind==='PR'&&r.state==='open'&&r.fresh&&(r.pinned||r.tracked)&&!life.warning)
const nxCaseRec=c=>ghRows.filter(g=>c.links.some(v=>v[1]===g.url))
const nxActions=c=>c.links.map(([k,v])=>link(v,k)).join('')
function nxLibrary(){if(el('pop').open)el('pop').close();document.body.classList.remove('nx-mode');nxTop(4)}
function nxIntro(title,desc,side=''){
 return `<div class="nxline nxintro"><div><h1>${esc(title)}</h1><p>${esc(desc)}</p></div>${side}</div>`
}
document.addEventListener('keydown',e=>{if((e.ctrlKey||e.metaKey)&&e.key.toLowerCase()==='k'){e.preventDefault();if(el('pop').open)el('pop').close();nxSearch()}})
function sourceDetails(x){
 let info=(x.citations||[]).map(c=>`<div class="thin">${link(c.url,c.source)}　${esc(c.date)}<br>${c.ref?link(c.ref,'引用文章'):esc(c.extra||'')}</div>`).join('')
 if(x.before)info+=`<div class="nxcalc">上轮记录 · ${esc(x.before.date)}<br>${esc(x.before.title)}</div>`
 return info
}
function nxCard(i){
 const x=D.items[i];if(!x)return
 const rel=ghRows.find(r=>r.url===x.url)
 showDialog('原始证据',`<div class="badgebar">${badge(x.kind,'blue')}${badge(x.topic)}${rel?stateChip(rel):''}</div><h3>${link(x.url,x.title)}</h3>
 ${itemDetail(i)}<p>${esc(x.note)}</p><p class="nxquiet">${esc(x.source)}　${esc(x.extra||'')}</p><p class="nxquiet">来源日期　${esc(x.date)}<br>首次收录　${ndate(x.first,true)}<br>最近收录　${ndate(x.seen,true)}</p>
 <div class="links row">${x.ref?link(x.ref,'核对引用文章'):''}${x.repo?link(x.repo,'索引仓库 · 待核实'):''}${x.paper?link('https://arxiv.org/abs/'+x.paper,'arXiv'):''}</div>${sourceDetails(x)}
 <div class="actline">${jump(stars[x.url]?'移出收藏':'加入收藏','nxFav('+i+')','nxblue')}${jump('站外检索','nxLook('+i+')','outline')}${rel?jump('核查状态','lifeDetail('+ghRows.indexOf(rel)+')','outline'):''}</div>`)
}
function nxFav(i){const x=D.items[i];if(stars[x.url])delete stars[x.url];else stars[x.url]=x;save('stars',stars);if(nxPage===4){setNav();if(section===5){pool=pool.filter(z=>stars[z.url]);filter()}else stream()}nxCard(i)}
function nxLook(i){el('pop').close();let x=D.items[i];external=x.paper||(isgh(x)?x.url.split('/')[4]:x.title.slice(0,110));go(2)}
function nxText(r){return r.repo+' #'+r.number}
const nxfoot=()=>`<div class="nxline nxfoot"><span>数据快照　${time}（北京时间） · 手动更新　</span>${jump('查看采集状态 →','go(6)')}</div>`
const colors=['#7da6ff','#7aead3','#feb478','#b3a4fc','#ff9daa','#9ad7ff','#ffe394'];
const nat=(r,n)=>r.filter(v=>v.age<n)
function sourceMap(t,n=7){const rows=nat(t.pool,n),m=new Map()
 for(const r of rows){if(!m.has(r.org))m.set(r.org,[]);m.get(r.org).push(r)}
 return [...m].sort((a,b)=>b[1].length-a[1].length||a[0].localeCompare(b[0]))
}
function graph(id,t,homeMode=false){
 const div=el(id);if(!div)return;if(!t){div.innerHTML='<p style="color:#fff;padding:40px">近 7 天暂无匹配，请检查来源并查看历史资料。</p>';return}
 const n=homeMode?7:daysBack,orgs=sourceMap(t,n),k=homeMode?6:8;
 if(!orgs.length){div.innerHTML='<p style="color:#fff;padding:40px">此时间范围没有匹配记录，请扩大到 30 天。</p>';return}
 const top=orgs.slice(0,k),total=nat(t.pool,n).length,cx=50,cy=48
 let paths='',btns=''
 const points=homeMode?[[20,27],[47,15],[79,22],[81,62],[54,78],[18,65]]:[[19,23],[49,12],[79,23],[83,49],[79,73],[47,83],[19,73],[16,48]]
 const node=(x,y,name,size,col,click,center=false)=>`<button class="pt ${center?'hub':''}" aria-label="${esc(name)}" style="left:${x}%;top:${y}%;--sz:${size}px;--glow:${col}" onclick="${esc(click)}"><span class="orb">${center?total:''}</span><span class="cap">${esc(name)}</span></button>`
 const ti=tracks.indexOf(t)
 const compact=div.clientWidth<450
 for(let j=0;j<top.length;j++){
  let [label,entries]=top[j],p=points[Math.floor(j*points.length/top.length)]
  const [x,y]=p,col=colors[j%colors.length],r=entries.length
  const angle=Math.atan2((y-cy),(x-cx)),arc=(j%2?1:-1)*4
  paths+=`<path d="M50 48 Q${(x+50)/2+arc} ${(y+48)/2-arc} ${x} ${y}" stroke="${col}" opacity=".7" fill="none" stroke-width="${Math.min(2.4,.9+r/8)}" vector-effect="non-scaling-stroke"/>`
  for(let w=0;w<Math.min(10,r);w++){
   const a=angle+((w%5)-2)*.43,rad=5+(w%2)*1.3+Math.floor(w/5)*3.6;
   const dx=x+rad*Math.cos(a),dy=y+rad*Math.sin(a)
   paths+=`<path d="M${x} ${y}L${dx} ${dy}" stroke="${col}" opacity=".48" vector-effect="non-scaling-stroke"/><circle cx="${dx}" cy="${dy}" r=".44" fill="${col}" opacity=".85"/>`
  }
  if(label==='algorithmicsuperintelligence'&&entries.every(z=>D.items[z.i].url.includes('/openevolve/')))label='OpenEvolve';const width=compact?10:16
  btns+=node(x,y,(label.length>width?label.slice(0,width-1)+'…':label)+' · '+r,Math.min(21,10+Math.sqrt(r)*3),col,homeMode?'openMap('+ti+','+j+')':'selectOrg('+j+')')
 }
 div.innerHTML=`<svg viewBox="0 0 100 100" preserveAspectRatio="none" aria-hidden="true"><g fill="none" stroke="#5581b9" opacity=".35" stroke-dasharray="2 4"><ellipse cx="50" cy="48" rx="21" ry="24" vector-effect="non-scaling-stroke"/><ellipse cx="50" cy="48" rx="39" ry="42" vector-effect="non-scaling-stroke"/></g>${paths}</svg>${btns}${node(cx,cy,t.name,46,'#90ffe2',homeMode?'openMap('+ti+',-1)':'selectOrg(-1)',true)}<span class="netname nxmono">${n}D　/　${orgs.length} 组来源</span><span class="netfoot">${orgs.length>k?'显示前 '+k+' 组 · ':''}点选来源查看证据</span>`
}
let orgIndex=-1
function openMap(i,j=-1){nxTrack=i;orgIndex=j;daysBack=7;nxTo(1)}
function selectOrg(j){orgIndex=j;mapList();if(innerWidth<916)el('mapRecords').scrollIntoView({block:'start'})}
function mapView(){
 NX.innerHTML=nxIntro('证据地图','根据标题和来源归类。连线仅表示同题，不表示合作、引用或结论得到证实。',jump('查看人物与对话 →','go(4)','outline'))+
 `<div class="nxbtns">${tracks.map((r,i)=>nxbtn(r.name+' '+nat(r.pool,daysBack).length,'nxTrack='+i+';orgIndex=-1;nxTo(1)',nxTrack===i)).join('')}</div><div class="nxsplit mapgrid">
 <div class="nxstack"><div class="nxpanel"><div class="nxline nxcell"><h2>${tracks[nxTrack]?.label||'暂无主题'}</h2><div class="nxbtns">${[3,7,30].map(v=>nxbtn(v+' 天','daysBack='+v+';orgIndex=-1;nxTo(1)',daysBack===v)).join('')}</div></div>
 <div class="netcanvas" id="bigNet" style="background-color:#10203f"></div>
 <div class="nxpad"><div class="badgebar" id="orgs"></div><p class="nxnote">按组织或平台合并同题记录，论文索引合为一组。中心数字为匹配记录数，外围小点每组最多显示 10 条。X 只作间接线索，不计入此图。包含保留的历史记录。</p></div></div>
 <div class="nxpanel nxpad"><div class="nxline nxhead"><h2>哪些来源在重复引用？</h2>${jump('查看 X 引用','go(0,6)')}</div>${refBlock()}</div></div><div class="nxpanel" id="mapRecords"></div></div>`+nxfoot()
 graph('bigNet',tracks[nxTrack]);mapList()
}
function refBlock(){
 const xs=current.filter(x=>x.kind==='X 线索'&&x.ref),refs=[...new Set(xs.map(x=>x.ref))]
 return `<p class="nxquiet">本轮 ${xs.length} 条 X 线索来自 ${refs.length} 篇主要引用文章。文章引用多个账号，不代表有多家媒体独立证实。</p>`+refs.slice(0,4).map((url,i)=>`<div class="thin"><div class="nxquiet">${xs.filter(v=>v.ref===url).length} 条原帖入口</div>${link(url,xs.find(v=>v.ref===url).title.split(' · ').slice(1).join(' · ')||'引用文章')}</div>`).join('')
}
function mapList(){
 const t=tracks[nxTrack];if(!t){el('mapRecords').innerHTML='<p class="empty">暂无匹配记录。</p>';return}
 let orgs=sourceMap(t,daysBack);let arr=orgs[orgIndex]?.[1]||nat(t.pool,daysBack)
 el('orgs').innerHTML=nxbtn('全部','selectOrg(-1)',orgIndex===-1)+orgs.map(([s,r],i)=>nxbtn(s+' '+r.length,'selectOrg('+i+')',i===orgIndex)).join('')
 el('mapRecords').innerHTML=`<div class="nxcell"><div class="nxline"><h2>${esc(orgs[orgIndex]?.[0]||'证据清单')}</h2>${badge(arr.length+' 条','blue')}</div><p class="nxquiet">${t.ask}</p></div><div class="nxlist">${arr.map(z=>{let x=D.items[z.i];return `<div class="thin"><div class="badgebar">${badge(x.kind)}<span class="nxquiet">${agoDate(x.date)} · ${esc(z.org)}</span></div><p>${link(x.url,x.title)}</p><div class="nxline"><span class="nxquiet">${x.title.toLowerCase().includes(z.word.toLowerCase())?'标题':'来源'}匹配「${esc(z.word)}」</span>${jump('查证','nxCard('+z.i+')')}</div></div>`}).join('')||'<p class="empty">此范围暂无记录。</p>'}</div>`
}
function dossier(i){
 const c=L.cases[i],related=nxCaseRec(c)
 showDialog('专题证据 · '+c.theme,`<div class="actline gap">${jump('阅读拆解与反例 →','readStory('+i+')','nxblue')}</div><h3>${esc(c.title)}</h3><p class="nxquiet">2026.${c.date} 选编，以下为当时记录。最新核验状态见下方。</p><p>${esc(c.fact)}</p><div class="links row">${nxActions(c)}</div>
 <div class="nxcalc"><b>低算力验证</b><p>${esc(c.idea)}</p>${!i?jump('运行对照实验 →','sortLab()','nxblue'):i===3?jump('运行选优实验 →','biasLab()','nxblue'):''}</div>${related.length?'<b>GitHub 核验记录</b>':''}
 ${related.map(r=>ghLine(r)).join('')}`)
}
function ghLine(r){
 let i=ghRows.indexOf(r),dt=Date.parse(r.first)-Date.parse(r.created)
 return `<article class="nxitem"><div><div class="badgebar">${stateChip(r)}<span class="at">${esc(shortRepo(r))} #${r.number} ${esc(r.change||'')}</span></div><h3>${link(r.url,r.title||r.url)}</h3><p>${r.checked?'核验 '+ndate(r.checked):'暂未核实'}${dt>=0?'　创建 '+dur(dt/36e5)+' 后首次核验':''}</p></div><div class="nxstack smallgap">${jump('详情','lifeDetail('+i+')','outline')}${canPredict(r)?jump('预测','predict('+i+')','nxblue'):''}</div></article>`
}
function lifeDetail(i){
 const r=ghRows[i],known={mentions:'页面提及',linked:'关联提案',merge_commit:'合并提交',release_note:'发布说明引用'}
 const dates=[['创建','created'],['首次核验','first'],['最近核验','checked'],['关闭','closed'],['合并','merged'],['所引版本发布','released']]
 const states={open:'开放',closed:'关闭',merged:'合并'}
 const diff=(from,to)=>dur((Date.parse(to)-Date.parse(from))/36e5)
 showDialog('GitHub 核验详情',`<div class="badgebar">${stateChip(r)} ${link(r.url,nxText(r))}</div><h3>${esc(r.title)}</h3>
 <p class="nxquiet">${esc(r.author?'@'+r.author:'作者未知')} · 北京时间</p>
 ${r.fresh&&!life.warning?'':`<div class="nxcalc alert">${esc(life.warning||r.error||'本轮未核验。仅展示上次成功记录。')}</div>`}
 <div class="nxcalc">${dates.filter(d=>r[d[1]]).map(([s,k])=>`<div class="nxline"><span>${s}</span><b class="nxmono">${ndate(r[k],true)}:${r[k].slice(17,19)}</b></div>`).join('')}</div>
 ${r.merged?`<p>创建后 ${diff(r.created,r.merged)} 合并。${r.released?'合并至本次引用发布相隔 '+diff(r.merged,r.released)+'。':''}</p>`:''}
 ${r.relations.length?'<h3>关联记录</h3>':''}
 ${r.relations.map(z=>{let index=ghRows.findIndex(v=>v.url===z.url);return `<div class="thin"><div class="nxline"><span>${esc(known[z.type]||'关联')}</span>${index>=0?jump(ghState(ghRows[index])+' · 展开','lifeDetail('+index+')'):''}</div>${link(z.url,z.url.slice(19))}</div>`}).join('')}
 <p class="nxquiet">链接仅表示页面中存在关联或提及。核验记录只覆盖实际手动更新的时点，无法还原两次更新之间的全部变化。</p>
 ${r.history.length?`<div class="nxmeta">状态变化　${r.history.map(x=>ndate(x.at)+' '+(states[x.state]||'未知')).join(' → ')}</div>`:''}
 <div class="actline">${canPredict(r)?jump('给出合并概率','predict('+i+')','nxblue'):''}${jump('全部跟踪记录','nxTo(3)','outline')}</div>`)
}
function nxFile(name,body,mime){
 const a=document.createElement('a');a.download=name;a.href=URL.createObjectURL(new Blob([body],{type:mime}));a.click();setTimeout(()=>URL.revokeObjectURL(a.href),3000)
}
function nxCSV(name,rows){
 nxFile(name+'.csv','\ufeff'+rows.map(row=>row.map(s=>'"'+String(s??'').replace(/^[\s]*[=+@\-\t\r]/,"'$&").replaceAll('"','""')+'"').join(',')).join('\r\n'),'text/csv;charset=utf-8')
}
let trials=[]
function sortLab(k=0){
 trials=[]
 for(let j=0;j<4;j++){
  const scores=Array.from(perms([1,2,3,4,5,6]),a=>pairTest(a,j<2,j%2===0))
  trials.push({mode:j<2?'共享输入':'独立副本',order:j%2===0?'A → B':'B → A',scores,n:scores.reduce((v,r)=>v+r[3],0)})
 }
 showDialog('评测污染 · 运行结果',`<div class="badgebar">${badge('本机 JS · 2,880 次对照','blue')}${badge('无需模型或 GPU')}</div><h3>什么都没做的程序 B，能答对几次？</h3><p>程序 A 会原地排序，B 原样返回。枚举 1 到 6 的全部排列，每次用原始输入的排序结果判分。点选四格可查看同一条样本。</p><div id="trials"></div>
 <div class="actline">${jump('重新运行','sortLab()','nxblue')}${jump('导出 2,880 条 CSV','labExport()','outline')}${jump('查看原始讨论','dossier(0)')}</div>
 <p class="nxquiet">实验只复现可变输入被复用的机制。没有运行 OpenEvolve 仓库，也无法据此判定提案已修复全部问题。</p>`);trialView(k)
}
function trialView(k){
 const t=trials[k],example=t.scores.find(r=>r[0]==='3 1 6 2 5 4')
 el('trials').innerHTML=`<div class="nxprobe">${trials.map((s,j)=>`<button aria-pressed="${j===k}" onclick="trialView(${j})" class="${j===k?'nxactive':''}"><b>${s.n} / ${s.scores.length}</b>${s.mode}　${s.order}</button>`).join('')}</div><div class="nxcalc ${example[3]?'alert':'success'}"><div class="nxline"><b>${example[3]?'错误通过':'正确拒绝'}</b>${t.mode}　${t.order}</div>${['原始输入','B 收到','B 返回','正确结果'].map((v,j)=>`<div class="nxline"><span>${v}</span><b class="nxmono">${j<3?example[j]:'1 2 3 4 5 6'}</b></div>`).join('')}<p>${example[3]?'B 直接拿到了 A 排好的结果。720 次通过里有 719 次由共享输入造成。':'B 收到了原始输入。只有本来就有序的那一组能通过。'}</p></div>`
}
function labExport(){
 nxCSV('输入污染对照',[['输入方式','次序','原始排列','B 收到','B 返回','B 判定通过'],...trials.flatMap(t=>t.scores.map(row=>[t.mode,t.order,...row]))])
}
const dur=h=>h>=48?(h/24).toFixed(1)+' 天':h<1?Math.round(h*60)+' 分钟':h.toFixed(1)+' 小时'


let benchRepo=-1,lead=24,pace=24,band=-1
const phases=['尚未创建','已创建，未合并','已经合并']
const benchRows=()=>study.rows.filter(r=>benchRepo<0||r.repo===study.groups[benchRepo].repo)
function showRepo(i){benchRepo=i;band=-1;nxTo(2)}
function replay(){
 NX.innerHTML=nxIntro('发版回放','以各版本发布时刻为零点，向前回看同样的时长。所选项目与时间轴会联动。',jump('样本与方法','reviewSource()','outline'))+`
 <div class="nxbtns">${['全部项目',...study.groups.map(shortRepo)].map((v,j)=>nxbtn(v,'showRepo('+(j-1)+')',benchRepo===j-1)).join('')}</div>
 <div class="nxsplit"><div class="nxpanel nxpad"><div class="nxline"><div><div class="nxquiet">距离发版还有</div><div class="nxnum"><b class="nxmetric" id="bHours"></b></div></div><div class="nxbtns" id="bShort"></div></div>
 <input id="rewind" class="nxslider" type="range" min="0" max="720" step="1" value="${lead}" aria-label="发版前小时" oninput="setLead(+this.value)"><div class="nxline nxquiet"><span>发布时</span><span>提前 30 天</span></div><div id="benchOut"></div></div>
 <div class="nxpanel nxpad"><div class="nxline nxhead"><h2>多久看一次才来得及？</h2>${badge('理论模拟','gold')}</div><p class="minor">目标固定为至少提前 24 小时。选择假设的复查间隔，看两种策略的期望覆盖率。</p><div id="paceOut"></div></div></div>
 <div class="nxpanel gap"><div class="nxline nxcell"><h2>逐条核对</h2><div class="nxbtns" id="bOptions"></div>${jump('导出全样本 ↓','bExport()')}</div><div id="bRows"></div><div class="nxcell nxquiet">详情时间均为 UTC。点击提案与版本可回到 GitHub 逐项复核。${jump('查看剔除的 '+study.excluded.length+' 条','reviewSource(true)')}</div></div>`+nxfoot()
 setLead(lead);paceView(pace)
}
function setLead(h){
 lead=h;el('rewind').value=h
 const rows=benchRows(),N=rows.length,opened=rows.filter(r=>bState(r,h)>0).length,merged=rows.filter(r=>bState(r,h)===2).length
 el('bHours').textContent=h+' 小时'+(h>=24?' · '+(h/24).toFixed(h%24?1:0)+' 天':'')
 el('bShort').innerHTML=[0,24,72,168,720].map(x=>nxbtn(x?x/24+' 天':'发版','setLead('+x+')',x===h)).join('')
 el('benchOut').innerHTML=`<div class="nxmini"><div><b class="nxmetric" id="wasOpen">${opened} / ${N}</b><p class="nxquiet">已创建，含已合并</p></div><div><b class="nxmetric" id="wasMerged">${merged} / ${N}</b><p class="nxquiet">已经合并</p></div></div>
 <div class="badgebar">${badge('已合并','blue')}${badge('已创建，未合并','green')}${badge('尚未创建')}</div>
 ${study.groups.filter(g=>rows.some(r=>g.repo===r.repo)).map(g=>{
 let a=rows.filter(r=>r.repo===g.repo),m=a.filter(r=>bState(r,h)===2).length,o=a.filter(r=>bState(r,h)===1).length
 return `<div class="thin"><div class="nxline"><span>${link(g.release,shortRepo(g)+' '+g.version)}</span><span class="nxmono">${m} / ${o} / ${a.length-o-m}</span></div><span class="nxtube gap" style="height:11px;margin:8px 0"><b style="width:${m*100/a.length}%"></b><b style="width:${o*100/a.length}%"></b></span></div>`}).join('')}
 <p class="nxnote">仅用时间戳重建状态。样本来自已知发行版，遗漏了未被引用和未合并的提案。不能据此估计真实预警的准确率。</p>`
 displayBench()
}
function paceView(h){
 pace=h
 const v=L.window.groups.find(t=>t.repo===(study.groups[benchRepo]?.repo||'all')),idx=L.window.periods.indexOf(h)
 el('paceOut').innerHTML=`<div class="nxbtns gap">${L.window.periods.map(v=>nxbtn(v<24?v+' 小时':v/24+' 天','paceView('+v+')',v===h)).join('')}</div>${['opened','merged'].map((k,j)=>{
 let u=v[k][idx];return `<div class="gap"><div class="nxline"><span>${j?'等到合并':'创建就看'}</span><strong>${(u.rate*100).toFixed(1)}%</strong></div><span class="nxtube" style="height:13px;margin:9px 0"><b style="width:${100*u.rate}%;background:${j?'#4667d9':'#159884'}"></b></span><div class="nxquiet">期望发现 ${u.expected.toFixed(2)} / ${u.n} 条</div></div>`}).join('')}
 <div class="nxcalc">假设提案持续可查、复查起点均匀随机、每次完整获取。现实中列表会截断，索引也会延迟。</div>${jump('公式与抽样边界 →','reviewSource()')}<p class="nxnote">这里只做模拟，未设置任何定时任务。</p>`
}
function displayBench(){
 const rows=benchRows().filter(r=>band===-1||bState(r,lead)===band).sort((a,b)=>a.leadHours-b.leadHours)
 el('bOptions').innerHTML=['全部',...phases].map((name,i)=>nxbtn(name,'band='+(i-1)+';displayBench()',band===i-1)).join('')
 
 el('bRows').innerHTML=`<table class="nxtable"><thead><tr><th style="width:43%">提案 · ${rows.length} 条</th><th>当时状态</th><th>创建至发版</th><th>合并至发版</th><th>核对</th></tr></thead><tbody>${rows.map(r=>{
 const s=bState(r,lead)
 return `<tr><td>${link(r.pr,shortRepo(r)+' #'+r.number)}<p>${esc(r.title)}</p></td><td>${badge(phases[s],['','green','blue'][s])}</td><td>${dur(r.leadHours)}</td><td>${dur(r.afterMergeHours)}</td><td>${jump('时间','prTimes('+study.rows.indexOf(r)+')')}</td></tr>`}).join('')}</tbody></table>${rows.length?'':'<p class="empty">此条件下没有样本。请切换状态或时间。</p>'}`
}
function prTimes(i){
 const r=study.rows[i]
 showDialog(nxText(r),`<h3>${link(r.pr,r.title)}</h3><p>${link(r.release,r.version)}　${badge('发布说明内第 '+r.rank+' 个去重引用')}</p><div class="nxcalc">${[['提案创建',r.opened],['合并',r.merged],['发布',r.released]].map(([k,v])=>`<div class="nxline"><b>${k}</b><span class="nxmono">${v}</span></div>`).join('')}</div><p>发版前 ${lead} 小时时，此条为「${phases[bState(r,lead)]}」。创建至发版相隔 ${r.leadHours.toFixed(2)} 小时，合并至发版相隔 ${r.afterMergeHours.toFixed(2)} 小时。</p><p class="nxquiet">UTC 时间。发布说明引用无法证明首次上线时间。</p>`)
}
function reviewSource(ex=false){
 const p=study.summary,w=L.window
 showDialog(ex?'未纳入统计的样本':'时间窗口 · 抽样与公式',`<p>抽取四个固定版本发布说明中的 ${p.refs} 个本仓去重 PR 引用，按出现顺序等距选取每版 16 条，共 ${p.sampled} 条。第 i 个位置为 floor(i × (N − 1) / 15)，i 从 0 到 15。</p><p>保留状态为 MERGED 且创建、合并、发版三个时间不倒序的 ${p.n} 条。日期均以 GitHub 记录为准。发布说明可能事后变动，不能确认当时是否已公开。</p>
 ${ex?'':`<div class="nxcalc"><b>固定周期复查模型</b><p>${esc(w.formula)}</p><p>${esc(w.assumptions)}</p></div><p class="nxquiet">${esc(w.limits)}</p>`}
 <h3>${link(study.excluded[0].release,'PyTorch '+study.excluded[0].version)}</h3><p>下列记录状态为 CLOSED，缺少明确合并时刻。关闭时间不能代替合并时间，相关代码是否采用也无法据此推断。</p>${study.excluded.map(r=>`<div class="thin">${link(r.pr,'#'+r.number+' '+r.title)}</div>`).join('')}`)
}
function bExport(){let cols=['repo','version','rank','number','title','state','opened','merged','released','leadHours','afterMergeHours','reviewHours','pr','release','reason'];nxCSV('发版回放-含剔除记录',[cols,...study.rows.concat(study.excluded).map(r=>cols.map(k=>r[k]))])}


const DAY_MS=86400000,nxKey='forecast.v2',nxNow=()=>Date.now()
function validCall(z){
 return z&&typeof z.url==='string'&&/^https:\/\/github\.com\/[\w.\-]+\/[\w.\-]+\/pull\/\d+$/.test(z.url)&&Number.isSafeInteger(z.at)&&z.at>0&&z.at<=nxNow()+60000&&[7,14,30].includes(z.days)&&z.end===z.at+z.days*DAY_MS&&Number.isInteger(z.pc)&&z.pc>=5&&z.pc<=95&&typeof z.why==='string'&&z.why.trim().length>=3&&z.why.length<=600&&typeof z.checked==='string'&&Number.isFinite(Date.parse(z.checked))&&z.at>=Date.parse(z.checked)&&z.at-Date.parse(z.checked)<DAY_MS
}
function safeCalls(list){
 let used=new Set();return Array.isArray(list)?list.filter(z=>{if(!validCall(z)||used.has(z.url))return false;used.add(z.url);return true}).map(({url,checked,at,pc,days,end,why})=>({url,checked,at,pc,days,end,why})):[]
}
let forecasts=safeCalls(read(nxKey,[]))
function choices(r,now=nxNow()){
 if(!livePR.includes(r)||forecasts.some(v=>v.url===r.url))return []
 const age=now-Date.parse(r.checked)
 if(!Number.isFinite(age)||age<0||age>=DAY_MS)return []
 return [7,14,30].filter(d=>r.pinned||now+d*DAY_MS<=Date.parse(r.trackUntil))
}
const canPredict=r=>choices(r).length>0
function forecastResult(z){
 const r=ghRows.find(r=>r.url===z.url),stored=(D.outcomes||[]).find(t=>t.url===z.url)
 const evidence=stored&&(!r||stored.checked>r.checked)?stored:r
 return {r,z,evidence,...verdict(z,evidence)}
}
function journal(){
 forecasts=safeCalls(read(nxKey,forecasts));let data=forecasts.map(forecastResult),done=data.filter(v=>Number.isFinite(v.score))
 const fit=done.length?(done.reduce((a,b)=>a+b.score,0)/done.length).toFixed(3):'—'
 const eligible=ghRows.filter(canPredict)
 NX.innerHTML=nxIntro('预测实验','给出你的概率判断，这个 PR 会在截止时刻前合并吗？',jump('判分规则','scoreHelp()','outline'))+
 `<div class="nxgrid">
 <div class="nxpanel nxpad"><div class="nxquiet">当前可预测的开放提案</div><div class="nxnum gap"><b class="nxmetric">${eligible.length}</b> 条</div><p class="nxquiet">核验未满 24 小时且跟踪期足够</p></div>
 <div class="nxpanel nxpad"><div class="nxquiet">已判分 / 已记录</div><div class="nxnum gap"><b class="nxmetric">${done.length} / ${data.length}</b></div><p class="nxquiet">到期后手动更新，等待证据齐全</p></div>
 <div class="nxpanel nxpad"><div class="nxquiet">Brier 分数，越低越好</div><div class="nxnum gap"><b class="nxmetric">${fit}</b>${done.length?' / 基准 0.250':''}</div><p class="nxquiet">${done.length?'对照为每次都预测 50%，小样本仅供复盘。':'目前没有判分结果。'}</p></div></div>
 <div class="nxsplit"><div class="nxpanel"><div class="nxcell"><div class="nxline"><h2>仓库核验</h2>${jump('实际发现时间 →','auditLag()')}</div><p class="nxquiet gap">本轮核实 ${life.warning?0:life.verified||0} 条提案或议题，检查 ${life.warning?0:life.releases?.length||0} 个版本页。${life.errors||0} 项异常。</p>
 ${life.warning?`<p class="nxcalc alert">${esc(life.warning)}</p>`:''}
 <div class="nxbtns" id="ghOpt"></div></div><div class="nxlist" id="ghList"></div></div>
 <div class="nxstack"><div class="nxpanel nxpad"><div class="nxline"><h2>我的判断</h2>${jump('导出 JSON','backupCalls()')}</div>
 ${data.length?data.map(({z,r,evidence,score,message})=>`<div class="thin"><div class="nxline">${badge(message,score!=null?'green':'gold')}<b>${z.pc}%</b></div>
 <p>${link(z.url,z.url.slice(19))}</p><p>${esc(z.why)}</p><p class="nxquiet">记录于 ${ndate(new Date(z.at).toISOString(),true)}<br>截止于 ${ndate(new Date(z.end).toISOString(),true)} · ${z.days} 天${score!=null&&evidence?.checked?'<br>用于判分的核验时间 '+ndate(evidence.checked,true):''}</p>
 <div class="nxline"><b>${score==null?'':('Brier　'+score.toFixed(4))}</b>${r?jump('核对结果','lifeDetail('+ghRows.indexOf(r)+')'):''}</div></div>`).join(''):
 '<div class="nxcalc">从列表选择一条提案，写下判断理由和概率。后续更新会用 GitHub 时间戳检查结果。</div>'}
 <p class="nxnote">记录只存于此浏览器与文件路径，建议及时备份。没有远程存证。导入只追加，不覆盖同一提案的已有记录。</p>
 <div class="actline"><button onclick="el('restoreCalls').click()">导入备份</button><input type="file" hidden id="restoreCalls" accept=".json" onchange="importCalls(this.files[0])"></div></div>
 <div class="nxpanel nxpad"><h2>跟踪范围</h2><p class="nxquiet gap">每次更新最多核验 24 个 GitHub 页面。固定专题优先，另留 8 个提案名额，跟踪 31 天或至合并。暂时关闭也可能重开。</p>${jump('查看手动更新步骤','help()')}<div class="nxmeta">${(life.releases||[]).map(z=>`<div>${link(z.url,z.url.split('/').slice(-1)[0])} · ${esc(z.error||('本轮匹配 '+z.matches+' 个提案'))}</div>`).join('')}</div></div></div></div>`+nxfoot()
 const cats=['可预测','专题','全部','状态变化']
 if(ghTab==='专题'&&eligible.length)ghTab=cats[0]
 ghFilter(ghTab)
}
function ghFilter(name){
 ghTab=name
 el('ghOpt').innerHTML=['可预测','专题','全部','状态变化'].map(v=>nxbtn(v,"ghFilter('"+v+"')",name===v)).join('')
 const rs=ghRows.filter(r=>name==='可预测'?canPredict(r):name==='专题'?r.pinned:name==='状态变化'?r.change:true)
 el('ghList').innerHTML=rs.map(ghLine).join('')||'<p class="empty">'+(name==='可预测'?'暂无可预测的记录。请先手动更新，或查看全部核验。':'当前没有符合条件的记录。')+'</p>'
}
function scoreHelp(){
 showDialog('如何判分',`<h3>提交后 7、14 或 30 天内是否合并</h3><p>每个 PR 只能录入一次。候选须在过去 24 小时内核验为开放，跟踪计划覆盖截止时间。设备时间和本地备份可以被修改，只适合个人实验。</p><div class="nxcalc"><b>Brier = 平均值 (p − y)²</b><p>p 为预测概率，如期合并取 y = 1，否则取 0。例如 80% 的判断，若按期合并得 0.04 分，若没有则得 0.64 分。恒报 50% 得 0.25 分。</p></div><p>以合并时刻为准，提交之后且不晚于截止时刻算命中。后来才合并，或截止后成功核验仍未合并，记为未按期合并。若提交时实际已合并则剔除。</p><p>超时、缺记录、到期却未更新都不会直接算失败。旧的成功核验只有在时间已足以判定结果时才使用。详情轮换后最多保留 2,048 条提案核验摘要，请及时导出备份和结果。判分只评估所选提案，不能代表整个领域。</p>`)
}
function predict(i){
 const r=ghRows[i],ds=choices(r)
 if(!ds.length){showDialog('请先更新','当前提案超出可预测时限、已记录或缺少跟踪名额。');return}
 showDialog('记录合并预测',`<h3>${link(r.url,nxText(r))}</h3><p>${esc(r.title)}</p><p class="nxquiet">${ndate(r.checked,true)} 核验。提交前请打开原文确认仍未合并。</p>
 <div class="nxline gap"><label for="pDays">从现在起</label><select id="pDays">${ds.map(d=>`<option value="${d}">${d} 天内合并</option>`).join('')}</select></div>
 <label for="pProb" class="nxline">合并概率 <b class="nxmetric" id="pRead">50%</b></label><input class="nxslider" id="pProb" type="range" min="5" max="95" step="5" value="50" oninput="el('pRead').textContent=this.value+'%'">
 <label for="pWhy">判断依据与可能推翻它的证据</label><textarea id="pWhy" maxlength="600" rows="4" placeholder="例如，维护者已确认问题，但跨平台测试仍未通过。"></textarea>
 <p>同一提案只记录一次，保存后页面不提供修改。未来需要手动更新结果。</p><p class="nxquiet" role="status" id="pErr"></p>${jump('保存本次判断','submitProb('+i+')','nxblue')}`)
}
function storeCalls(a){try{localStorage.setItem('aid2.'+nxKey,JSON.stringify(a));forecasts=a;return true}catch{return false}}
function submitProb(i){
 const r=ghRows[i],at=nxNow(),days=+el('pDays').value,z={url:r.url,at,days,end:at+days*DAY_MS,checked:r.checked,pc:+el('pProb').value,why:el('pWhy').value.trim()}
 if(!validCall(z)||!choices(r,at).includes(days)){el('pErr').textContent='请填写至少 3 个字，并确认核验仍在有效期。';return}
 let previous=safeCalls(read(nxKey,forecasts))
 if(previous.some(v=>v.url===z.url)){el('pErr').textContent='已在另一个窗口记录。请刷新。';return}
 if(!storeCalls([z,...previous])){el('pErr').textContent='写入失败，请允许本地存储后重试。';return}
 nxTo(3)
}
function backupCalls(){
 const audit=forecasts.map(forecastResult).map(({evidence:r,z,message,score})=>({url:z.url,message,score,checked:r?.checked,merged:r?.merged,state:r?.state}))
 nxFile('Nexus-预测记录.json',JSON.stringify({schema:2,predictions:forecasts,audit},null,2),'application/json;charset=utf-8')
}
async function importCalls(f){
 if(!f)return
 try{
  if(f.size>2000000)throw Error()
  const list=JSON.parse(await f.text())
  if(list.schema!==2||!Array.isArray(list.predictions)||!list.predictions.every(validCall))throw Error()
  let prev=safeCalls(read(nxKey,forecasts)),merged=safeCalls(prev.concat(list.predictions))
  if(!storeCalls(merged))throw Error()
  nxTo(3);showDialog('导入完成','本次新增 '+(merged.length-prev.length)+' 条，重复记录已跳过。只采用预测部分，结果按本机资料重算。')
 }catch{showDialog('导入失败','请检查文件格式、时间和浏览器本地存储权限。原记录保留。')}
}
function auditLag(){
 let rs=ghRows.filter(r=>r.kind==='PR'&&r.first&&r.created).map(r=>({r,lag:(Date.parse(r.first)-Date.parse(r.created))/36e5})).filter(d=>d.lag>=0).sort((a,b)=>a.lag-b.lag)
 let outcomes=rs.filter(d=>d.r.merged&&Date.parse(d.r.merged)>Date.parse(d.r.first))
 showDialog('本机实际核验延迟',`<p>以首次成功读取并解析 PR 详情页的时间计。收录列表和详情核验时间可能不同。</p><div class="nxcalc"><b>${rs.filter(d=>d.lag<=24).length} / ${rs.length} 条在创建后 24 小时内首次核验</b><p>全部样本中有 ${outcomes.length} 条已能确认首次核验早于合并。尚未合并的条目仍需等待。</p></div><p class="nxquiet">只描述当前保留的样本。选择存在偏差，不能推算对全部 PR 的发现率。</p>
 ${rs.map(({r,lag})=>`<div class="thin"><div class="nxline">${link(r.url,shortRepo(r)+' #'+r.number)}<b>${dur(lag)}</b></div><div class="nxquiet">${ndate(r.created,true)} 创建 → ${ndate(r.first,true)} 首次核验</div>${r.merged?badge(outcomes.some(v=>v.r===r)?'核验后合并':'合并后才核验','blue'):''}</div>`).join('')}`)
}


function relationPairs(){
 const issue=ghRows.filter(r=>r.kind==='议题'&&r.checked),pull=ghRows.filter(r=>r.kind==='PR'&&r.checked)
 const pairs=[]
 for(const a of issue)for(const b of pull){
  const listed=a.relations.some(x=>x.url===b.url&&x.type==='linked')
  const said=b.relations.some(x=>x.url===a.url&&x.type==='mentions')
  if(!listed&&!said)continue
  const authors=!(a.author&&b.author)?'作者未知':a.author.toLowerCase()===b.author.toLowerCase()?'同一账号':'不同账号'
  const gap=(Date.parse(b.created)-Date.parse(a.created))/1000
  const kind=listed?(said?'双向可查':'议题关联'):'提案提及'
  const i=L.cases.findIndex(c=>c.links.some(l=>l[1]===a.url))
  pairs.push({a,b,listed,said,gap,authors,kind,i,latest:a.fresh&&b.fresh&&!life.warning})
 }
 return pairs.sort((x,y)=>Number(y.latest)-Number(x.latest)||y.b.created.localeCompare(x.b.created))
}
const pairRows=relationPairs()
const humanGap=s=>Math.abs(s)<120?Math.round(Math.abs(s))+' 秒':Math.abs(s)<3600?Math.floor(Math.abs(s)/60)+' 分 '+Math.round(Math.abs(s)%60)+' 秒':dur(Math.abs(s)/3600)
const flowGap=p=>(p.gap>=0?'议题在先 · ':'提案在先 · ')+humanGap(p.gap)
let queueMode='全部',flowPick=0
function flowView(){
 const same=pairRows.filter(r=>r.authors==='同一账号').length
 NX.innerHTML=nxIntro('机会发现','从 GitHub 原页提取议题与提案之间的链接，再按账号、先后顺序和合并状态检查。',jump('核验范围与遗漏','flowHelp()','outline'))+
 `<div class="nxpanel nxpad"><div class="nxline"><div><h2>${pairRows.length} 组关联，${same} 组来自同一账号</h2><p class="nxquiet">同一议题可以对应多项提案。不同账号也可能在同一团队工作。</p></div><div class="nxbtns" id="flowPick"></div></div></div>
 ${echoStrip()}<div class="nxsplit flowSplit"><div class="nxpanel"><div class="nxline nxcell"><h2>议题与提案</h2>${jump('导出关联表 ↓','pairsCSV()')}</div><div class="nxlist" id="flowList"></div></div><div class="nxpanel nxpad" id="flowDetail"></div></div><div class="nxpanel gap nxpad" id="freshQueue"></div>`+nxfoot()
 flowFilter(queueMode);freshView(24)
}
function flowFilter(name,selected=-1){
 queueMode=name
 let list=pairRows.filter(x=>name==='全部'||name===x.authors||name==='已关闭'&&x.b.state==='closed')
 el('flowPick').innerHTML=['全部','同一账号','不同账号','已关闭'].map(s=>nxbtn(s,"flowFilter('"+s+"')",s===name)).join('')
 flowPick=selected>=0?selected:pairRows.indexOf(list[0])
 el('flowList').innerHTML=list.map(p=>{const id=pairRows.indexOf(p)
 return `<button class="flowrow" aria-pressed="${id===flowPick}" onclick="flowFilter(queueMode,${id});if(innerWidth<916)el('flowDetail').scrollIntoView()"><span class="nxline"><strong>${esc(shortRepo(p.b))}　#${p.a.number} → #${p.b.number}</strong>${stateChip(p.b)}</span><span class="flowtxt">${esc(p.a.title)}</span><span class="badgebar">${badge(p.authors,p.authors==='同一账号'?'gold':'blue')}${badge(p.kind)}${p.latest?'':badge('含历史','gold')} <span class="nxquiet">${flowGap(p)}</span></span></button>`}).join('')||'<p class="empty">当前没有匹配的已核验关联。</p>'
 let p=pairRows[flowPick]
 if(!p){el('flowDetail').innerHTML='更换筛选条件或手动更新后再看。';return}
 const c=L.cases[p.i],desc=p.authors==='同一账号'?'两页作者的 GitHub 账号相同。还需要独立环境复现。':'两页的作者信息不能证明彼此独立。还需要对照实验。'
 const context=p.listed?'议题页把这项 PR 列为关联。':'提案页提及该议题，未在核验到的议题关联列表中找到这项提案。'
 el('flowDetail').innerHTML=`<div class="nxline nxhead"><h2>${esc(shortRepo(p.a))} · 证据链</h2>${badge(p.latest?'本轮核实':'含历史记录',p.latest?'green':'gold')}</div>
 <div class="flowpath">${[p.a,p.b].sort((a,b)=>a.created.localeCompare(b.created)).map(r=>`<div><div class="nxline">${jump(r.kind+' #'+r.number+' · 详情','lifeDetail('+ghRows.indexOf(r)+')')}${stateChip(r)}</div><p>${link(r.url,r.title)}</p><div class="nxquiet">${esc(r.author?'@'+r.author:'作者未知')}　${ndate(r.created,true)}:${r.created.slice(17,19)}</div></div>`).join(`<span>相隔 ${humanGap(p.gap)}</span>`)}</div>
 <div class="nxcalc ${p.authors==='同一账号'?'alert':''}">${context}${desc}</div>
 <h3>${esc(c?.title||'在什么条件下可以稳定复现？')}</h3>
 <p class="nxquiet gap">${esc(c?.idea||'写出最小失败输入，冻结环境，分开比较原版本和修复版本，保留所有失败日志。')}</p>
 <div class="actline">${p.i===0?jump('运行实验','sortLab()','nxblue'):p.i===3?jump('模拟选优偏差','biasLab()','nxblue'):c?jump('专题资料','dossier('+p.i+')','nxblue'):''}${jump('导出研究卡 ↓','cardNote('+flowPick+')','outline')}${canPredict(p.b)?jump('记录预测','predict('+ghRows.indexOf(p.b)+')'):''}</div>`
}
function flowHelp(){
 showDialog('证据链如何形成',`<p>只接受核验记录中真实存在的链接。议题的关联列表指向提案，或提案页有指向议题的引用。两种方向均命中才标「双向可查」。同题词和标题相似度都不会创建这类关联。</p>
 <p>当前只对保留的核验记录作连接。部分专题人工选取，其他按公开样本轮换。单次核验总预算 24 页，提案提及的链接也有截断。</p>
 <p>这里统计链接两端的作者登录名。有关联不能推断已解决，合并也无法证明已上线。两次创建的时间差不能解释成响应时间。</p>
 <p>下方候选取本轮列表中有精确时间、创建至首次收录不超过指定时间的 PR 和议题。默认略过常见文档与依赖维护标题，列表按首次收录和创建时刻降序。没有核验的条目仅提供原文入口。</p>`)
}
function freshView(h,noisy=false){
 const xs=current.filter(x=>x.kind==='议题'||x.kind==='PR').filter(x=>x.date.length>10&&Date.parse(x.first)>=Date.parse(x.date)&&Date.parse(x.first)-Date.parse(x.date)<=h*36e5)
 const filtered=xs.filter(x=>noisy||!(/^(?:docs?\b|\[docs\]|typo|chore\b|bump\b|update dependencies|dependency sweep|readme)/i.test(x.title))).sort((a,b)=>b.first.localeCompare(a.first)||by(a,b))
 el('freshQueue').innerHTML=`<div class="nxline nxhead"><div><h2>早期收录 · ${filtered.length} 条</h2><p class="nxquiet">从创建到本机首次收录不超过 ${h} 小时的本轮议题与提案，已过滤 ${xs.length-filtered.length} 条维护类标题。</p></div><div class="nxbtns">${[1,6,24,72].map(n=>nxbtn(n+' 小时','freshView('+n+','+noisy+')',h===n)).join('')}${nxbtn('含维护类','freshView('+h+','+(!noisy)+')',noisy)}</div></div>`+filtered.map(x=>`<article class="nxitem"><div><span class="badgebar">${badge(x.kind)}${x.change?badge(x.change,'green'):''}<span class="nxquiet">${esc(x.source)} · ${ndate(x.first)} 收录</span></span><h3>${link(x.url,x.title)}</h3></div>${jump(humanGap((Date.parse(x.first)-Date.parse(x.date))/1000)+' · 核对','nxCard('+D.items.indexOf(x)+')','outline')}</article>`).join('')+(filtered.length?'':'<p class="empty">当前无匹配记录，试试更宽的时限。</p>')
}
function pairsCSV(){
 nxCSV('议题与提案关联',[['议题','提案','议题作者','提案作者','作者对比','链接方向','议题创建 UTC','提案创建 UTC','提案减议题秒数','提案状态','议题核验 UTC','提案核验 UTC','均为本轮'],...pairRows.map(p=>[p.a.url,p.b.url,p.a.author,p.b.author,p.authors,p.kind,p.a.created,p.b.created,p.gap,p.b.state,p.a.checked,p.b.checked,p.latest])])
}
function cardNote(i){
 const p=pairRows[i],c=L.cases[p.i]
 const note=['# '+(c?.title||'研究问题待填写'),'','工作台快照 '+D.stamp,'', '## 已核对的时间与账号','',
 ...[p.a,p.b].flatMap(r=>['- '+r.kind+' #'+r.number+' · '+r.state+' · '+(r.author||'作者未知'),'  '+r.url,'  创建于 '+r.created+'，核验于 '+r.checked,'']),
 p.kind+'，'+p.authors+'，'+flowGap(p)+'。两者有链接，独立性、因果关系和修复效果均待验证。','',
 '## 实验设计','',c?.idea||'写出最小失败输入，冻结环境，比较原版本与修复版本。','',
 '- [ ] 预先写下预期现象和推翻假设的条件','- [ ] 记录运行环境、依赖版本、重复次数、失败日志和计算成本','- [ ] 区分提案、合并、发布和用户实际采用','- [ ] 访谈遇到同样问题的团队，核实频率和现有解决成本','','## 结果与反例','','待记录。','',...(c?.links||[]).map((v,j)=>'- 相关材料 '+(j+1)+'　'+v[1])]
 nxFile(shortRepo(p.a)+'-'+p.a.number+'-'+p.b.number+'.md',note.join('\n'),'text/markdown;charset=utf-8')
}
function runLog(){
 return '<div class="nxpanel nxpad gap"><h3>最近的手动更新</h3><div class="nxquiet">仅显示本版本开始记录的最近 60 轮，新增以首次进入当前资料库为准。</div>'+
 (D.runs||[]).slice(-6).reverse().map(r=>'<div class="nxline thin"><span>'+ndate(r.stamp,true)+'</span><span>'+r.count+' 条　新增 '+r.added+'　变更 '+r.changed+'　异常 '+r.fail+'</span></div>').join('')+'</div>'
}
function echoStrip(mini=false){
 const es=D.echoes||[]
 if(!es.length)return mini?'':'<div class="nxpanel nxpad gap"><b>跨仓相似报告</b><p class="nxquiet">过去 30 天未检出满足条件的同账号跨仓记录。'+jump('查看检测方法','echoModal(-1)')+'</p></div>'
 const top=mini?es.slice(0,1):es.slice(0,4)
 return `<div class="nxpanel echostrip">${top.map((e,j)=>{
 const a=D.items[e.i],b=D.items[e.j],org=x=>x.url.split('/')[3],owner=x=>org(x)==='anthropics'?'Anthropic':org(x)==='openai'?'OpenAI':org(x)
 return `<div class="nxline"><div class="badgebar">${badge('跨仓相似报告','gold')}<b>${esc(owner(a))} 与 ${esc(owner(b))}</b> <span>同一账号 · 相隔 ${humanGap(e.seconds)} · 标题词重合 ${Math.round(100*e.terms.length/e.n)}%</span>${a.seen===D.stamp&&b.seen===D.stamp?'':badge('含历史')}</div>${jump('并排核对 →','echoModal('+j+')')}</div>`}).join('')}${!mini&&es.length>4?jump('查看全部 '+es.length+' 组','echoModal(0)'):''}</div>`
}
function echoModal(index){
 let es=D.echoes||[],e=es[index],x=e?[D.items[e.i],D.items[e.j]]:[],c=e?L.cases.findIndex(v=>x.every(t=>v.links.some(l=>l[1]===t.url))):-1
 const clock=s=>ndate(s,true)+':'+s.slice(17,19)
 showDialog('同一作者，两个仓库',`${e?`<div class="nxline"><b>${esc('@'+x[0].extra)}</b>${badge('相隔 '+humanGap(e.seconds),'gold')}${es.length>1?jump('下一组 '+(index+1)+' / '+es.length,'echoModal('+((index+1)%es.length)+')'):''}</div>
 ${x.map((t,j)=>`<section class="thin"><div class="nxline"><b>${esc(t.source.replace(/^GitHub · /,''))}</b>${jump('查看记录','nxCard('+(j?e.j:e.i)+')')}</div><p>${link(t.url,t.title)}</p><p class="nxquiet">${clock(t.date)} 创建　·　${clock(t.first)} 首次收录</p></section>`).join('')}
 <div class="nxcalc"><b>${e.terms.length} 个共同词 / ${e.n} 个不同词 · ${(100*e.terms.length/e.n).toFixed(1)}%</b><p class="nxmono">${esc(e.terms.join(' · '))}</p>两个链接都保留。来自同一账号的材料不能当作两个独立报告者，标题相近也不能说明两处问题相同。</div>
 ${c>=0?`<h3>${esc(L.cases[c].title)}</h3><p>${esc(L.cases[c].fact)}</p>${jump('查看低算力实验设计','dossier('+c+')','nxblue')} ${c===11?jump('测日志可辨识性 →','traceLab()','outline'):''}`:''}`:''}
 <p class="nxquiet">按 GitHub 登录名与记录类型分组，筛选 30 天内、跨仓库、相隔不超过 24 小时的记录。标题经过 Unicode 规范化和版本号清理，词集合交集至少 5 项，交并比至少 60%。规则主要适合英文标题，阈值用于筛查，未经统计校准。最多保留最近 100 组。</p>`)
}
