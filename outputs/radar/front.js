'use strict';
const $=s=>document.querySelector(s),D=JSON.parse($('#data').textContent),L=D.lib,B=D.bge,P=D.pulse,X=P.rows||[],byid=(a,k)=>a.find(x=>x.id===k),e=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c])),num=x=>x==null?'—':x.toLocaleString('zh-CN'),dt=x=>x?x.slice(0,16).replace('T',' '):'—',sum=(a,f)=>a.filter(f).length,utc=()=>new Date().toISOString().slice(0,10),num2=x=>x.toFixed(2),route=()=>location.hash.slice(1).split('/'),live=location.protocol==='http:',safe=u=>{
if(typeof u!=='string'||!/^https:\/\/[^/@?#\s\\]+(?:[/?#]|$)/i.test(u)||/[\u0000-\u0020\s\\<>"]/.test(u))return false
try{let a=new URL(u);return a.protocol==='https:'&&!!a.hostname&&!a.username&&!a.password}catch{return false}
},link=(u,t,c='')=>safe(u)?`<a target="_blank" rel="noopener noreferrer" class="${c}" href="${e(u)}">${e(t)} ↗</a>`:e(t),local=(u,t,c='')=>live?`<span class="meta">${e(t)} · 离线版</span>`:`<a class="${c}" href="${e(u)}">${e(t)} ↗</a>`,xbook='X热帖Benchmark/X热帖Benchmark.html',tag=(s,c='pill')=>`<span class="${c}">${e(s)}</span>`,btn=(a,k,t,c='')=>`<button class="${c}" data-a="${a}" data-k="${e(k)}">${e(t)}</button>`,stats=a=>`<div class="stats">${a.map(([v,t])=>`<div><strong>${e(v)}</strong><span class="meta">${e(t)}</span></div>`).join('')}</div>`,head=(n,t,p='')=>`<div class="eyebrow">${n}</div><h1>${t}</h1><p class="mut">${p}</p>`;
const STORE='nexus.front.1',main=$('main'),tabs={home:'本轮速览',analysis:'数据分析',pulse:'X 观察',topic:'研究专题',verify:'预测复盘',search:'跨库检索',sources:'资料库'},fresh=D.items.filter(i=>i.change==='新增'),within=fresh.filter(i=>i.recent),xnotes=k=>byid(L.extra,k),
xarchived=L.extra.filter(r=>!byid(X,r.id)).map(r=>({...r,url:r.post,title:'',cur:null,archive:true})),
xselected=X.filter(x=>xnotes(x.id)).concat(xarchived).sort((a,b)=>b.date.localeCompare(a.date)),
xCurrent=(r,k,at)=>!!P.stamp&&!P.warning&&P.stamp===at&&(!Array.isArray(P[k])||P[k].includes(r.id)),
xold=X.filter(x=>x.prev&&!x.error&&xCurrent(x,'readIds',x.cur?.at)),
xfailed=X.filter(x=>x.error&&xCurrent(x,'failedIds',x.lastTry)),
xstat=P.warning?[]:P.stats||[],
xWarnCount=Number(!!P.warning)+xstat.filter(s=>s.error).length+xfailed.length,
ref=k=>byid(L.refs,k);
let mem={v:1,stars:{},notes:{},log:{},done:{}},ok=true,timer;
try{const v=JSON.parse(localStorage.getItem(STORE)||'null');if(v)mem=validateBook(v)}catch{ok=false}
function validateBook(r){
 if(!r||r.v!==1||!['stars','notes','log','done'].every(g=>r[g]&&typeof r[g]==='object'&&!Array.isArray(r[g])))throw Error()
 for(const g of ['stars','notes','log','done'])for(const [k,v] of Object.entries(r[g])){
 if(!/^(?:[a-z0-9]{1,32}|[rx]:[0-9a-z]+)$/.test(k)||k in Object.prototype)throw Error()
 if(g==='stars'&&(!safe(v.url)||typeof v.title!=='string'))throw Error()
 if(g==='notes'&&(!byid(L.topics,k)||typeof v!=='string'))throw Error()
 if(g==='done'&&v!==true)throw Error()
 if(g==='log'){const q=byid(L.questions,k);if(!q||!Number.isInteger(v.p)||v.p<0||v.p>100||!validDate(v.at)||v.at.slice(0,10)>='2027-01-10'||v.at>new Date().toISOString())throw Error()
 if(v.y==null){if('url'in v||'reason'in v||'closed'in v)throw Error()}
 else if(![0,1,'?'].includes(v.y)||!validDate(v.closed)||v.closed.slice(0,10)<q.due||v.closed>new Date().toISOString()||!safe(v.url)||typeof v.reason!=='string'||!v.reason.trim())throw Error()}
 }
 return r
}
function persist(){if(!ok){caption();return}try{localStorage.setItem(STORE,JSON.stringify(mem))}catch{ok=false}caption()}
function caption(){$('#backup b').textContent=Object.keys(mem.stars).length||'';let notes=[];if(!ok)notes.push('本地记录无法读取或保存，已停止写入以保护原数据。请在关闭前导出本次手记。');if(live)notes.push('临时检索服务仅提供本页与检索。完整材料请从文件夹打开总览。关闭服务前导出手记，端口变化后记录不互通。');$('#notice').hidden=!notes.length;$('#notice').textContent=notes.join(' ')}
function toast(s){clearTimeout(timer);let t=$('#toast');t.textContent=s;t.hidden=false;timer=setTimeout(()=>t.hidden=true,3100)}
function down(name,text){const a=document.createElement('a');a.href=URL.createObjectURL(new Blob([text],{type:'text/plain;charset=utf-8'}));a.download=name;a.click();setTimeout(()=>URL.revokeObjectURL(a.href),1500)}
function openSheet(s){$('#sheet').innerHTML=s;if(!$('dialog').open)$('dialog').showModal()}
const star=k=>btn('star',k,mem.stars[k]?'已收藏':'＋ 收藏','act'+(mem.stars[k]?' on':'')),keyed=k=>k.startsWith('x:')?(byid(X,k.slice(2))||byid(xarchived,k.slice(2))):k.startsWith('r:')?ref(k.slice(2)):D.items.find(i=>i.key===k);
function book(){let a=Object.entries(mem.stars);openSheet(`<h2>我的手记</h2><p class="meta">${a.length} 条收藏 · ${Object.keys(mem.notes).length} 篇专题草稿 · ${Object.keys(mem.log).length} 条预测</p><p class="meta">只存在当前浏览器和页面。更换路径、浏览器或端口前请导出。导入只补缺失项，不覆盖本机记录。</p><div class="opts">${btn('export','','导出 JSON','dark')}${btn('import','','导入 JSON')}${btn('paper','','导出阅读手记')}<input hidden type="file" id="up" accept=".json"></div>${Object.keys(mem.notes).map(k=>`<div class="mini"><b>${e(byid(L.topics,k)?.name)}</b><p>${e(mem.notes[k])}</p></div>`).join('')}<h3 class="block">收藏的材料</h3>${a.map(([k,x])=>`<div class="entry spread">${link(x.url,x.title)}${star(k)}</div>`).join('')||'<p class="mut">在信息流、X 或专题里收藏一条材料，它会留在这里。</p>'}`)
$('#up').onchange=async ev=>{try{let f=ev.target.files[0];if(!f||f.size>5000000)throw Error();const r=validateBook(JSON.parse((await f.text()).replace(/^\uFEFF/,'')));let temp=JSON.parse(JSON.stringify(mem));for(let g of ['stars','notes','log','done'])for(const [k,v]of Object.entries(r[g]))if(!Object.hasOwn(temp[g],k))temp[g][k]=v;
mem=temp;persist();book();$('#sheet').insertAdjacentHTML('afterbegin','<p class="tip">导入完成。已有记录保留原值。</p>');draw(false)}catch{$('#sheet').insertAdjacentHTML('afterbegin','<p class="warn">文件无效或含不合规则的预测，本次未导入。</p>')}}}
function validDate(t){return typeof t==='string'&&Number.isFinite(Date.parse(t))&&new Date(t).toISOString()===t}
function hero(){let m=Math.max(1,...D.days.map(x=>x[1])),err=D.stats.filter(i=>i.error).length,miss=xWarnCount+D.pstats.filter(r=>r[2]).length
return `<div class="spread" style="margin-bottom:16px"><span class="meta"><b>手动采集</b>　${dt(D.stamp)} 北京时间　·　${D.stats.length-err}/${D.stats.length} 路无报错</span><a href="#sources" class="medium">${miss+err||'查看'} ${miss+err?'项采集提示':'更新范围'} →</a></div>
<section class="hero"><div><div class="eyebrow"><span class="tdot"></span>本期研究　 /　AI × 金融　 /　${L.edition}</div><h1>热帖里的负 240 亿，准吗？</h1><p>帖子写的是负 240 亿美元。对照甲骨文公告的自由现金流附表，按十亿美元取整，相差 <b class="accent">4.18 亿美元</b>。这道题可以测出 AI 会不会核对精度、期间和附表。</p><div class="row"><a href="#topic/audit" class="btn">打开研究专题　→</a><a class="more" href="#analysis/finance">看财报数据 →</a>${local("热点选题/热点选题台.html","热点选题台","more")}${link(ref('f01').url,'核对原表','more')}</div></div>
<div class="chart"><div class="spread"><b>近七日发布分布</b><span class="meta">条</span></div><div class="bars">${D.days.map(([d,n])=>`<div>${n}<i style="height:${Math.max(2,68*n/m)}px"></i>${d.slice(5).replace('-','/')}</div>`).join('')}</div><div class="meta">仅本轮 · 不含 X 转述 · 末日未结束</div></div></section>
${stats([[D.live,'本轮去重记录 / 存档 '+D.items.length],[fresh.length,'新增 · 近 72h 有 '+within.length],[P.warning?'—':P.added??'—','新增 X · 可对比 '+(P.warning?'—':xold.length)],[L.refs.length,'材料 · '+L.topics.length+' 个专题']])}`}
let filter='now',term='',kind='',take=12,xfilter='checks',xs='',xtake=15;
function home(){main.innerHTML=hero()+`<div class="cols"><section class="card"><div class="spread"><h2>信息流</h2>${local('本轮更新简报.md','本轮简报','medium')}</div><div id="filters" class="opts"></div><div class="row"><input id="term" type="search" placeholder="筛选标题、来源或方向" aria-label="筛选信息流" value="${e(term)}"><select id="kind" aria-label="材料类型"><option value="">所有类型</option>${[...new Set(D.items.map(x=>x.kind))].map(k=>`<option ${k===kind?'selected':''}>${e(k)}</option>`).join('')}</select></div><div id="view"></div></section>
<aside><div class="card"><div class="eyebrow">优先阅读　/　本轮 ${D.picks.length} 条</div>${D.picks.map(i=>`<div class="entry"><span class="meta">${e(i.source)} · ${i.date.slice(5,10)}</span>${link(i.url,i.title,'title')}</div>`).join('')}<p class="meta block">访谈、论文、发布各优先展示最新新增一条，缺少新增时用当轮旧记录补位。</p></div><div class="card"><div class="spread"><h3>研究路线</h3><a href="#topic">全部 →</a></div>${L.topics.slice(1,5).map(t=>`<div class="entry">${tag(t.name,'tag')}<a class="title" href="#topic/${t.id}">${t.title}</a></div>`).join('')}</div><div class="card"><h3>从研究到表达</h3>${local("热点选题/热点选题台.html","30 期选题与口播","btn full dark")}${local("热点选题/喜剧版/喜剧选题台.html","下班版 · 48 条原创段子","btn full")}<p class="meta">原话、我的思考和待验证的判断，各自保留出处。</p>${local(xbook,'X 精读与做图','btn full')}${local('访谈原话长图.html','双语访谈原片','btn full')}${local('抖音思考短片/录音与寄语Benchmark.html','试音与字幕','btn full')}</div></aside></div>`
$('#term').oninput=ev=>{term=ev.target.value;take=12;feed()};$('#kind').onchange=ev=>{kind=ev.target.value;take=12;feed()};feed()}
function feed(){const labels={now:'新收录 · 近 72h',new:'全部新增',changed:'变更',live:'本轮',all:'所有存档',unread:'本轮未读'};$('#filters').innerHTML=Object.entries(labels).map(([k,t])=>btn('filter',k,t,k===filter?'on':'')).join('')
let a=D.items.filter(i=>({now:i.recent&&i.change==='新增',new:i.change==='新增',changed:['变更','补充来源'].includes(i.change),live:i.live,all:true,unread:i.live&&!mem.done[i.key]})[filter]&&(!kind||i.kind===kind)&&[i.title,i.topic,i.source].join(' ').toLowerCase().includes(term.trim().toLowerCase())).sort((a,b)=>b.date.localeCompare(a.date))
$('#view').innerHTML=`<div class="meta pad">${a.length} 条 · 按来源日期倒序 · “近 72h”以快照时刻为准，只有日期时按北京零点计算，排除 X 转述</div>`+a.slice(0,take).map(i=>`<div class="entry ${mem.done[i.key]?'quiet':''}"><div class="row">${tag(i.kind)}${['变更','补充来源'].includes(i.change)?tag(i.change,'tag'):''}<span class="meta">${e(i.source)}　/　${e(i.topic)}</span></div>${link(i.url,i.title,'title')}<div class="spread"><small>${i.kind==='X 线索'?'转述':i.date.length===10?'来源日期':'来源'} ${dt(i.date)} · 首次收录 ${dt(i.first).slice(5)}</small><div class="row">${star(i.key)}${btn('read',i.key,mem.done[i.key]?'撤销已读':'标已读','act')}</div></div>${i.kind==='X 线索'&&safe(i.ref)?link(i.ref,'上下文'):''}</div>`).join('')+(a.length>take?btn('more','','再看 20 条','full'):a.length?'':'<p class="tip">没有匹配，试试换成所有存档或清空筛选。</p>')}



function xitem(x,compact=false){
let r=xnotes(x.id),c=x.cur,p=x.prev,delta=(key)=>{if(c?.[key]==null||p?.[key]==null)return '';let n=c[key]-p[key];return ` <span class="${n<0?'neg':'ok'}">${n>0?'+':''}${num(n)}</span>`},info=r?.title||x.title||'待阅读原帖'
return `<div class="entry"><div class="spread"><div class="row">${link(x.url,'@'+x.handle)}<small>${dt(x.date)} UTC</small>${tag(x.archive?'编辑存档':r?'本期核对':x.title?'既有精读':x.base?'原样本':'线索',r||x.title?'pill':'tag')}</div>${star('x:'+x.id)}</div>${link(x.url,info,'title')}
${r?`<p>${e(r.summary)}</p><p class="mut">复核建议　${e(r.check)}　${link(r.url,'延伸材料')}</p>`:''}
${compact?'':c?`<div class="row medium">${[['views','浏览'],['likes','赞'],['saves','收藏'],['reposts','转帖']].map(([k,t])=>`<span>${t}　<b>${num(c[k])}</b>${delta(k)}</span>`).join('')}</div><div class="meta">${p?dt(p.at)+' → ':''}${dt(c.at)} UTC　${x.error?'重读失败，保留旧值':p?xold.includes(x)?'本轮与前次读数之差':'历史读数之差':xCurrent(x,'readIds',c.at)?'本轮首次取数':'历史快照'}</div>`:'<span class="meta">'+(x.archive?'已超出线索保留期，保留编辑笔记和原帖':x.error?'读取失败，互动计数缺失':'暂缺互动计数')+'</span>'}
<div class="row meta">${x.title?local(xbook+'#study/'+x.id.slice(-6),'精读')+' '+local(xbook+'#write/'+x.id.slice(-6),'制作观点图'):''}${(x.via||[]).map((u,i)=>link(u,'索引 '+(i+1))).join(' ')}</div></div>`}
function pulse(){main.innerHTML=head('02　/　观察','X 上的讨论，哪些值得跟下去？',`${P.warning?'已保留的快照　':'采集时刻　'}${dt(P.stamp)} UTC　·　三个 UTC 日期的两个公开选编索引。本站标题均为中文编辑概括。`)+
(P.warning?`<div class="status">${e(P.warning)}</div>`:'')+stats([[P.warning?'—':P.discovered??'—','本轮索引去重'],[P.warning?'—':P.added??'—','首次发现'],[P.warning?'—':(P.ok??'—')+' / '+(P.attempted??'—'),'计数成功 / 尝试'],[P.warning?'—':xold.length,'本轮有前后两次读数']])+`<div class="cols"><div class="card"><div id="xp" class="opts" style="margin-top:0"></div><input style="width:100%" id="xs" value="${e(xs)}" type="search" aria-label="查找帖子" placeholder="作者、主题、帖子 ID"><div id="view"></div></div><aside>
<div class="card"><h3>谁值得再看一眼</h3><p class="mut medium">按关联核验材料数排序。同一作者取去重材料数，反映编辑覆盖，不能给作者的预测能力打分。</p>${leader()}</div>
<div class="card"><h3>为什么有些帖子没有数？</h3><p class="medium">每轮最多读取 12 条新线索和 12 条已采样帖子。用 FxTwitter 公开接口核对作者、ID 和时间。只读最近 30 天内的旧样本，至少间隔一小时。</p><p class="medium">浏览数可能被平台修订。两次读数间隔不同，差值不能直接按速度排名。索引各有选题偏好，覆盖不到全站。</p>${local(xbook,'原 72 条互动快照','btn full')}<a class="btn full" href="#sources">检查来源状态</a></div></aside></div>`
$('#xs').oninput=ev=>{xs=ev.target.value;xtake=15;drawX()};drawX()}
function leader(){let a=new Map;for(let r of L.refs)for(let k of r.links){let x=byid(X,k);if(x){if(!a.has(x.handle))a.set(x.handle,new Set);a.get(x.handle).add(r.id)}}
return [...a].sort((a,b)=>b[1].size-a[1].size||a[0].localeCompare(b[0])).slice(0,7).map(([k,s])=>`<div class="entry"><div class="spread"><b>@${e(k)}</b>${tag(s.size+' 项')}</div>${L.topics.filter(t=>t.refs.some(v=>s.has(v))).map(t=>`<a class="medium" href="#topic/${t.id}">${t.name} →</a>`).join('　')}</div>`).join('')}
function drawX(){
let labels={checks:'本期核对',moves:'本轮变化',added:'新增线索',deep:'既有精读',all:'全部留存'}
let needle=xs.trim().toLowerCase().replace(/^@/,'')
let a=(xfilter==='checks'?xselected:X).filter(x=>({checks:true,moves:xold.includes(x),added:xCurrent(x,'addedIds',x.first),deep:x.title,all:true})[xfilter]&&[x.handle,x.id,x.title,xnotes(x.id)?.title,xnotes(x.id)?.summary].join(' ').toLowerCase().includes(needle))
$('#xp').innerHTML=Object.entries(labels).map(([k,v])=>btn('xfilter',k,v,k===xfilter?'on':'')).join('')
let hint=P.warning&&['moves','added'].includes(xfilter)?'本轮 X 更新未完成。可在全部留存查看最近有效记录。':'未匹配这组帖子，可以切换到全部留存。'
$('#view').innerHTML=`<div class="meta pad">${a.length} 条${xfilter==='checks'?'核对笔记':'留存'} · 依原帖时间排序</div>`+a.slice(0,xtake).map(x=>xitem(x)).join('')+(a.length>xtake?btn('xm','','再看 20 条','full'):a.length?'':`<div class="tip">${hint}</div>`)}
function refcard(r){return `<div class="entry"><div class="spread"><span>${tag(r.topic)}　<small>${e(r.entity)}　·　${r.date}</small></span>${star('r:'+r.id)}</div><h3 class="note">${e(r.title)}</h3><p>${e(r.summary)}</p><p class="meta">${link(r.url,'看原文')}　${e(r.locator)}</p>
<details><summary>复核步骤${r.metrics?'与数字':''}　·　建议 ${e(r.due)} 复看</summary>${r.metrics?`<div class="scroll"><table><tr><th>字段</th><th>数值与单位</th><th>期间</th></tr>${r.metrics.map(v=>`<tr><td>${e(v.name)}</td><td>${num(v.value)} ${e(v.unit)}</td><td>${e(v.period)}</td></tr>`).join('')}</table></div>`:''}<div class="tip">${e(r.check)}</div></details></div>`}
const triage=(t,v)=>{let x=L.triage?.items.find(r=>r.topic===t.id&&r.url===v.url&&r.title===v.title);return x?`<div class="medium">${tag(['偏题','可作背景','优先核查'][x.grade],['tag warm','tag','pill'][x.grade])}　${e(x.reason)}</div>`:''}
function related(t){const z=byid(D.matches,t.id)
if(!z)return '<div class="tip">更新快照后，可双击 <b>重算专题匹配.cmd</b>，按当前情报重新计算七个专题。未使用旧的匹配结果。</div>'
const card=(v,i)=>`<div class="entry"><span class="score">#${i+1}　${v.score.toFixed(4)}</span>　${tag(v.kind,'tag')} <small>${e(v.source)} · ${e(v.date.slice(0,10))}</small>${link(v.url,v.title,'title')}${triage(t,v)}</div>`
return `<div class="card" id="matches"><div class="eyebrow">机器推荐　/　保留原始排名</div><h3>这轮快照里，哪些线索与本题相近？</h3><p class="meta">BGE 对 ${D.items.length} 条存档全部打分，包含历史留存。数值是语义相似度，不能证明材料相关或相互引用。X 线索沿用转述日期。下方如有初筛标记，仅依据标题编辑，不代表全文结论。</p><p class="tip">${e(z.query)}</p>${z.hits.slice(0,3).map(card).join('')}<details><summary>展开第 4 至 ${z.hits.length} 条</summary>${z.hits.slice(3).map((v,i)=>card(v,i+3)).join('')}</details></div>`}
function newVid(t){return L.currentVideos.filter(x=>x.topic===t.id).map(v=>`<div class="entry">${tag('本期补充')}　<small>${e(v.name)}　·　${v.date} 北京时间</small>${link(v.url,v.title,'title')}<p class="meta">编辑提问　${e(v.cue)}　${v.related?link(v.related,'节目页'):''}</p></div>`).join('')}
const drafts=Object.create(null)
document.addEventListener('input',ev=>{if(ev.target.id==='note'){let k=ev.target.dataset.topic;drafts[k]=ev.target.value;$('#unsaved').textContent='暂存在本页。刷新或关闭前请保存。'}})
function topic(k){let t=byid(L.topics,k)||L.topics[0],rs=t.refs.map(ref),posts=[...new Set(rs.flatMap(v=>v.links))].map(i=>byid(X,i)).filter(Boolean),qs=L.questions.filter(q=>q.group===t.id),i=L.topics.indexOf(t)
main.innerHTML=`<div class="split"><aside class="rail"><div class="eyebrow" style="padding:10px 12px;white-space:nowrap">研究专题　/　07</div>${L.topics.map((t,j)=>`<a class="${j===i?'on':''}" href="#topic/${t.id}"><span>0${j+1}</span>${t.name}</a>`).join('')}</aside>
<div>${head('研究手记　0'+(i+1)+'　/　'+L.edition,t.title,t.lead)}
<div class="opts"><a class="btn small" href="#topic/${t.id}/posts">${posts.length} 条讨论 ↓</a><a class="btn small" href="#topic/${t.id}/source">${rs.length} 项材料 ↓</a><a class="btn small" href="#topic/${t.id}/video">${t.video.length+L.currentVideos.filter(v=>v.topic===t.id).length} 段访谈 ↓</a>${D.matches.length?`<a class="btn small" href="#topic/${t.id}/matches">新线索 ↓</a>`:""}<a class="btn small" href="#topic/${t.id}/draft">写观点 ↓</a></div>
<div class="card"><div class="eyebrow">可以自己做的实验</div><h3>${t.name}怎么验证</h3><p>${e(t.plan)}</p><p class="tip"><b>什么情况下要收回判断</b><br>${e(t.fail)}</p>${qs.map(q=>`<a class="btn small" href="#verify/${q.id}">记录预测 · ${e(q.title)} →</a>`).join(' ')}</div>
<div class="card" id="posts"><h2>01　讨论从哪来</h2><p class="meta">按研究问题对读。并列不代表互相引用、观点一致或存在私人联系。</p>${posts.map(x=>xitem(x,true)).join('')}</div>
<div class="card" id="source"><h2>02　原始材料与复算</h2>${rs.map(refcard).join('')}</div><div class="card" id="video"><h2>03　带着问题看访谈</h2>${newVid(t)}${t.video.map(k=>{let v=D.videos[k];return `<div class="entry"><small>${e(v.date)}　·　${e(v.name)}</small>${link(v.url,v.title,'title')}<p class="meta">${e(v.cue)}</p></div>`}).join('')}${local('AI研究者与团队-关注清单和关系图.html','人物与直接交流记录')}</div>
${related(t)}<div class="card" id="draft"><div class="eyebrow">我的观点　/　编辑示例，非嘉宾原话</div><h2>换成自己的说法</h2><textarea id="note" data-topic="${t.id}" rows="5" maxlength="6000" aria-label="个人观点">${e(drafts[t.id]??mem.notes[t.id]??t.post)}</textarea><div class="opts">${btn('save',t.id,'保存手记','dark')}${btn('copy',t.id,'复制文案')}${btn('doc',t.id,'下载文案与来源')}${local('观点帖工作室/观点帖模板.html','打开制图模板','btn')}</div><p class="meta"><span id="unsaved">${Object.hasOwn(drafts,t.id)?"暂存在本页。刷新或关闭前请保存。":"保存后可从我的手记导出。"}</span>发布前核对个人经历和事实，贴上出处。</p></div>
<a class="btn" href="#topic/${L.topics[(i+1)%L.topics.length].id}">下一题　${L.topics[(i+1)%L.topics.length].name} →</a></div></div>`}



const lock='2027-01-10',cards=Object.values(D.panel).flat().filter(r=>'actual'in r),hits=(a,k)=>sum(a,r=>r[k]===r.actual)
function backtest(){return `<div class="card block"><div class="eyebrow">历史回放　/　2022 Q1 – 2026 Q3</div><a href="#analysis/finance" class="btn small">平衡准确率与样本敏感性 →</a><h2 class="note">下一季，现金购建支出占收入的比例会上升吗？</h2>
<p>每家公司从第 13 个季度开始逐季回放。只用上季财报公开时已知的信息，比较两条简单规则。A 沿用上一季的环比方向，B 沿用去年同季相对前一季的方向。相等计为未上升。</p>
<div class="tip">共 ${cards.length} 次。规则 A 命中 <b>${hits(cards,'momentum')}</b> 次，规则 B 命中 <b>${hits(cards,'season')}</b> 次，每次都猜上升命中 <b>${sum(cards,r=>r.actual)}</b> 次。<b>${sum(cards,r=>r.actual)>Math.max(hits(cards,"momentum"),hits(cards,"season"))?"总猜上升在这段样本里反而更准。":""}</b>同一家公司有多季记录，样本小。这是事后回放，不计入个人预测。</div>
<div class="scroll"><table><thead><tr><th>公司</th><th>2026 Q3 占比</th><th>A 上季</th><th>B 去年</th><th>总猜上升</th><th>近 7 季实际方向</th></tr></thead><tbody>${Object.entries(D.panel).map(([k,all])=>{let a=all.slice(12);return `<tr><td>${link(a.at(-1).url,k)}</td><td>${num2(a.at(-1).ratio)}%</td><td>${hits(a,'momentum')}/${a.length}</td><td>${hits(a,'season')}/${a.length}</td><td>${sum(a,r=>r.actual)}/${a.length}</td><td>${a.map(v=>v.actual?'↗':'↘').join(' ')}</td></tr>`}).join('')}</tbody></table></div>
<details><summary>展开逐季判断与披露日</summary><div class="scroll"><table><tr><th>公司 / 季度</th><th>只读到</th><th>数据齐备</th><th>购建 / 收入 · 百万美元</th><th>A</th><th>B</th><th>实际</th></tr>${Object.entries(D.panel).map(([k,v])=>v.slice(12).map(r=>`<tr><td>${k} ${r.q}</td><td>${r.cut}</td><td>${link(r.url,r.asof)} ${r.prevUrl?link(r.prevUrl,"前期"):""}</td><td>${num(r.cash)} / ${num(r.sales)}</td>${[r.momentum,r.season,r.actual].map(i=>`<td>${i?'升':'否'}</td>`).join('')}</tr>`).join('')).join('')}</table></div></details>
<p class="meta">采用本地自然季度表，四项数据齐备日为可用日，未模拟历史修订的所有版本。指标包括公司其他购建活动。${local('四家公司季度财报.csv','76 行原表')}　${local('财报取数明细.csv','取数明细')}</p></div>`}
function verify(){let a=Object.values(mem.log),due=L.questions.filter(q=>q.due<=utc()&&mem.log[q.id]),closed=a.filter(v=>[0,1].includes(v.y)),loss=closed.reduce((v,r)=>v+(r.p/100-r.y)**2,0)/closed.length
main.innerHTML=head('04　/　预测复盘','先写下概率，再看公告','六道可证伪的经营指标题，空白起步。所有截止日按 UTC，自 2027-01-10 起停止录入。记录只存在本地，可导出留档。')+stats([[a.length+' / '+L.questions.length,'已记录概率'],[closed.length+' / '+due.length,'已判定 / 已到期'],[closed.length?loss.toFixed(3):'—','个人 Brier 分数'],[closed.length?(0.25-loss).toFixed(3):'—','相对 50% 基线少损失']])+`<details class="card"><summary>评分、日期与防止事后改写</summary><p>保存时记下设备时间，页面不允许修改已存概率。只在复核日及以后凭新来源和说明结算。未决可稍后补证。Brier 分数为平均 (概率 − 结果)²，越低越好。恒报 50% 的损失为 0.25。覆盖数单独列出，未决不进分母。</p><p>日期是建议复核日。以截至复核日的首次可比披露为准，缺失时保留未决。记录使用本机时间和可编辑的备份文件，不能充当第三方可信时间戳。以下均为自拟问题。</p></details><div class="grid">${L.questions.map(q=>{let v=mem.log[q.id],r=ref(q.ref),status=!v?'未记录':v.y===1?'已证实':v.y===0?'未发生':v.y==='?'?'未决':utc()>=q.due?'待复核':'等待披露';return `<div class="card" id="${q.id}"><div class="spread note">${tag(status)}<small>${q.due} 复核</small></div><h3>${q.title}</h3><p class="medium">${q.rule}</p><p class="meta">${link(r.url,'原始基准')}　<a href="#topic/${q.group}">专题依据 →</a></p>
${v?`<div class="tip">概率 <b>${v.p}%</b>　·　${dt(v.at)} UTC${v.y!=null?`<br>${link(v.url,'复核依据')}　${e(v.reason)} · ${dt(v.closed)} UTC`:''}</div>${utc()>=q.due&&![0,1].includes(v.y)?btn('resolve',q.id,'登记结果'):''}`:utc()>=lock?'<p class="mut">已截止，未参与。</p>':`<div class="row"><input aria-label="概率 %" type="number" min="0" max="100" step="1" id="prob-${q.id}" placeholder="0–100" style="width:112px">% ${btn('lock',q.id,'锁定概率','dark')}</div><small>保存后不能改写。</small>`}</div>`}).join('')}</div>`+backtest()}
let pair=0,trial='stress',count=8,liveRows=null,liveText='',pending=false,err='',resultType='';
function quality(){let q=L.triage;if(!q)return '';return `<details class="card"><summary>动态库的另一组测试　·　七个专题的前三名，有多少偏题？</summary><p>${dt(q.stamp)} 快照，七个问题共 21 个排名位置。按标题初筛，${sum(q.items,x=>x.grade===0)} 个偏题，${sum(q.items,x=>x.grade===1)} 个可作背景，${sum(q.items,x=>x.grade===2)} 个值得优先核查。这里考察开放检索，不能与已知目标的 12 题合并。</p><p class="meta">判断只看标题有没有明确指向研究对象和测量方法。缺乏直接证据时可作背景或暂放，尚未做独立双人标注。保留原始名次便于复查。</p><div class="scroll"><table><tr><th>专题</th><th>原名次</th><th>来源 / 初筛依据</th></tr>${q.items.map(v=>`<tr><td><a href="#topic/${v.topic}">${byid(L.topics,v.topic).name}</a></td><td>${v.rank}</td><td>${link(v.url,v.title)}${triage(byid(L.topics,v.topic),v)}</td></tr>`).join('')}</table></div></details>`}
let lookupTicket=0,requestCtrl=null;function abortLookup(){lookupTicket++;requestCtrl?.abort();requestCtrl=null;pending=false;err=''}
function search(){const q=B[trial][pair],gold=byid(B.rows,q.gold),stat=B.stress_stats
main.innerHTML=head('05　/　BGE · CPU','删掉线索后，还能找回同一份材料吗？',`${e(B.model)}　·　${B.stats.dimension} 维　·　全量余弦相似度　·　每题 ${B.rows.length} 条固定候选`)+stats([[B.stats.hit1+'/'+B.stats.n,'明确线索 · 首位命中'],[stat.hit1+'/'+stat.n,'低线索 · 首位命中'],[stat.hit5+'/'+stat.n,'低线索 · 前五命中'],[stat.mrr.toFixed(3),'低线索 · 平均倒数排名']])+`<div class="card"><h3>用自己的问题检索</h3>
${live?`<form id="ask" class="row"><select id="pool" aria-label="检索范围"><option value="latest">含新快照 · ${B.rows.length+D.items.length+L.refs.length} 条</option><option value="front">固定评测 · ${B.rows.length} 条</option></select><input type="search" id="query" maxlength="500" placeholder="例如，买卡和租卡的成本如何比较？" aria-label="自定义问题" required value="${e(liveText)}"><button class="dark" ${pending?'disabled':''}>${pending?'全量计算中…':'开始检索'}</button></form><small>只请求本机。第一次可能需要数分钟。扩展库保留不同来源和重复网址，不与下方评测混算。</small>${err?`<p class="status">${e(err)}</p>`:''}`:`<p class="medium">在文件夹双击 <b>启动跨库检索.cmd</b>，可对固定库或扩展库 ${num(B.rows.length+D.items.length+L.refs.length)} 条逐一打分。首次编码需等待几分钟。${local('BGE检索说明.md','配置说明')}</p>`}
<details><summary>范围与局限</summary><p>${Object.entries(B.stats.counts).map(([k,v])=>k+' '+v).join('　')}。扩展库另加 ${D.items.length} 条快照与 ${L.refs.length} 份专题材料。13 刊全部题录和未精读 X 线索池另存。</p><p>${e(B.method)} ${e(B.stress_method)} ${e(B.dates)} 题组与素材有重叠，分数不能外推到任意搜索。${local('radar/front_bge.json','题目与全量分数')}</p></details></div>
<p class="card"><a href="#analysis/bge">查看扩库实验，逐题比较指定目标的名次与新首位 →</a></p>${quality()}<div class="split" style="grid-template-columns:var(--searchcols, minmax(0,1fr) minmax(0,2fr))"><aside id="pairlist"><h3>成对测试　<small>原题 → 改写排名</small></h3>${B.queries.map((r,i)=>`<button class="pick ${pair===i&&!liveRows?'on':''}" data-a="pair" data-k="${i}"><span>${e(r.text)}</span><b class="${B.stress[i].rank>1?'neg':'ok'}" style="white-space:nowrap">${r.rank} → ${B.stress[i].rank}</b></button>`).join('')}</aside>
<section class="card"><div class="opts" style="margin-top:0">${btn('trial','queries','原题',trial==='queries'&&!liveRows?'on':'')}${btn('trial','stress','低线索改写',trial==='stress'&&!liveRows?'on':'')}</div>${liveRows?`<h3>${e(liveText)}</h3><small>共 ${liveRows.length} 条，按相似度降序。</small>`:`<h3>${e(q.text)}</h3><div class="tip"><b>原目标排第 ${q.rank}</b>　${link(gold.url,gold.title)} ${q.rank>8?btn('gold',q.rank,'跳到目标','small'):''}</div>`}
<div class="spread"><span class="meta">显示全库名次，相似度不代表可信度。</span><select aria-label="限定候选类型" id="rt"><option value="">所有材料</option>${[...new Set((liveRows||B.rows).map(x=>x.type))].map(k=>`<option ${resultType===k?'selected':''}>${e(k)}</option>`).join('')}</select></div><div id="view"></div></section></div>`
$('#rt').onchange=ev=>{resultType=ev.target.value;count=8;results()};results()
if(live){$('#pool').value=window.poolChoice||'latest';$('#ask').onsubmit=async ev=>{ev.preventDefault();let t=$('#query').value.trim();if(!t||pending)return;const token=++lookupTicket;requestCtrl=new AbortController();pending=true;count=8;resultType='';liveText=t;window.poolChoice=$('#pool').value;err='';liveRows=null;search();try{let req=await fetch('ask',{signal:requestCtrl.signal,method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({pool:window.poolChoice,query:t})}),res=await req.json();if(token!==lookupTicket)return;if(!req.ok||!res.rows)throw Error(res.error||'读取失败');liveRows=res.rows;resultType='';count=10}catch(x){if(token!==lookupTicket)return;err='未完成。请检查本机服务和模型缓存。'+x.message}finally{if(token===lookupTicket){requestCtrl=null;pending=false;if(route()[0]==='search')search()}}}}}
function results(){let q=B[trial][pair],a=(liveRows||B.rows.map((r,i)=>({...r,score:q.scores[i]})).sort((a,b)=>b.score-a.score).map((r,i)=>({...r,rank:i+1}))).filter(r=>!resultType||r.type===resultType)
$('#view').innerHTML=a.slice(0,count).map(r=>`<div class="entry" id="rank${r.rank}"><div class="spread"><div><b>#${r.rank}</b>　${tag(r.type,'tag')} ${!liveRows&&q.gold===r.id?tag('原目标'):''} <span class="meta">${e(r.date)}</span></div><b class="score">${r.score.toFixed(4)}</b></div>${link(r.url,r.title,'title')}<details><summary class="meta">查看候选文本</summary><p>${e(r.text)}</p></details></div>`).join('')+(a.length>count?btn('rm','','再看 20 条','full'):'')}



const resources=[
['情报与交流',[['AI情报工作台.html','情报工作台','追踪仓库、发版与信号变化'],['AI交流Benchmark.html','交流 Benchmark','人物、对话与技术观点'],['AI研究者与团队-关注清单和关系图.html','人物关系图','区分直接交流与共同话题'],['访谈视频总索引.csv','视频总索引',Object.keys(D.videos).length+' 条精选视频，附观看入口']]],
['研究与数据',[['AI论文与思想追踪.html','论文与思想追踪',num(D.journals)+' 条题录 · 13 刊'],['AI金融访谈研究台.html','AI × 金融','访谈、论文、财报与季度对读'],['BGE全量检索.html','BGE 年度评测','按时点重放财报问题'],['金融论文与报告.csv','金融论文与报告','独立研究资料表']]],
['表达与发布',[ [xbook,'X 热帖 Benchmark','72 条计数快照 · 36 条精读'],['观点帖工作室/观点帖模板.html','观点帖工作室','撰写个人观点，导出图片'],['访谈原话长图.html','双语访谈长图','34 段原话与原片入口'],['抖音思考短片/录音与寄语Benchmark.html','录音与寄语','手动录音、试音与字幕']]]]
function sources(){let stat=[...D.stats,...xstat.map(v=>({...v,source:v.label+' '+v.day,group:'X 索引'})),...xfailed.map(x=>({source:'@'+x.handle+' · '+x.id,url:x.url,error:x.error,count:null,group:'X 计数'})),...D.pstats.map(([source,count,error])=>({source,count,error,group:'节目目录'}))].sort((a,b)=>!!b.error-!!a.error)
main.innerHTML=head('06　/　来源与更新','资料库与采集状态',`双击 <b>更新情报.cmd</b> 手动更新，结束后打开总览。仅检查本地文件时用 <b>离线自检.cmd</b>。${local('项目说明.md','项目说明')}`)+
`<section class="triple block">${resources.map(([name,rows])=>`<div class="card"><h3>${name}</h3>${rows.map(([path,label,note])=>`<div class="entry">${local(path,label,'title')}<span class="meta">${e(note)}</span></div>`).join('')}</div>`).join('')}</section>
<section class="card block"><h2>这次更新了什么</h2><p>${local('AI数据分析报告.md','完整分析报告')}　<a href="#analysis/feed">各来源新增贡献 →</a>　<a href="#analysis">四公司财报分析 →</a>　<a href="#analysis/ideas">访谈预测力 →</a>　${local('热点选题/热点选题台.html','30 期选题台')}　${local("热点选题/喜剧版/喜剧选题台.html","喜剧选题台")}</p><div class="scroll"><table><tr><th>模块</th><th>快照或覆盖</th><th>更新方式</th></tr>${[
['情报、交流榜、总览、简报',dt(D.stamp)+' 北京时间','同次生成，逐一校验。节目目录留存 '+num(D.programs)+' 条。'],
['X 近期观察',dt(P.stamp)+' UTC','同次尝试。滚动保留 45 天新线索及原始 72 条。失败保留已有快照。'],
['X 精读、视频、访谈原话、图卡','首版截至 2026-12-22','编辑摘录，独立维护。采集不会改写精选内容。'],
['研究专题与判断标准',L.edition,'本期 '+L.refs.length+' 份材料，含公告、预印本、团队报告和模型文档。复核日由编辑设定。'],
['期刊论文','2022–2026 · 独立快照','题录单独采集。相关预印本不计作正式发表。'],
['公司季度面板','2022 Q1 – 2026 Q3','76 行，按自然季度。财报专题可含更新披露。'],
['专题语义匹配',D.matches.length?dt(D.stamp):'未计算','重算专题匹配.cmd · 对存档逐条打分，快照变化时隐藏旧结果。'],
['BGE 固定题组','2026-12-23','固定版单独重算。扩展检索启动时加载本地快照。'],
['个人手记','本机浏览器','手动导出，不同步社交账号，不设定时任务。']].map(row=>'<tr>'+row.map(s=>'<td>'+e(s)+'</td>').join('')+'</tr>').join('')}</table></div></section>
<section class="card"><div class="spread"><h2>来源明细</h2><span class="meta">${D.stats.length} 路主源 · ${xstat.length} 个 X 索引页 · ${D.pstats.length} 份节目目录${xfailed.length?' · '+xfailed.length+' 条计数失败':''}</span></div>
<p class="meta">按异常优先显示。单路条目数未跨来源去重，目录与信息流有重叠。计数成功不等于内容已核验。</p>${P.warning?`<p class="status">${e(P.warning)}</p>`:''}
${stat.filter(v=>v.error).map(v=>`<p class="status">${v.url?link(v.url,v.source):e(v.source)}　${e(v.error)}</p>`).join('')||(P.warning?'':'<p class="tip">未记录来源异常。</p>')}
<details><summary>全部采集来源</summary><div class="scroll"><table><tr><th>类型</th><th>来源</th><th>条数</th><th>状态</th></tr>${stat.map(v=>`<tr><td>${e(v.group)}</td><td>${v.url?link(v.url,v.source):e(v.source)}</td><td>${num(v.count)}</td><td>${e(v.error||'无报错')}</td></tr>`).join('')}</table></div></details>
<details><summary>近几轮主源更新</summary><div class="scroll"><table><tr><th>北京时间</th><th>当轮</th><th>新增</th><th>变更含补充来源</th><th>异常</th></tr>${[...D.runs].reverse().slice(0,16).map(v=>`<tr><td>${dt(v.stamp)}</td><td>${v.count}</td><td>${v.added}</td><td>${v.changed}</td><td>${v.fail}</td></tr>`).join('')}</table></div></details>
<p class="meta block">${local('本轮更新简报.md','本轮简报')}　${local('radar/front_library.json','专题材料与预测题')}　${local('radar/front_bge.json','两组全量成绩')}　${local('AI期刊论文数据.csv','期刊题录')}</p></section>`}
function draw(reset=true){let [t,k,pos]=route();if(t!=="search"&&pending)abortLookup();if(!Object.hasOwn(tabs,t))t='home'
$('nav').innerHTML=Object.entries(tabs).map(([key,v])=>`<a href="#${key}" class="${key===t?'on':''}">${v}</a>`).join('');caption()
;({home,pulse,topic,verify,search,sources,analysis})[t](k)
$('footer').innerHTML=`<div class="spread"><span>Nexus　·　本地研究手记　/　${D.stamp.slice(0,10)}　/　手动更新</span><a href="#sources">资料、时间与覆盖范围 →</a></div>`
if(reset){window.scrollTo(0,0);let anchor=t==='topic'?pos:t==='verify'?k:null;if(anchor)document.getElementById(anchor)?.scrollIntoView({block:'start'})}}
$('#backup').onclick=book
document.addEventListener('click',async ev=>{let el=ev.target.closest('[data-a]');if(!el)return;let {a,k}=el.dataset
analysisEvent(a,k)
switch(a){
case 'filter':filter=k;take=12;feed();break
case 'more':take+=20;feed();break
case 'read':if(mem.done[k])delete mem.done[k];else mem.done[k]=true;persist();feed();break
case 'star':{let i=keyed(k);if(mem.stars[k])delete mem.stars[k];else if(i)mem.stars[k]={title:i.title||xnotes(i.id)?.title||'@'+i.handle,url:i.url,at:new Date().toISOString()};persist();if($('dialog').open)book();document.querySelectorAll('main [data-a=star]').forEach(v=>{if(v.dataset.k===k)v.outerHTML=star(k)});break}
case 'import':$('#up').click();break
case 'export':down('Nexus-手记-'+utc()+'.json',JSON.stringify(mem,null,2));break
case 'paper':down('阅读手记-'+utc()+'.md','# 阅读手记\n\n'+Object.values(mem.stars).map(x=>x.title+'\n\n'+x.url).join('\n\n')+'\n\n'+Object.entries(mem.notes).map(([k,v])=>'## '+byid(L.topics,k).title+'\n\n'+v).join('\n\n')+'\n\n'+Object.entries(mem.log).map(([k,v])=>byid(L.questions,k).title+'　'+v.p+'%　'+v.at+'　'+(v.y==null?'待复核':v.y+' '+v.reason+' '+v.url)).join('\n\n'));break
case 'xfilter':xfilter=k;xtake=15;drawX();break
case 'xm':xtake+=20;drawX();break
case 'save':mem.notes[k]=$('#note').value;persist();if(ok){delete drafts[k];$('#unsaved').textContent='已保存。'}toast(ok?'手记已保存在本机':'请导出备份');break
case 'copy':try{await navigator.clipboard.writeText($('#note').value);toast('已复制文案')}catch{$('#note').select();toast('已选中文案，按 Ctrl+C 复制')}break
case 'doc':{const t=byid(L.topics,k),r=t.refs.map(ref);down(t.name+'.md','# '+t.title+'\n\n'+$('#note').value+'\n\n## 参考材料\n\n'+[...r.map(x=>x.title+'\n\n'+x.url),...L.currentVideos.filter(v=>v.topic===t.id).map(v=>v.title+'\n\n'+v.url),...t.video.map(x=>D.videos[x].title+'\n\n'+D.videos[x].url),...[...new Set(r.flatMap(x=>x.links))].map(id=>byid(X,id)?.url)].join('\n\n'));break}
case 'pair':case 'trial':abortLookup();if(a==='pair')pair=Number(k);else trial=k;liveRows=null;count=8;resultType='';search();if(innerWidth<881)$('#rt').closest('section').scrollIntoView();break
case 'rm':count+=20;results();break
case 'gold':count=Number(k);resultType='';$('#rt').value='';results();$('#rank'+k)?.scrollIntoView({block:'center'});break
case 'lock':{let p=$('#prob-'+k).valueAsNumber;if(!Number.isInteger(p)||p<0||p>100)return toast('请输入 0 到 100 之间的整数');if(utc()>=lock||mem.log[k]){verify();return toast('已截止或已登记')};mem.log[k]={p,at:new Date().toISOString()};persist();verify();break}
case 'resolve':openSheet(`<h3>${e(byid(L.questions,k).title)}</h3><p>${e(byid(L.questions,k).rule)}</p><div class="opts"><select id="result"><option value="?">未决</option><option value="1">是</option><option value="0">否</option></select><input style="width:100%" id="source" type="url" placeholder="https:// 原始披露或查询入口"><textarea id="reason" placeholder="写明数据、期间及判定理由"></textarea>${btn('close',k,'保存复核结果','dark')}</div><small>是或否一经保存无法修改，未决可补证。</small><p id="reasonerror" class="neg"></p>`);break
case 'close':{let m=mem.log[k],q=byid(L.questions,k),y=$('#result').value,url=$('#source').value.trim(),reason=$('#reason').value.trim();if(!safe(url)||!reason||!$('#source').checkValidity())return $('#reasonerror').textContent='请填写 HTTPS 来源和理由。';if(m&&![0,1].includes(m.y)&&utc()>=q.due){Object.assign(m,{y:y==='?'?'?':Number(y),url,reason,closed:new Date().toISOString()});persist();$('dialog').close();verify()}break}
}})
/*ANALYSIS*/
window.onhashchange=()=>draw();draw()

