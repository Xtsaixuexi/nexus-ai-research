// A single offline interview viewer used both in the map and in the workbench.
function mountRecent(target,data,init={}){
 const root=target.attachShadow({mode:'open'}),items=data.entries,people=data.names
 const safe=s=>String(s??'').replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;')
 const who=t=>[...t.hosts,...t.guests],names=a=>a.map(n=>people[n]).join('、')
 const link=(url,title)=>`<a href="${safe(url)}" target="_blank" rel="noopener noreferrer">${safe(title)} ↗</a>`
 const source=(u,backup=false)=>u.includes('youtu')?'YouTube':u.includes('podcasts.apple')?'音频节目':u.includes('bilibili')?'哔哩哔哩':u.endsWith('/twimlai/')?'主持人资料':backup?'补充来源':'原始页面'
 const recent=items.filter(t=>t.date>='2026-09-23'),total=recent.length
 const docs=Object.fromEntries([...items.map(t=>[t.id,{title:t.show+' · '+names(t.guests),date:t.date,url:t.url,verb:t.kind,what:t.what,ep:true}]),...data.facts.map(([id,date,a,b,verb,what,url,title])=>[id,{title,date,url,verb,what}])])
 const press=(label,op,v,on=false,cls='')=>`<button class="${cls}" data-op="${op}" data-key="${safe(v)}" aria-pressed="${on}">${safe(label)}</button>`
 const peopleLinks=ids=>ids.map(k=>press(people[k],'person',k,false,'person')).join('')
 let group=0,range='90',focused='',more='',topic='',keyword='',peek=''
 const go=id=>root.getElementById(id)
 const css=`
 :host{display:block;color:#173732;font:14px/1.65 "Segoe UI","Microsoft YaHei",sans-serif;--line:#dbe6df;--teal:#006454;overflow-wrap:anywhere}
 *{box-sizing:border-box}h1,h2,h3,p{margin:0}h1{font-size:clamp(23px,2.5vw,31px);line-height:1.25;letter-spacing:-.5px}h2{font-size:21px;line-height:1.45}h3{font-size:17px;line-height:1.45}small,.muted{color:#5d756e;font-size:12px}button,a,input,select{font:inherit}button,a{cursor:pointer;transition:.15s}button{color:#20483f;border:1px solid var(--line);background:#fff;padding:6px 11px;border-radius:8px;font-size:13px;line-height:1.55}button[aria-pressed=true],button:hover{background:var(--teal);border-color:var(--teal);color:white}a{color:var(--teal);font-weight:600;text-decoration:none}a:hover{text-decoration:underline}button:focus-visible,a:focus-visible{outline:3px solid #e3ab54;outline-offset:2px}input,select{padding:8px 12px;color:inherit;border-radius:8px;border:1px solid #cfdfd8;background:white;min-width:0}
 .row,.split,.nav,.tools,.links{display:flex;align-items:center;gap:8px;flex-wrap:wrap}.split{justify-content:space-between}.nav{margin:15px 0 10px}.top{padding:18px 0 0}.tag{font-size:12px;color:var(--teal);border-radius:6px;background:#e3f5ed;padding:3px 8px;display:inline-block}.sub{font-size:13px;color:#698078;margin-top:7px}
 .hero{display:grid;grid-template-columns:1.2fr 1fr;background:#103e37;border-radius:16px;overflow:hidden;color:#f3fff9;border:1px solid #124b40}.story,.proof{padding:24px;min-width:0}.story{background-image:radial-gradient(#d5f8e819 1px,transparent 1px);background-size:18px 18px}.proof{background:#0b312d}.hero small{color:#a8d8c6}.hero h2{margin:8px 0 11px}.story p{color:#effbf5;font-size:14px}.proof a{color:#96e6c2}.proof .doc{font-size:13px;display:block;padding:7px 0;border-bottom:1px solid #ffffff20}.proof .doc span{color:#bbd5cc;display:inline-block;margin-right:10px;font:12px Consolas,monospace}.deep{margin-top:13px;color:#c0dfd4;font-size:13px}.deep b{color:#ffca89}.chain{display:flex;align-items:stretch;justify-content:center;gap:0;margin:20px 0 15px}.chain>*{min-width:0;align-content:center;text-align:center;line-height:1.35}.dot{border-radius:9px;background:#e4f9ed;font-weight:700;color:#0b453a;padding:10px 5px;flex:1 1 74px;font-size:13px}.chain a{color:#ffd397;flex:0 1 82px;padding:2px 3px;font-size:11px;display:flex;flex-direction:column;justify-content:center}.chain a:after{content:"";height:1px;background:#94c9b7;display:block;margin:5px -3px 0}.proof .jump{background:#c9f7dc;border:0;color:#103e37;padding:5px 11px;margin-top:11px}
 .tools{margin:15px 0 9px;gap:8px}.tools input{flex:1 1 240px}.tools select{max-width:100%}.tools button{padding:9px 12px}.list{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:13px;margin:12px 0}.card,.single,.empty{padding:21px;background:white;border:1px solid var(--line);border-radius:13px;min-width:0;display:flex;flex-direction:column;gap:11px}.single{border-color:#74af99;background:#f1fdf6;margin-top:12px;scroll-margin:110px}.card .links{margin-top:auto}.card p,.single p{color:#37554f;line-height:1.8}.card h3,.single h3{font-size:18px}.card .row,.single .row{gap:5px}
 .person{padding:2px 6px;font-size:12px;border:none;color:#126953;background:#e9f5ef}.cue{font-size:12px;color:#607870}.idea{padding:12px;background:#f5f7f4;color:#455a52;border-radius:9px;font-size:13px}.links{font-size:13px;gap:16px}.links button{margin-left:auto}.num{font-weight:600;color:#315e54;font-size:13px}.morebox{border-top:1px solid #d3e3dd;padding-top:8px}.morebox button{display:block;width:100%;background:transparent;border:0;text-align:left;color:#136a59;padding:7px 0}.morebox button:hover{text-decoration:underline}.empty{grid-column:1/-1;align-items:start}.tools,#result{scroll-margin:100px}.topic{color:#46685f;font-size:12px}.gridtop{margin-top:24px}.stamp{font:13px Consolas,monospace;color:#246456}
 @media(max-width:870px){.hero,.list{grid-template-columns:1fr}.story,.proof{padding:18px}.card,.single{padding:16px}.chain{margin-top:14px}.tools input{flex-basis:100%}.tools select{flex:1 1 105px}.nav{gap:6px}.nav button{padding:5px 8px}.tools button{padding:7px}.hero h2{font-size:19px}}
 @media(max-width:490px){.top{padding-top:12px}.story,.proof{padding:15px}.card h3{font-size:17px}.chain a{font-size:10px;flex:0 1 38px}.chain .dot{font-size:11px;flex-basis:57px;padding:7px 2px}.proof .doc{font-size:12px}.story p{font-size:13px}.stamp{font-size:12px}.links{gap:12px}.gridtop{margin-top:20px}}
 `
 root.innerHTML=`<style>${css}</style><div class="top"><div class="split"><h1>近期访谈与人物连接</h1><span class="tag">近 90 天　${total} 期　·　截至 2026.12.21</span></div>
 <p class="sub">优先看新对话。关系专题保留较早的原始证据，日期筛选只影响下方的节目。点击人物可以跨节目追访。</p></div>
 <div class="nav" id="storyNav"></div><div id="hero"></div>
 <div class="split gridtop"><h2>节目时间线</h2><div class="row" id="windows"></div></div>
 <div class="tools" id="tools"><input type="search" aria-label="检索节目" id="query" placeholder="搜嘉宾、节目、问题或公司"><select id="topic" aria-label="按主题"><option value="">全部主题</option>${[...new Set(items.map(t=>t.topic))].map(s=>`<option>${safe(s)}</option>`).join('')}</select><select id="person" aria-label="按人物"><option value="">所有人物</option>${[...new Set(items.flatMap(who))].sort((a,b)=>people[a].localeCompare(people[b],'zh')).map(p=>`<option value="${p}">${safe(people[p])}</option>`).join('')}</select>${press('重置','clear','')}</div>
 <div id="result" role="status"></div><div id="list" class="list"></div>
 <p class="muted">按各期注明的节目页或视频公布日期排序，非录音日期。文字专访列署名作者，多人节目只连接列明的主持与嘉宾。资料依据节目说明、章节、文字稿或书面问答，未逐段听写。未列出的节目和私人关系不作推断。专题由人工整理，日常手动采集不会自动添加人物连线。</p>`
 function drawStory(){
  go('storyNav').innerHTML=data.groups.map((s,k)=>press(s[0],'story',k,k===group)).join('')
  const [name,title,seq,note,ask,refs]=data.groups[group],route=seq.split(' ')
  const bars=route.map((key,i)=>i%2?`<a href="${safe(docs[key].url)}" title="${safe(docs[key].what)}" target="_blank" rel="noopener noreferrer">${safe(docs[key].verb)}</a>`:`<span class="dot">${safe(people[key])}</span>`).join('')
  const keys=[...new Set([...route.filter((_,i)=>i%2),...refs.split(' ')])].sort((a,b)=>docs[b].date.localeCompare(docs[a].date))
  go('hero').innerHTML=`<div class="hero"><div class="story"><small>人物线索　/　0${group+1}</small><h2>${safe(title)}</h2><div class="chain">${bars}</div><p>${safe(note)}</p><div class="deep"><b>可以深挖　</b>${safe(ask)}</div></div><div class="proof"><small>点击查看原始依据　·　含背景材料</small>${keys.map(k=>{const d=docs[k];return `<a class="doc" href="${safe(d.url)}" target="_blank" rel="noopener noreferrer"><span>${d.date}</span>${safe(d.title)} ↗</a>`}).join('')}${press('筛选相关访谈 ↓','bundle',group,false,'jump')} ${init.trace?press('探索端点 →','trace',group,false,'jump'):''}</div></div>`
 }
 const norm=s=>s.toLowerCase().normalize('NFKC')
 function drawList(){
  go('windows').innerHTML=[['30','近 30 天'],['90','近 90 天'],['all','全部年份'],...['2026','2025','2024','2023','2022'].map(y=>[y,y])].map(([k,t])=>press(t,'range',k,k===range)).join('')
  let after=range==='90'?'2026-09-23':range==='30'?'2026-11-22':''
  const bundle=peek?data.groups[+peek][5].split(' '):null
  const show=items.filter(t=>t.date>=after&&(range.length!==4||t.date.startsWith(range))&&(!bundle||bundle.includes(t.id))&&(!topic||t.topic===topic)&&(!focused||who(t).includes(focused))&&norm([t.show,t.date,names(who(t)),t.guests.includes('smola')?'Boson AI Smola':'',t.guests.includes('kp')?'Karpathy Andrej':t.guests.includes('mark')?'扎克伯格 Meta':t.guests.includes('wang')?'王 Alexandr Wang Meta':t.guests.includes('yann')?'杨立昆 LeCun AMI Labs':'',t.q,t.what,t.ask,t.topic,t.cue,t.guests.includes('mu')?'mu li':'' ].join(' ')).includes(norm(keyword.trim())))
  go('result').innerHTML=`<div class="split"><span class="num">${show.length} 期　·　${new Set(show.flatMap(who)).size} 人　·　${new Set(show.map(t=>t.show)).size} 个节目或来源</span><small>${peek?safe('专题 · '+data.groups[+peek][0])+'　':''}${after?after+' 至 2026-12-21':range.length===4?range+' 年':'2022 至 2026 年'}　按公布日</small></div>`
  go('list').innerHTML=show.map(t=>{
   const rel=items.filter(x=>x.id!==t.id&&who(t).some(n=>who(x).includes(n)))
   const near=rel.sort((x,y)=>Number(y.guests.some(n=>t.guests.includes(n)))-Number(x.guests.some(n=>t.guests.includes(n))))
   return `<article class="card" id="e-${t.id}"><div class="split"><span class="stamp">${t.date}　${safe(t.show)}</span><span class="topic">${safe(t.topic)} · ${safe(t.kind)}</span></div>
   <h3>${safe(t.q)}</h3><div class="row">${t.hosts.length?peopleLinks(t.hosts)+'<small>'+(t.kind==='文字专访'?'署名专访':'访谈')+'</small>':'<small>受访</small>'}${peopleLinks(t.guests)}</div>
   <p>${safe(t.what)}</p><div class="idea"><b>追问　</b>${safe(t.ask)}</div><div class="cue">${safe(t.cue)}</div><div class="links">${link(t.url,source(t.url))}${t.alt?link(t.alt,t.id==='neel'?'回顾节目':source(t.alt,true)):''}${near.length?press('关联 '+near.length+' 期','more',t.id,more===t.id):''}</div>
   ${more===t.id?`<div class="morebox"><small>按同一主持人或嘉宾查找，含窗口外节目</small>${near.map(z=>press(z.date+' · '+names(who(z).filter(k=>who(t).includes(k)))+'　'+z.q,'select',z.id)).join('')}</div>`:''}</article>`
  }).join('')||`<div class="empty">当前范围内没有匹配节目。可调整时间、主题或姓名。李沐的近期公开材料另见上方「李沐与 Boson」。${press('查全部年份','resetAll','')}</div>`
 }
 function clear(){
  go('person').value=go('topic').value=go('query').value=focused=topic=keyword=peek=more=''
  range='90'
 }
 function select(k){
  clear();range='all';drawList()
  let a=go('e-'+k);if(a){a.className='single';a.scrollIntoView({block:'center'})}
 }
 go('query').oninput=e=>{keyword=e.target.value;peek='';drawList()}
 go('person').onchange=e=>{focused=e.target.value;peek='';drawList()}
 go('topic').onchange=e=>{topic=e.target.value;peek='';drawList()}
 root.addEventListener('click',e=>{
  const b=e.target.closest('button');if(!b)return
  const {op,key}=b.dataset
  if(op==='story'){group=+key;drawStory();if(peek){clear();drawList()}return}
  if(op==='select'){select(key);return}
  if(op==='trace'){const nodes=data.groups[group][2].split(' ');init.trace(nodes[0],nodes.at(-1));return}
  if(op==='clear')clear()
  if(op==='resetAll'){clear();range='all'}
  if(op==='person'){clear();range='all';go('person').value=focused=key}
  if(op==='bundle'){clear();range='all';peek=key}
  if(op==='range'){range=key;peek=''}
  if(op==='more')more=more===key?'':key
  drawList()
  if(['person','bundle'].includes(op))go('tools').scrollIntoView({block:'start'})
 })
 drawStory();drawList()
 if(init.id)select(init.id)
 return {select}
}
