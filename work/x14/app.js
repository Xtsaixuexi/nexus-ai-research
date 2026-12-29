const P=D.posts,Q=Object.keys(D.qs),all=Object.values(P).sort((a,b)=>a.index-b.index),n=x=>x.toLocaleString('en-US'),fmt=x=>x<10000?n(x):+(x/10000).toFixed(1)+'万';
const esc=t=>String(t??'').replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;');
const link=(url,t)=>url?'<a target="_blank" rel="noopener noreferrer" href="'+esc(url)+'">'+esc(t)+' ↗</a>':'';
let pref={name:'再想一步',handle:'',sample:false,avatar:'',layout:'line',shade:1,date:false,native:true,size:0,bar:true},drafts={},saved=[],sel='660765',focus='全部',qtext='',qnum=0,limit=40,relFilter='全部',active='study';
const storeKey='Xbench.dec22.2026';
try{let v=JSON.parse(localStorage.getItem(storeKey));if(v){drafts=v.drafts||{};saved=v.saved||[];Object.assign(pref,v.pref)}}catch{}
function save(){try{localStorage.setItem(storeKey,JSON.stringify({saved,drafts,pref}))}catch{$('status').textContent='本机存储空间不足，请及时导出图片。'}}
const headings={study:['从一条热帖，追到原始证据','2026.11.23 – 12.22  ·  29 个账号  ·  18 条高热，11 条活跃，7 条小众'],pair:['谁回复了谁，谁做了实测','2 组直接回复，1 组直接引用，6 组编辑选配。点击卡片进入精读。'],heat:['同一批帖子，换个指标排一次','快照时间为 12 月 22 日 14:43–14:50 UTC。不同帖子累计时间有差异。'],dense:['六个研究问题，逐条对照 679 条候选','每个问题都对全库计算 BGE 向量余弦相似度。账号筛选保留全库名次。'],write:['保留出处，写下你自己的判断','16 条短帖可以直接改写。另有 20 条精读可从空白正文开始。']};
function openTab(v,scroll=true){active=v;for(let k of Object.keys(headings))$(k).hidden=v!==k;document.querySelectorAll('[data-tab]').forEach(b=>b.classList.toggle('active',b.dataset.tab===v));$('heading').textContent=headings[v][0];$('lead').textContent=headings[v][1];if(v==='study')study();if(v==='pair')pairs();if(v==='dense')dense();if(v==='heat')heat();if(v==='write')editor();if(scroll)window.scrollTo(0,0)}
function read(k){focus='全部';qtext='';$('q').value='';sel=k;openTab('study');let b=document.querySelector('[data-row="'+sel+'"]');if(b)$('list').scrollTop=Math.max(0,b.offsetTop-$('list').offsetTop-10);if(innerWidth<900)$('focus').scrollIntoView({block:'start'})}
function tag(t,c=''){return '<span class="'+(t==='高热'?'hot':'tag')+' '+c+'">'+esc(t)+'</span>'}
function chips(id,arr,chosen,fn){$(id).innerHTML=arr.map(x=>'<button class="click '+(x===chosen?'active':'')+'">'+esc(x)+'</button>').join('');for(let b of $(id).children)b.onclick=()=>fn(b.textContent)}
const cats=['全部',...new Set(all.map(x=>x.cat)),'近7天','高热','回看','已存'];
$('filters').innerHTML='<div class="tools" id="cat" style="margin:0"></div><input aria-label="搜精读" type="search" id="q" placeholder="搜人物、观点、主题…">';
$('q').oninput=e=>{qtext=e.target.value.trim().toLowerCase();study(true)};$('sort').onchange=()=>{sel='';study(true)};
function study(reset=false){
 chips('cat',cats,focus,t=>{focus=t;sel='';if(t==='近7天')$('sort').value='date';study(true)});
 let rows=all.filter(o=>(focus==='全部'||(focus==='近7天'&&o.date>='2026-12-16')||o.cat===focus||o.hot===focus||o.kind===focus||(focus==='已存'&&saved.includes(o.key)))&&[o.title,'@'+o.a,o.author,o.note,o.step,o.cat,o.body].join(' ').toLowerCase().includes(qtext));
 let s=$('sort').value;
 if(s!=='read')rows.sort((a,b)=>s==='date'?b.utc.localeCompare(a.utc):b[s]-a[s]);if(!rows.find(o=>o.key===sel))sel=rows[0]?.key||'';
 $('total').textContent='共 '+rows.length+' 条  ·  '+focus;
 $('list').innerHTML=rows.map(o=>'<button class="row '+(o.key===sel?'active':'')+'" data-row="'+o.key+'"><div class="line"><span class="who">@'+esc(o.a)+'　'+o.date.slice(5)+'</span><span>'+tag(o.hot)+' '+(o.body?tag('有图','blue'):'')+'</span></div><b>'+esc(o.title)+'</b><div class="line sub"><span>'+o.cat+'　'+o.kind+(saved.includes(o.key)?'　★':'')+'</span><span>'+fmt(o.views)+' 浏览 · '+fmt(o.likes)+' 赞</span></div></button>').join('')||'<p class="placeholder">没有匹配的帖子。试试其他分类。</p>';
 if(reset)$('list').scrollTop=0;
 for(let el of $('list').children)el.onclick=()=>{if(!el.dataset.row)return;sel=el.dataset.row;study();if(innerWidth<900)$('focus').scrollIntoView({block:'start'})};
 let o=P[sel];if(!o){$('focus').innerHTML='选中一条帖子，可以看来源和研究问题。';return}
 let compare=D.pairs.filter(([a,b])=>a===sel||b===sel);
 $('focus').innerHTML='<div class="line"><div class="who"><strong>'+esc(o.author)+'</strong>　@'+esc(o.a)+'</div><button class="pill" id="saveit">'+(saved.includes(sel)?'★ 已存':'☆ 存起来')+'</button></div><div class="sub">'+o.bj+' 北京时间 · '+o.rel+'</div><h2>'+o.title+'</h2><p class="text">'+o.note+'</p><div class="metrics">'+[['浏览','views'],['点赞','likes'],['收藏','bookmarks'],['回复','replies']].map(([s,k])=>'<div><b>'+n(o[k])+'</b><span>'+s+'</span></div>').join('')+'</div><p class="sub">转帖 '+n(o.retweets)+'　引用 '+n(o.quotes)+'　每千次浏览 '+o.ratio+' 次收藏</p>'+(o.warning?'<p class="warning">'+o.warning+link(o.warnurl,'关联说明')+'</p>':'')+'<div class="step"><b>'+({复测:'可以亲手验证',回看:'到时回来查',观点:'留给自己的问题'})[o.kind]+'</b>'+o.step+'</div><div class="ctas"><button class="pill dark" id="make">'+(o.body?'看图并改写':'借这条写一篇')+' →</button>'+link(o.url,'X 原帖')+link(o.source,'延伸阅读')+'</div>'+compare.map(([a,b,t])=>{let k=a===sel?b:a;return '<button class="related" data-target="'+k+'">'+tag(t,'blue')+'@'+P[k].a+' · '+P[k].title+' ↗</button>'}).join('')+'<details><summary>核验记录与检索名次</summary><div class="refs">'+link(o.embed,'X 嵌入信息')+link(o.fx,'互动接口')+(o.parent?link('https://x.com/i/status/'+o.parent,'上游帖子'):'')+'</div><small>快照读取于 '+o.at.slice(0,19).replace('T',' ')+' UTC。计数可能继续变化。</small><p>'+Q.map((q,i)=>q+' #'+o.rn[i]).join('　')+'</p></details>';
 $('saveit').onclick=()=>{saved=saved.includes(sel)?saved.filter(k=>k!==sel):saved.concat(sel);save();study()};$('make').onclick=()=>openTab('write');
}
function pairs(){
 chips('relfilters',['全部','直接回复','直接引用','同题对读'],relFilter,k=>{relFilter=k;pairs()});
 $('pairs').innerHTML=D.pairs.filter(x=>relFilter==='全部'||x[2]===relFilter).map(([a,b,t,title,desc])=>'<article>'+tag(t,t.startsWith('直接')?'blue':'')+'<h2>'+title+'</h2><p>'+desc+'</p>'+[a,b].map(k=>'<button class="postlink" data-target="'+k+'"><small>'+P[k].date+'  @'+P[k].a+'  ·  '+fmt(P[k].views)+' 浏览</small><b>'+P[k].title+' ↗</b></button>').join('')+'</article>').join('')
}
function table(cols,rows){return '<table><thead><tr>'+cols.map(c=>'<th>'+c+'</th>').join('')+'</tr></thead><tbody>'+rows.map(r=>'<tr>'+r.map(t=>'<td>'+t+'</td>').join('')+'</tr>').join('')+'</tbody></table>'}
function look(k){return '<button class="toplink" data-target="'+k+'">'+P[k].title+' ↗</button>'}
function heat(){
 let s=$('heatSort').value,f=$('heatType').selectedIndex,q=$('hFind').value.trim().toLowerCase().replace('@','');
 let arr=D.raw.filter(o=>(!f||f===1&&P[o.key]||f===2&&o.hot==='高热'||f===3&&o.rel==='帖子')&&o.a.toLowerCase().includes(q)).sort((a,b)=>s==='utc'?b.utc.localeCompare(a.utc):b[s]-a[s]);
 $('hCount').textContent=arr.length+' 条 · 点击账号看原文';
 $('heatList').innerHTML=table(['#','账号','UTC','类型','浏览','赞','收藏','千次收藏','回复','转帖','引用','精读','快照'],arr.map((o,i)=>[i+1,link(o.url,'@'+o.a),o.date.slice(5),o.rel,n(o.views),n(o.likes),n(o.bookmarks),o.ratio,n(o.replies),n(o.retweets),n(o.quotes),P[o.key]?look(o.key):'仅核对','<small>'+o.at.slice(11,19)+' UTC</small> '+link(o.fx,'数据')]))
}
function dense(){
 chips('presets',Q,Q[qnum],q=>{qnum=Q.indexOf(q);limit=40;dense()});
 let term=$('denseFind').value.trim().toLowerCase().replace('@',''),arr=D.candidates.slice().sort((a,b)=>b[3][qnum]-a[3][qnum]).map((r,i)=>[i+1,...r]).filter(x=>x[2].toLowerCase().includes(term));
 $('query').textContent=D.qs[Q[qnum]];$('hit').textContent='匹配 '+arr.length+' 条，显示 '+Math.min(limit,arr.length)+' 条';$('more').hidden=limit>=arr.length;
 $('denseList').innerHTML=table(['全库名次','账号','UTC 日期','相似度','精读','链接'],arr.slice(0,limit).map(([i,k,a,dt,s,u])=>[i,link('https://x.com/'+a+'/status/'+k,'@'+a),dt,s[qnum].toFixed(4)+'<div class="rank"><i style="width:'+Math.max(0,s[qnum]*100)+'%"></i></div>',P[k.slice(-6)]?.id===k?look(k.slice(-6)):'候选',link(u,'发现来源')]))
}
$('more').onclick=()=>{limit+=40;dense()};$('denseFind').oninput=()=>{limit=40;dense()};$('heatSort').onchange=$('heatType').onchange=$('hFind').oninput=heat;
document.addEventListener('click',e=>{let b=e.target.closest('button');if(!b)return;if(b.dataset.target)read(b.dataset.target);if(b.dataset.tab)openTab(b.dataset.tab)});
$('rules').onclick=()=>$('method').showModal();$('close').onclick=()=>$('method').close();$('methodText').textContent=D.method;
function download(b,name){let a=document.createElement('a'),url=URL.createObjectURL(b);a.href=url;a.download=name;a.click();setTimeout(()=>URL.revokeObjectURL(url),3000)}
$('csv').onclick=()=>download(new Blob(['\ufeff'+[['发帖 UTC','账号','主题','题目','浏览','点赞','收藏','摘要','验证问题','原帖','阅读材料','快照 UTC'],...all.map(o=>[o.utc,o.a,o.cat,o.title,o.views,o.likes,o.bookmarks,o.note,o.step,o.url,o.source,o.at])].map(r=>r.map(x=>'"'+String(x).replaceAll('"','""')+'"').join(',')).join('\r\n')],{type:'text/csv;charset=utf-8'}),'X精读36.csv')

