const cats=['先拍这 12 条','全部','比喻与夸张','上班','读博','钱袋','写代码','日常','原话与仿写']
let cur=A.find(x=>x.no==='05'),tab=0,variant=false,style=0,page=0,useMyStyle=false,timer,filtered=[]
function flash(s){let t=$('#toast');t.textContent=s;t.hidden=false;clearTimeout(timer);timer=setTimeout(()=>t.hidden=true,2000)}
function shown(){return variant&&cur.remix?cur.remix:cur}
const post=()=>shown().setup+'\n\n'+shown().punch
function theme(v){return ({读博:2,钱袋:1,日常:0,写代码:1,上班:0})[v.lane]}
function drawCover(){
 draw(cur,style,page,$('#name').value,variant)
 $('#canvas').setAttribute('aria-label',page===1?shown().setup:page===2?shown().punch:post())
 $('#page').innerHTML=['整张','① 铺垫','② 反转'].map((x,i)=>`<button class="${page===i?'on':''}" data-page="${i}">${x}</button>`).join('')
 $('#style').innerHTML=['纯白','夜读','奶油'].map((x,i)=>`<button class="${style===i?'on':''}" data-theme="${i}">${x}</button>`).join('')
}
async function copy(s){
 try{await navigator.clipboard.writeText(s);flash('已复制')}catch{
  let t=document.createElement('textarea');t.value=s;document.body.append(t);t.select();let ok=document.execCommand('copy');if(ok){flash('已复制');t.remove()}else{flash('请按 Ctrl + C 复制所选文字');t.onblur=()=>t.remove()}
 }
}
function png(n){
 draw(cur,style,n,$('#name').value,variant)
 let a=document.createElement('a');a.download=cur.no+'-'+cur.title+(variant?'-改写':'')+(n?'-'+n:'')+'.png';a.href=canvas.toDataURL();a.click()
 drawCover()
}
function tabs(){
 $('#tabs').innerHTML=cats.map((c,i)=>`<button class="${tab===i?'on':''} ${i===8?'src':''}" data-tab="${i}">${c}${i===2?' 18':i===8?' 10 ↗':''}</button>`).join('')
 $('#desk').hidden=tab===8;$('#refs').hidden=tab!==8
 $('#note').textContent=tab===8?'原文与中文意译供对读，仿写是独立创作。视频按文字稿定位，未逐段试听。':'48 条虚构情景  ·  18 种改写  ·  先拍顺序只代表编辑偏好  ·  字幕按语速估算'
}
function list(scroll=false){
 let q=$('#search').value.trim().toLowerCase()
 filtered=A.filter(v=>(tab===1||tab===0&&v.pick||tab===2&&v.remix||v.lane===cats[tab])&&[v.no,v.lane,v.title,v.setup,v.punch,...v.voice,v.remix?.setup,v.remix?.punch,v.old].join(' ').toLowerCase().includes(q))
 if(!tab)filtered.sort((a,b)=>a.pick-b.pick)
 $('#amount').textContent=filtered.length+' / '+A.length
 $('#list').innerHTML=filtered.map(v=>`<button class="item ${cur===v?'active':''}" data-no="${v.no}"><small>${v.no}　${v.lane} · ${tab===2?'改写':Math.round(v.sec)+' 秒'}${v.remix&&tab!==2?'　＋另版':''}</small><b>${esc(v.title)}</b></button>`).join('')||'<button data-clear>没有匹配，搜索全部</button>'
 if(scroll){let e=$('.item.active'),b=$('#list');if(e){let x=e.getBoundingClientRect(),y=b.getBoundingClientRect();if(x.top<y.top||x.bottom>y.bottom)b.scrollTop+=x.top-y.top-20;if(x.left<y.left||x.right>y.right)b.scrollLeft+=x.left-y.left}}
}
function main(){
 let v=cur
 if(!useMyStyle)style=theme(cur)
 if(!portable)$('.back').href='../热点选题台.html'+(v.old?'#'+v.no:'')
 $('#main').innerHTML=`<div class="spread"><div class="top">${v.no}　/　${v.lane}　·　虚构短帖</div><div class="row"><button data-skip="-1" aria-label="上一条">←</button><button data-skip="1" aria-label="下一条">下一条 →</button></div></div><h1>${esc(v.title)}</h1>
 <div id="short">${esc(shown().setup)}<strong>${esc(shown().punch)}</strong></div>
 <div class="row buttonrow"><button class="primary" data-copy="post">复制短帖</button>${v.remix?`<button data-alt>${variant?'看情景版':'换个比喻 / 夸张版'}</button>`:''}<button data-hide>先藏住结尾</button></div>
 ${!variant&&v.alt?`<details><summary>另一种开场</summary><p>${esc(v.alt)}</p><button data-copy="open">复制开场</button></details>`:''}
 <div class="turn"><div class="spread"><h2>${variant?'改写版 ':'自己录　'}<small>约 ${Math.round(shown().sec)} 秒</small></h2>${variant?'':`<button data-copy="voice">复制口播</button>`}</div>
 ${variant?`<p class="hint">照上面的短帖念，在最后一句前停一拍。</p><div class="row" style="margin-top:14px"><a class="btn" download href="自录口播/${v.no}-改写.txt">短版 TXT ↓</a><a class="btn" download href="估时字幕/${v.no}-改写.srt">短版估时字幕 SRT ↓</a></div>`:`<div class="beats">${v.voice.map((t,i)=>`<div class="beat"><span>00:${String(Math.floor(v.beats[i])).padStart(2,'0')}</span><div>${esc(t)}</div></div>`).join('')}</div>
 <div class="hint"><b>试试这样演　</b>${esc(v.cue)}</div><div class="row" style="margin-top:15px"><a class="btn" download href="自录口播/${v.no}.txt">口播 TXT ↓</a><a class="btn" download href="估时字幕/${v.no}.srt">估时字幕 SRT ↓</a><small>录好后按音轨调时间</small></div>`}</div>
 ${v.old?`<details><summary>研究底稿　·　${esc(v.old)}</summary><p>${esc(v.fact)}</p><small>上面的对白是创作，具体数据和口径以底稿为准。</small>${portable?'':`<a href="../热点选题台.html#${v.no}">对照原选题 →</a>`}${v.sources.map(x=>`<a target="_blank" rel="noreferrer" href="${esc(x.url)}">${esc(x.title)} ↗</a>`).join('')}</details>`:''}`
 drawCover()
}
function show(v,alt=tab===2,mark=true){
 cur=v;variant=!!(alt&&v.remix);page=0
 if(mark)history.replaceState(null,'','#'+cur.no+(variant?'-alt':''))
 tabs();list(true);main()
}
function refs(){
 tab=8;tabs();$('.back').href='../热点选题台.html'
 $('#refs').innerHTML=`<div class="spread"><div><h1>听听他们怎么说</h1><p class="muted">7 条视频选段，3 则书面材料。上半段可查原文，下半段是虚构段子，别署嘉宾的名。</p></div><button data-tab="0">返回段子 →</button></div>`+Q.map((q,i)=>`<article class="box"><div class="spread"><h2>${esc(q.who)}</h2><small>${q.kind} · ${q.date}</small></div><p>${esc(q.context)}</p><div class="quote"><p>${esc(q.zh)}</p><em>${esc(q.original)}</em></div><p class="muted">${esc(q.locator)}</p><div class="row">${q.video?`<a href="${esc(q.video)}" class="btn" target="_blank" rel="noreferrer">${q.video.includes('&t=')?'定位到对谈':'看全场'} ↗</a>`:''}<a href="${esc(q.url)}" class="btn" target="_blank" rel="noreferrer">核对原文 ↗</a></div><div class="hint"><b>原创仿写　/　${esc(q.method)}</b><p>${esc(q.riff)}</p><button data-riff="${i}">只复制仿写</button></div></article>`).join('')
}

