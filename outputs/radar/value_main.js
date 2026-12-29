const $=id=>document.getElementById(id),D=JSON.parse($('payload').textContent);
function e(v){return String(v??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]))}
const btn=(text,a,id='',cls='')=>`<button class="${cls}" data-act="${a}" data-id="${e(id)}">${e(text)}</button>`;
const safeLink=u=>{try{let x=new URL(u);return x.protocol==='https:'&&!x.username&&!x.password&&!/[<>\s"\\]/.test(u)}catch{return false}};
const ext=(url,t)=>safeLink(url)?`<a href="${e(url)}" rel="noreferrer noopener" target="_blank">${e(t)} ↗</a>`:'';
const label=(s,g=false)=>`<span class="label${g?' gold':''}">${e(s)}</span>`;
const stamp=D.asof.slice(0,10),pref='nexus.interview.priority.v1',profiles=Object.keys(VB.presets),modes={annual:'跨年比较',video:'视频库',guests:'人物',talks:'单期对话',idea:'技术观点',feed:'新线索',mine:'我的跟踪'},tabs={casts:'节目候选',signals:'同题动态',events:'采集变化',xrows:'X 引用'},tiers=['跨期跟踪','集中出现','单期观察'];
let db={version:1,more:[],pins:[],logs:{}},profile=profiles[0],w=VB.presets[profile],days=90,mode=location.hash==='#video'?'video':location.hash==='#library'?'library':'annual',sel='',tab='casts',filter='全部',out,rows=[],cache,query='',showLogs=0;
const isBoard=()=>['guests','talks','hosts','idea'].includes(mode),num=n=>Number(n).toFixed(1),names=(t,k='guests')=>t[k].map(g=>out.names[g]).join('、');
function validate(x){
 const str=(s,m=2000)=>typeof s==='string'&&s.length<=m&&!!s.trim();
 if(x?.version!==1||!Array.isArray(x.more)||!Array.isArray(x.pins)||!x.logs||Array.isArray(x.logs)||typeof x.logs!=='object'||x.more.length>3000||!x.pins.every(k=>str(k,220)&&/^(guests|hosts|talks|idea):/.test(k)))throw Error('请选择本页导出的 JSON 备份。');
 let ids=new Set();
 for(let r of x.more){
 if(!/^u[0-9a-z]{8,40}$/.test(r.id)||ids.has(r.id)||!safeLink(r.url)||!str(r.url)||!['show','what','cue','ask','q'].every(k=>str(r[k]))||!Array.isArray(r.r)||!Object.hasOwn(D.ideas,r.r[0])||!/^[0-2]{5}$/.test(r.r[1])||typeof r.r[1]!=='string'||!str(r.r[2])||!str(r.r[3])||!Array.isArray(r.hosts)||!Array.isArray(r.guests)||!r.guests.length||![...r.hosts,...r.guests].every(k=>str(k,100))||!/^\d{4}-\d\d-\d\d$/.test(r.date)||!Number.isFinite(VB.day(r.date))||new Date(r.date).toISOString().slice(0,10)!==r.date)throw Error('自录节目的格式或来源异常。');
 ids.add(r.id);r.alt='';r.videos=[];
 const link=new URL(r.url);
 const id=link.hostname==='youtu.be'?link.pathname.slice(1):['www.youtube.com','m.youtube.com','youtube.com'].includes(link.hostname)?link.searchParams.get('v'):'';
 if(id&&/^[-a-zA-Z0-9_]{11}$/.test(id)){
   let url='https://www.youtube.com/watch?v='+id,sec=Number((link.searchParams.get('t')||'0').replace(/s$/,''));
   if(!Number.isInteger(sec)||sec<0||sec>86400)sec=0;
   r.videos.push({url,start:url+(sec?'&t='+sec+'s':''),sec,site:'YouTube'})
 }else if(link.hostname==='www.bilibili.com'&&/^\/video\/BV\w+\/?$/.test(link.pathname))r.videos.push({url:r.url,start:r.url,sec:0,site:'哔哩哔哩'});
 r.lang='自录';r.kind='手动核对';r.topic=D.ideas[r.r[0]][0]
 }
 for(let [k,v] of Object.entries(x.logs))if(!/^[a-z0-9_]+$/.test(k)||k==='__proto__'||!(Number.isInteger(v.mins)&&v.mins>0&&v.mins<=5000)||typeof v.good!=='boolean'||!str(v.note)||!str(v.day,32))throw Error('阅读记录格式错误');
 return x
}
let volatile=false;
try{let s=localStorage.getItem(pref);if(s)db=validate(JSON.parse(s))}catch{volatile=true}
function toast(s){$('msg').textContent=s;clearTimeout(toast.timer);toast.timer=setTimeout(()=>$('msg').textContent='',4000)}
function save(){try{localStorage.setItem(pref,JSON.stringify(db));volatile=false}catch{volatile=true}if(volatile)toast('浏览器无法持久保存，请点本地数据导出备份。')}
function calc(){out=VB.build(D,db.more,days,w,db.logs);cache=days?VB.build(D,db.more,0,w,db.logs):out}
const logText=g=>g.done?`回看 ${g.done} 期 · 有用 ${g.useful} 期 · ${g.mins} 分钟 · ${num(g.yield)} 期有用内容 / 小时`:'尚无回看记录';
const matches=s=>!query||VB.norm(s).includes(VB.norm(query));
const searchText=x=>[x.title,x.id,...(x.xs||[x]).flatMap(t=>[t.show,t.date,t.topic,t.what,t.q,t.r[2],D.ideas[t.topicID][0],names(t),names(t,'hosts'),...t.guests.map(k=>({mu:'Mu Li 李沐',smola:'Boson AI',wang:'Meta',mark:'Meta 扎克伯格',tianqi:'Tianqi Chen',yann:'LeCun 杨立昆 Meta',feifei:'李飞飞',jensen:'黄仁勋 NVIDIA',dario:'Anthropic',ilya:'OpenAI SSI',kp:'卡帕西 Andrej Karpathy',demis:'Google DeepMind',samalt:'奥特曼 OpenAI',tao:'陶哲轩',sutton:'萨顿',boris:'Anthropic Claude',katelyn:'Anthropic Claude'})[k]||'')])].join(' ');
function status(){
 $('nav').innerHTML=Object.entries(modes).map(([k,v])=>btn(v,'mode',k,(k===mode||k==='guests'&&mode==='hosts'||k==='feed'&&mode==='library')?'on':'')).join('');
 $('subtitle').textContent=`截至 ${stamp}　·　${isBoard()?yearName():'全部年份'}已评 ${(isBoard()?out:cache).talks.length} 期，${(isBoard()?out:cache).guests.length} 位嘉宾，${(isBoard()?out:cache).idea.length} 个方向　·　手动更新`;
 $('period').innerHTML=[90,30,0].map(n=>btn(n?'近 '+n+' 天':'全部年份','days',n,n===days?'on':'')).join('')+sw6('period','按年筛选',[['','选年份'],...yearList.map(k=>[k,k+' 年'])],days>1900?days:'');if(days>1900)$('period').lastChild.classList.add('active6');
 $('preset').innerHTML=[...profiles,...(profile==='自定义'?['自定义']:[])].map(s=>`<option ${profile===s?'selected':''}>${s}</option>`).join('');
 $('query').placeholder=mode==='feed'?'搜索标题或来源':mode==='mine'?'搜索我的记录':'人物、节目或观点';
 $('period').hidden=$('weights').hidden=$('preset').parentElement.hidden=!isBoard();
 document.querySelector('[data-act=export]').textContent=isBoard()?'导出当前榜单 ↓':'导出列表 ↓';
 $('stamp').textContent=`北京 ${D.asof.slice(0,16).replace('T',' ')}　·　${D.stats.length} 路来源，${D.stats.filter(x=>x.error).length} 路异常　·　${volatile?'临时会话，请导出备份':'关注与复盘仅保留在本浏览器'}`;
 if(['video','annual','library'].includes(mode))return banner6();
 let a=[],done=cache.reading(cache.talks);
 if(!isBoard()){
 let cards=mode==='feed'?[['casts','节目候选',D.casts.length+' 条入口','近 90 天 · 含已收录和待核节目'],['signals','同题动态',D.signals.length+' 条标题命中','近 7 个自然日 · 不自动加分'],['events','变化记录',events24().length+' 次观察','过去 24 小时 · 含补录及维护']]:[['0','我的跟踪',db.pins.length+' 项关注','按角色分开，跨年份保留'],['1','累计阅读',done.mins+' 分钟',done.done+' 期完成复盘'],['1','有用内容',done.useful+' 期',done.mins?num(done.yield)+' 期 / 小时':'先在单期对话记录一次复盘']];
 a=cards.map(([id,b,t,s])=>[mode==='feed'?'tab':'mine',id,b,t,s])
 }else{
 let role=mode==='hosts'?'hosts':'guests';
 for(let k of [role,'talks','idea']){
 let x=out[k].find(y=>!y.tier),b={hosts:'跨期优先 · 主持与采访',guests:'跨期优先 · 嘉宾',talks:'优先听这一期',idea:'优先验证 · 多位嘉宾'}[k];
 a.push(x?['goto',k+':'+x.id,b,k==='talks'?names(x)+' × '+x.show:x.title,k==='talks'?x.q:x.n+' 期 · '+x.shows+' 个节目 · 跨 '+x.span+' 天']:['days',0,b,'样本不足，查看全部年份','需要跨期证据'])
 }}
 $('hero').innerHTML='<div class="hero">'+a.map(([act,id,b,t,s])=>`<button data-act="${act}" data-id="${e(id)}"><b>${b}　↗</b><strong>${e(t)}</strong><small>${e(s)}</small></button>`).join('')+'</div>'
}
function split(left,right){$('main').innerHTML=`<div class="split"><div class="pane" id="list">${left}</div><aside class="pane detail" id="detail">${btn('↑ 返回列表','up','','onlySmall')}${right}</aside></div>`}
function empty(t,s,extra=''){return `<div class="empty"><h3>${e(t)}</h3><p>${e(s)}</p>${extra}</div>`}
function triplet(a){return '<div class="grid3">'+a.map(([v,l])=>`<div><b>${e(v)}</b><small>${e(l)}</small></div>`).join('')+'</div>'}
function pin(k){return btn(db.pins.includes(k)?'✓ 已关注':'＋ 关注','pin',k,'push')}
const section=(k,n)=>k==='idea'?['跨期 · 多位嘉宾','待扩样 · 来源或跨度有限'][n]:k==='talks'?'单期排序':tiers[n];
function board(){
 rows=out[mode].filter(x=>matches(searchText(x)));let people=['guests','hosts'].includes(mode);
 if(!rows.some(x=>x.id===sel))sel=rows[0]?.id||'';
 let titles={guests:'嘉宾跟踪榜',hosts:'主持与采访榜',idea:'技术观点榜',talks:'单期对话榜'};
 let notes={guests:'至少跨两个节目、间隔 14 天，才进入跨期组。分数衡量相关对话对你的用途。',hosts:'含署名采访作者。至少两期相隔 14 天。多人主持的同一期给每人记一次。',idea:'首组需跨节目、跨 14 天，且没有一位嘉宾覆盖所有样本。每期只记一个方向。',talks:'每期只计一次，同分并列，日期较新的排在前面。点评与待验证问题为编辑提炼。'};
 let left=`<div class="paneTop"><div class="row"><h2>${titles[mode]}</h2>${people?'<div class="row bar push">'+btn('嘉宾','mode','guests',mode==='guests'?'on':'')+btn('主持 / 采访','mode','hosts',mode==='hosts'?'on':'')+'</div>':btn('＋ 录入对话','new','','push')}</div><p>${notes[mode]}${query?' 搜索保留原榜名次。':''}</p></div>`;
 let prev=-1;
 for(const x of rows){
  if(x.tier!==prev){prev=x.tier;left+=`<div class="cap"><span>${section(mode,x.tier)}　${rows.filter(y=>y.tier===x.tier).length} ${people?'人':mode==='idea'?'项':'期'}</span><span>${mode==='talks'?'单期分':'校正分'} / 100</span></div>`}
  let caption=mode==='talks'?names(x)+' · '+x.show+' · '+x.date.slice(2):x.n+' 期 · 跨 '+x.span+' 天 · '+(mode==='idea'?x.shows+' 个节目':x.xs[0].show);
  left+=`<button class="rank ${sel===x.id?'sel':''}" data-act="select" data-id="${e(x.id)}"><span class="num">${String(x.rank).padStart(2,'0')}</span><span><strong>${e(x.title)}</strong>${db.pins.includes(mode+':'+x.id)?'　'+label('已关注'):''}${x.local?'　'+label('自录',true):''}<small>${e(caption)}</small>${x.log.done?'<small>'+e(logText(x.log))+'</small>':''}</span><span class="score">${num(x.s)}<span class="track"><i style="width:${x.s}%"></i></span></span></button>`;
 }
 if(!rows.length)left+=empty('当前范围没有匹配的记录',days?'切换到全部年份可以查看更早的访谈。':'试试其他名字，或录入已核对的新节目。',days?btn('查看全部年份','days',0):btn('清空搜索','clear'));
 let right=rows.length?detail(rows.find(x=>x.id===sel)):`<h2>先确认来源</h2><div class="box">${query.includes('李沐')?'李沐个人访谈的原视频发布于 2024 年 10 月。Boson 团队发布和合伙人访谈单独记录。':'节目发布日期决定样本窗口。没有节目时不会用标题、团队动态或转发补分。'}</div>${btn('查看节目候选','mode','feed')}`;
 split(left,right)
}
function detail(x){
 let topic=mode==='idea',single=mode==='talks',t=single?x:x.xs[0],j=topic?x.id:t.topicID;
 let h=`<div class="row">${label(single?t.kind:section(mode,x.tier),x.tier)}<small>${e(profile)}</small>${pin(mode+':'+x.id)}</div><h2>${e(x.title)}</h2>`;
 if(single||topic){
 const linked=single&&D.paperCases?.includes(t.id);
 h+=`<a href="AI论文与思想追踪.html#${linked?'talk='+encodeURIComponent(t.id):'topic='+encodeURIComponent(j)}">${linked?'核对论文、访谈和早期材料':'追踪这个方向的论文与访谈'} ↗</a>`;
 }
 if(single){
 h+=`<p>${e(t.date)} · ${e(t.show)} · ${num(x.s)} 分</p><div class="box teal"><b>${e(t.r[2])}</b><p>${e(t.what)}</p></div>`;
 for(let [k,v] of [['hosts','主持 / 采访'],['guests','嘉宾']])h+=`<div class="row dim"><small>${v}</small>${t[k].map(id=>btn(out.names[id],'goto',k+':'+id,'text')).join('')||'未列姓名'}</div>`;
 h+=`<div class="box"><strong>定位原话</strong><p>${cue6(t)}</p><div class="row gap">${player(t)}${t.videos?.length?(!/youtube\.com|youtu\.be|bilibili\.com/.test(t.url)?ext(t.url,'节目原文'):t.id==='neel'?ext(t.alt,'另一期回顾'):t.alt&&!/youtube\.com|youtu\.be|bilibili\.com/.test(t.alt)?ext(t.alt,'补充材料'):''):ext(t.url,'打开原始材料')+ext(t.alt,'第二入口')}</div></div><div class="row">${btn(db.logs[t.id]?'修改复盘':'记录阅读收获','log',t.id,'main')}${btn('追踪 · '+D.ideas[j][0],'goto','idea:'+j)}${t.local?btn('编辑自录','edit',t.id):''}</div>`;
 if(t.id==='li'||t.id==='tw1')h+=extra6({id:'tw1'});
 if(db.logs[t.id])h+=logCard(t);
 h+=`<h3>为什么给 ${num(t.s)} 分</h3>${VB.rules.map(([v],i)=>`<div class="line"><span>${v}</span><div class="track"><i style="width:${Number(t.r[1][i])*50}%"></i></div><b>${t.r[1][i]} / 2</b></div>`).join('')}<p>${e(t.r[3])}</p><div class="box gold"><b>下一步怎么验证</b><p>${e(t.ask)}</p></div>`;
 }else{
 h+=`<p>${x.first}　至　${x.date} · ${x.shows} 个节目</p>${triplet([[num(x.s),'校正分'],[num(x.raw),'单期均分'],[x.n+' 期','样本量']])}<p class="small">${x.n>=2?'保持窗口均分不变，每次去掉一期，校正分范围为 '+num(x.lo)+' 至 '+num(x.hi)+'。':'只收录了一期，无法判断持续性。'}</p>`;
 if(!topic)h+=`<div class="box teal"><b>先看这期 · ${e(t.show)}</b><p>${e(t.r[2])}</p>${btn(t.q+' →','goto','talks:'+t.id,'text')}</div>`;
 else{
 let [name,q,test,weak]=D.ideas[j];
 h+=`<div class="box teal"><b>${e(q)}</b><p>${e(test)}</p></div><div class="box gold"><b>什么结果会削弱判断</b><p>${e(weak)}</p></div><p><b>嘉宾集中度</b>　去掉出场最多的 ${e(out.names[x.main])}（${x.top}/${x.n} 期，含并列）后，还剩 ${x.n-x.top} 期。不同嘉宾仍可能来自相同团队。</p>`
 }
 if(x.log.done)h+=`<p class="gap">${e(logText(x.log))}</p>`;
 h+=`<h3>${topic?'从对话追到嘉宾':'相关对话及观点'}　<small>${x.n} 期</small></h3>`+x.xs.map(t=>`<div class="cite"><div class="row"><small>${t.date} · ${e(t.show)}</small><b class="push">${num(t.s)}</b></div>${btn(t.q,'goto','talks:'+t.id,'text')}<p>${e(t.r[2])}</p><small>${e(names(t,'hosts')||'未署名')} → ${e(names(t))}</small><div class="row">${player(t,true)||ext(t.url,'原文')}${btn((topic?'查看本期':D.ideas[t.topicID][0])+' →','goto',topic?'talks:'+t.id:'idea:'+t.topicID,'text')}</div></div>`).join('');
 h+=`<h3>评分是怎么来的</h3><p>窗口均分 ${num(out.prior)}，用两期均值校正小样本。评分属于整场内容，不能把同场观点归给每位参与者。</p>`
 }
 h+='<h3>换一个目标会怎样</h3><p class="small">每个目标单独计算，仅在同一组内排名。</p>'+profiles.map(p=>{let y=VB.build(D,db.more,days,VB.presets[p])[mode].find(y=>y.id===x.id);return `<div class="row dim">${btn(p,'profile',p,'text')}<small class="push">第 ${y.rank} / ${out[mode].filter(z=>z.tier===x.tier).length}</small><b>${num(y.s)}</b></div>`}).join('');
 if(single||topic){
 let refs=D.proof.filter(v=>v[0]===j).sort((a,b)=>b[1].localeCompare(a[1])),hits=D.signals.filter(x=>x.ids.includes(j));
 h+=`<h3>同题对照 · ${e(D.ideas[j][0])}</h3><p class="small">先后顺序不能证明影响关系。这些材料不参与打分。</p>`+refs.map(([k,d,v,y,n,u])=>`<div class="cite">${label(y)} <small>${d}${single?(d===t.date?' · 同日':d>t.date?' · 访谈后':' · 访谈前'):''}</small><div>${ext(u,v)}</div><p>${e(n)}</p></div>`).join('')+`<h3>近 7 日标题线索 · ${hits.length}</h3>${hits.slice(0,4).map(x=>`<div class="cite"><small>${e(x.source)} · ${x.date.slice(0,10)}</small><div>${ext(x.url,x.title)}</div></div>`).join('')}<p class="small">标题匹配可能重复或无关，不能当作验证结果。</p>${hits.length?btn('展开同题线索','signal',j):''}`
 }else h+=`<h3>继续追踪</h3><div class="row">${[...new Set(x.xs.map(e=>e.topicID))].map(j=>btn(D.ideas[j][0],'goto','idea:'+j)).join('')}${ext('https://www.youtube.com/results?search_query='+encodeURIComponent(x.title+' interview'),'YouTube')}${ext('https://x.com/search?f=live&q='+encodeURIComponent('"'+x.title+'"'),'X 公开搜索')}</div>`;
 return h
}
