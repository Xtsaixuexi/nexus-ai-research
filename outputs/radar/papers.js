'use strict';
const $=id=>document.getElementById(id),d=JSON.parse($('paperData').textContent),app=$('app');
const E=v=>String(v??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const ext=(url,label)=>/^https:\/\/[^\s<>"]+$/i.test(url)?`<a rel="noopener noreferrer" target="_blank" href="${E(url)}">${E(label)} ↗</a>`:E(label);
const num=x=>x.toLocaleString('en-US'),pct=(x,n=3)=>x.toFixed(n)+'%',rho=x=>x==null?'—':x.toFixed(3);
const sum=(xs,k)=>xs.reduce((n,r)=>n+r[k],0),sign=x=>x==null?'未定':(x>0?'+':'')+x;
const tabs={cases:'时间对照',papers:'期刊论文',edges:'直接引用',topic:'方向演变',tests:'预测回放'};
let view='cases',ci=0,ei=0,topic='auto',year=2026,test=2,caseFilter='',page=0;
let f={ven:'',yr:'',tag:'',query:'',sort:'new'};
const T=new Map(d.talks.map(t=>[t.id,t])),journals=Object.fromEntries(d.catalog.map(s=>s.slice(0,2))),years=[2022,2023,2024,2025,2026],special=c=>!['Nature','Science','NatMeth'].includes(c);

const aliases=Object.fromEntries(d.cases.map((c,i)=>[c.doi||c.link,c.alias||c.title]));
aliases['10.1126/science.abq1158']='AlphaCode';aliases['10.1038/s41467-026-74003-1']='LegoNE';
const nickname=i=>aliases[d.cases[i].doi||d.cases[i].link],caseOf=id=>d.cases.findIndex(c=>(c.doi||c.link)===id);
const linkCase=i=>i<0?'':`<a href="#cases=${i}">查看访谈对照 →</a>`;
const linkEdge=id=>{const i=d.edges.findIndex(e=>e.from_doi===id||e.to_doi===id);return i<0?'':`<a href="#edges=${i}">追踪直接引用 →</a>`};
const options=(items,current)=>items.map(([v,k])=>`<option value="${E(v)}"${String(v)===String(current)?' selected':''}>${E(k)}</option>`).join('');
const headline=(title,sub)=>`<div class="hero"><div><b>${title}</b><p>${sub}</p></div><div class="row nums"><a href="#papers"><strong>${num(d.papers.length)}</strong>研究候选</a><a href="#cases"><strong>${d.cases.length}</strong>访谈对照</a><a href="#edges"><strong>${d.edges.length}</strong>直接引用</a><a href="#tests"><strong>${d.tests.length}</strong>回放窗口</a></div></div>`;
const empty=s=>`<div class="empty">${s}</div>`;
function shelfFocus(){
 const p=document.querySelector('.shelf'),c=p?.querySelector('.on');if(!c)return;
 if(p.scrollWidth>p.clientWidth+5)p.scrollLeft=c.offsetLeft-p.firstElementChild.offsetLeft;
 else p.scrollTop=Math.max(0,c.offsetTop-p.firstElementChild.offsetTop-110);
}
function caseView(){
 const c=d.cases[ci],t=T.get(c.episode),pos=d.cases.filter(x=>x.pubGap>0),known=pos.filter(x=>x.earlyGap!==null&&x.earlyGap<=0);
 const list=d.cases.map((x,i)=>[x,i]).filter(([x])=>eligible(x));
 const sub=`${pos.length} 组访谈早于期刊上线，其中 ${known.length} 组在受访时已有公开材料。另有 ${pos.filter(x=>x.earlyGap>0).length} 组早于特定项目材料，但已有研究或计划的记录。`;
 const event=(date,kind,what,extra)=>({date,html:`<div class="moment ${kind}"><time>${date}</time><div>${what}<small>${extra}</small></div></div>`});
 const events=[event(t.date,'talk',`<div class="row">${ext(t.url,'访谈 · '+t.show)} ${t.video?ext(t.video,'视频定位'):''}</div>`,E(t.cue)+'<br>主持或采访　'+E(t.hosts||'未列姓名')),event(c.date,'pub',ext(c.link,c.journal+' · '+(c.date.length===4?'刊年':c.date.length===7?'刊发月份':'上线')),E(c.title))];
 if(c.context)events.push(event(c.context[0],'ctx',ext(c.context[3],c.context[1]),E(c.context[2])));
 if(c.prior)events.push(event(c.prior,'early',ext(c.prior_url,c.prior_note),'已核到的早期材料，可能还有更早版本'));
 const gap=(n,l)=>n===null?l+'日期精度不足':n===0?'与'+l+'同日':`${n>0?'早于':'晚于'}${l} ${Math.abs(n)} 天`;
 app.innerHTML=headline('访谈比论文早，能算预测命中吗？',sub)+`<div class="split"><aside class="card index"><div class="row"><h3>对照案例 · ${list.length}</h3><select class="push" id="chooseCase" aria-label="筛选对照案例">${options([['','全部案例'],['本人署名','本人署名'],['同题对照','同题对照'],['positive','访谈在先'],['public','已有公开材料']],caseFilter)}</select></div><div class="shelf">${list.map(([x,i])=>`<button data-case="${i}" class="item ${i===ci?'on':''}"><b>${E(nickname(i))}</b>　<span class="${x.pubGap>0?'warn':'pill'}">${x.status}</span><small>${T.get(x.episode).date}　${E(T.get(x.episode).guests)}</small>${E(T.get(x.episode).title)}</button>`).join('')}</div><div class="rule"><a href="访谈与论文时间差.csv" download>下载全部对照 ↓</a></div></aside>
 <article class="card story"><div class="row"><span class="pill">${E(c.relation)}</span><b>${E(nickname(ci))}</b><a class="push" href="#topic=${t.topic}">${E(d.topics[t.topic])} →</a></div><h2>${E(t.title)}</h2><p>${E(t.guests)}</p>
 <div class="strip"><b>${c.pubGap===null?'期刊只给出年月，未计算日差':'访谈'+gap(c.pubGap,'论文上线')}${c.prior?'，访谈'+gap(c.earlyGap,'早期材料'):'，更早材料待查'}</b><p>${E(c.why)}</p></div>
 <div class="timeline">${events.sort((a,b)=>a.date.localeCompare(b.date)).map(x=>x.html).join('')}</div>
 <div class="note"><b>能得出什么结论</b><p>${E(c.limit)}</p></div><b>可以动手验证的问题</b><p>${E(c.next)}</p>
 <div class="row rule"><button class="link" data-paper="${E(c.doi||c.link)}">题录与被引数据 →</button>${linkEdge(c.doi)}<a class="push" href="#tests">检验预测能力 →</a></div></article></div>`;
 shelfFocus();
}
function eligible(x){return !caseFilter||x.relation===caseFilter||(caseFilter==='positive'&&x.pubGap>0)||(caseFilter==='public'&&x.status==='已有公开材料')}
function edgeView(){
 const edge=d.edges[ei];
 const draw=(id,title,date)=>`<div><small>${date}</small><strong>${E(aliases[id]||'原始论文')}</strong>${ext('https://doi.org/'+id,title)}${linkCase(caseOf(id))}</div>`;
 app.innerHTML=headline('后来的论文究竟用了哪一部分？','箭头从被引前作指向后作。以下均有后作参考文献和正文定位。引用只能证明后作提及前作，不能证明作者私下有联系。')+`<div class="split"><aside class="card index"><div class="row"><h3>正式引用 · ${d.edges.length}</h3><a class="push" href="论文直接引用.csv" download>下载 ↓</a></div><div class="shelf">${d.edges.map((e,i)=>`<button class="item ${ei===i?'on':''}" data-edge="${i}"><b>${E(aliases[e.from_doi])} → ${E(aliases[e.to_doi])}</b><small>${e.from_date} → ${e.to_date}</small></button>`).join('')}</div></aside>
 <div class="card"><span class="pill">后作明确引用前作</span><div class="flow">${draw(edge.from_doi,edge.from_title,edge.from_date)}<strong>→</strong>${draw(edge.to_doi,edge.to_title,edge.to_date)}</div><div class="strip"><h3>方法如何变化</h3><p>${E(edge.why)}</p></div><h3>回原文核对</h3><p>${E(edge.cue)}</p>${ext(edge.url,'打开参考位置')}　${ext('https://doi.org/'+edge.to_doi,'后作原刊')}<div class="note"><b>推断边界</b><p>${E(edge.limit)}</p></div>
 <h3>沿同一条研究路线继续读</h3><div class="row section">${d.edges.map((x,i)=>[x,i]).filter(([x,i])=>i!==ei&&[x.from_doi,x.to_doi].some(v=>[edge.from_doi,edge.to_doi].includes(v))).map(([x,i])=>`<button data-edge="${i}">${E(aliases[x.from_doi])} → ${E(aliases[x.to_doi])}</button>`).join('')}</div><small>这组案例集中在自动科研。LegoNE 来自 Nature Communications，仅用于跟踪引用，不进入 13 刊统计。</small></div></div>`;shelfFocus();
}
const fold=s=>s.normalize('NFKD').toLowerCase().replace(/[\u0300-\u036f]/g,'');
const hay=d.papers.map(p=>fold([p.title,...p.authors,p.id,p.url,aliases[p.id]||'',journals[p.code]].join(' ')));
function matrix(){
 const max=Math.max(...d.audit.map(x=>x.kept));
 return `<div class="scroll"><table class="matrix"><thead><tr><th>期刊与方向</th>${years.map(y=>`<th>${y}${y===2026?' *':''}</th>`).join('')}<th>合计</th><th>题名命中</th></tr></thead><tbody>${[...d.catalog].sort((a,b)=>special(b[0])-special(a[0])).map(([c,n,issn,field])=>{
 const a=d.audit.filter(x=>x.code===c);return `<tr><td><button class="link" data-cell="${c}|" title="${E(n)}">${c}</button><small>${E(field)}${special(c)?'':' · 选题筛查'}</small></td>${a.map(x=>`<td><button class="cell ${f.ven===c&&f.yr==x.year?'on':''}" style="--bg:rgba(38,153,108,${.035+.36*Math.sqrt(x.kept/max)})" data-cell="${c}|${x.year}" aria-label="${c} ${x.year} 年 ${x.kept} 条" title="${E(n)} · 原始 ${x.total} 条">${num(x.kept)}</button></td>`).join('')}<td><b>${num(sum(a,'kept'))}</b></td><td>${sum(a,'matched')}</td></tr>`}).join('')}</tbody></table></div>`
}
function paperView(){
 app.innerHTML=`<section class="card"><div class="row"><h2>13 本期刊 · 2022 至 2026</h2><a class="push" href="AI期刊论文数据.csv" download>下载 ${num(d.papers.length)} 条题录 ↓</a></div><p>从 ${num(sum(d.audit,'total'))} 条记录中筛得研究候选。10 本专业期刊保留宽口径样本，另 3 刊按主题筛查。仅 ${num(sum(d.audit,'matched'))} 条题名命中八个方向。选择格子查看该期刊当年的候选。</p>
 <details id="grid" ${!(f.query||f.yr||f.ven||f.tag)?'open':''}><summary>逐刊逐年查看纳入数　·　深色表示篇数较多</summary><div id="matrix">${matrix()}</div><small>* 2026 截至 ${d.cut}，可能继续补录。各刊出版节奏、题名和文献类型不同，篇数无法说明期刊质量。</small></details>
 <details><summary>数据范围与缺失情况</summary><p>${ext('https://www.crossref.org/documentation/retrieve-metadata/rest-api/rest-api-filters/','Crossref')} 按期刊、登记日期与 journal-article 获取，${ext('https://www.jmlr.org/papers/','JMLR')} 使用卷目录。筛去明显更正、社论等，可能仍有综述、评论或遗漏。Nature、Science、Nature Methods 另加题名等条件及人工个案。入选期刊由研究方向决定，不构成期刊排名。</p><p>有被引数的题录共 ${num(sum(d.audit,'cites'))} 条。百分位按同刊同年纳入样本中被引较少的条数，加并列数的一半，再除以该组有数值的条数。统计会随来源补录而变化，JMLR 缺值。${ext('https://www.crossref.org/documentation/cited-by/','被引范围')}</p><a href="期刊年度覆盖.csv" download>下载筛选与排除明细 ↓</a></details></section>
 <section class="card results" id="results"><div class="row"><h2>查找论文</h2><button class="link push" id="clear">清空筛选</button></div><div class="row filters section"><input type="search" id="query" placeholder="题名、作者、DOI 或项目名" value="${E(f.query)}" aria-label="检索论文">
 <select id="ven" aria-label="期刊">${options([['','全部期刊'],['panel','10 刊回放样本'],...d.catalog.map(x=>[x[0],x[0]])],f.ven)}</select><select id="yr" aria-label="年份">${options([['','全部年份'],...years.map(y=>[y,y])],f.yr)}</select>
 <select id="tag" aria-label="技术方向">${options([['','不限方向'],['any','命中任一方向'],...Object.entries(d.topics)],f.tag)}</select>
 <select id="sort" aria-label="结果排序">${options([['new','登记日期从新到旧'],['pct','同刊同年百分位'],['cites','累计被引从高到低'],['old','登记日期从旧到新']],f.sort)}</select></div><div id="list"></div></section>`;results();
}
function results(){
 let words=fold(f.query.trim()).split(/\s+/).filter(Boolean);
 let xs=d.papers.filter((p,i)=>(!f.ven||(f.ven==='panel'?special(p.code):p.code===f.ven))&&p.date.startsWith(f.yr)&&(!f.tag||(f.tag==='any'?p.tags.length:p.tags.includes(f.tag)))&&words.every(w=>hay[i].includes(w)));
 const bydate=(a,b)=>b.date.localeCompare(a.date);
 xs.sort((a,b)=>f.sort==='old'?bydate(b,a):f.sort==='new'?bydate(a,b):((b[f.sort]??-1)-(a[f.sort]??-1)||bydate(a,b)));
 let pages=Math.max(1,Math.ceil(xs.length/20));page=Math.min(pages-1,Math.max(0,page));
 let nav=`<div class="row pager"><button data-page="-1" ${page?'':'disabled'}>上一页</button><span>${page+1} / ${pages}</span><button data-page="1" ${page>=pages-1?'disabled':''}>下一页</button></div>`;
 let a=d.audit.find(x=>x.code===f.ven&&x.year==f.yr);
 $('list').innerHTML=`<div class="row"><b aria-live="polite">共 ${num(xs.length)} 条</b>${nav}</div>
 <p>${E(journals[f.ven]||'')} ${a?` · 来源 ${num(a.total)} 条 · 纳入 ${num(a.kept)} 条 · ${ext(a.url,'查看来源')}`:''}</p>
 <p class="dim">按登记日期统计，日或月缺失时保留原精度。被引数为采集时的累计值，百分位仅相对同刊同年筛选样本，缺值置后。</p>`+(xs.slice(page*20,page*20+20).map(p=>{
 const ref=d.audit.find(x=>x.code===p.code&&x.year==p.date.slice(0,4));
 return `<div class="result"><div class="row"><b>${p.code}</b><time>${p.date}</time>${p.tags.map(k=>`<a href="#topic=${k}" class="pill">${E(d.topics[k])}</a>`).join('')}<span class="push dim">${p.cites===null?'被引未收录':`被引 ${num(p.cites)}　·　百分位 ${p.pct.toFixed(1)} / 100　·　组内 ${ref.cites} 条`}</span></div>
 <h3>${ext(p.url,p.title)}</h3><p>${E(p.authors.slice(0,5).join(' · '))}${p.authors.length>5?' 等 '+p.authors.length+' 人':''}</p>
 <div class="row">${linkCase(caseOf(p.id))}${linkEdge(p.id)}</div><details><summary>全部作者与出版信息</summary>${E(p.authors.join(' · '))}<p>${E(journals[p.code])}　${p.vol?'卷 '+E(p.vol):''}　${E(p.doi||'按 JMLR 官网链接识别')}</p><p>登记在线日期　${p.online||'未提供'}　·　登记参考文献　${p.refs??'未提供'}　·　${ext(ref.url,'该刊年度来源')}</p></details></div>`
 }).join('')||empty('当前条件没有匹配。可尝试英文姓氏、简短词组或清空筛选。'))+(pages>1?nav:'');
}
function toResults(changes){
 Object.assign(f,{ven:'',yr:'',query:'',tag:'',sort:'new'},changes);page=0;view='papers';paint();$('results').scrollIntoView()
}
function breadth(matches){
 const rows=d.catalog.filter(s=>special(s[0])).map(([c,name])=>{
  const arr=years.map(y=>{const m=matches.filter(p=>p.code===c&&p.date.startsWith(y)).length,total=d.audit.find(a=>a.year===y&&a.code===c).kept;return {m,total,y}});
  return {c,name,arr,n:arr.reduce((t,q)=>t+q.m,0)};
 }).sort((a,b)=>b.n-a.n);
 const coverage=threshold=>years.map((y,i)=>rows.filter(r=>r.arr[i].m>=threshold).length);
 const wide=coverage(1),repeat=coverage(2);
 return `<section class="card"><div class="row"><h2>有多少期刊在发相关论文？</h2><a href="技术方向逐刊分布.csv" download class="push">下载 8 个方向的逐刊数据 ↓</a></div>
 <p>${E(d.topics[topic])}　·　每刊至少 1 篇时，覆盖从 2022 年的 ${wide[0]} 刊变为 2026 年截至采集日的 ${wide[4]} 刊。门槛提高到 2 篇，对应为 ${repeat[0]} 刊和 ${repeat[4]} 刊。</p>
 <div class="scroll"><table class="matrix"><thead><tr><th>门槛 / 共 10 刊</th>${years.map(y=>`<th>${y}${y===2026?' *':''}</th>`).join('')}</tr></thead><tbody>
 <tr><td>至少 1 篇</td>${wide.map(v=>`<td><b>${v} 刊</b></td>`).join('')}</tr><tr><td>至少 2 篇</td>${repeat.map(v=>`<td>${v} 刊</td>`).join('')}</tr></tbody></table></div>
 <details><summary>逐刊核查命中数、分母与题名</summary><p class="dim">格内为命中篇数 / 该刊当年候选数。点击可筛选题录。颜色深浅表示刊内比例，超过 8% 使用同一色阶。</p><div class="scroll"><table class="matrix"><thead><tr><th>期刊</th>${years.map(y=>`<th>${y}${y===2026?' *':''}</th>`).join('')}</tr></thead><tbody>${rows.map(r=>`<tr><td title="${E(r.name)}">${r.c}</td>${r.arr.map(a=>`<td><button class="cell" style="--bg:rgba(38,153,108,${Math.min(.46,a.m/a.total*5.75)})" title="${pct(100*a.m/a.total)}" data-spread="${r.c}|${a.y}">${a.m} / ${a.total}</button></td>`).join('')}</tr>`).join('')}</tbody></table></div></details>
 <small>一篇论文就可能改变覆盖数。题名的分布可以反映用词和研究范围，无法区分独立发现与思想传递。</small></section>`;
}
function directionView(){
 const talks=d.talks.filter(x=>x.topic===topic),matches=d.papers.filter(p=>special(p.code)&&p.tags.includes(topic));
 const pts=years.map((y,i)=>{const x=d.tests[Math.min(i,3)].points.find(p=>p[0]===topic);return {y,r:x[i===4?3:2],n:talks.filter(t=>t.date.startsWith(y)).length,k:matches.filter(p=>p.date.startsWith(y)).length}});
 const peak=Math.max(...pts.map(x=>x.r))||1;
 const now=pts.find(p=>p.y===year),gs=talks.filter(t=>t.date.startsWith(year)).sort((a,b)=>b.date.localeCompare(a.date)),rs=matches.filter(p=>p.date.startsWith(year)).sort((a,b)=>(b.pct??-1)-(a.pct??-1));
 app.innerHTML=`<div class="card"><div class="row"><h2>${E(d.topics[topic])}</h2><select id="topic" class="push" aria-label="选择技术方向">${options(Object.entries(d.topics),topic)}</select></div>
 <p>柱高为 10 本专业期刊各自题名命中率的平均值。下方分别列出命中篇数和访谈期数。点击年份并排阅读两类来源。</p>
 <div class="plot">${pts.map(x=>`<button data-year="${x.y}" class="${x.y===year?'on':''}"><strong>${pct(x.r,2)}</strong><div class="column"><i style="height:${100*x.r/peak}%"></i></div>${x.y}${x.y===2026?' *':''}<small>${x.k} 篇</small><small>${x.n} 期</small></button>`).join('')}</div>
 <details><summary>这个方向怎样匹配</summary><p>访谈按人工指定的主方向归类。论文只对规范化英文题名做关键词匹配，允许多个方向。两种口径并不等价。例如视频相关题名可指视频理解，未必专门研究算力。</p><code>${E(d.patterns[topic])}</code></details><small>* 2026 只统计至 ${d.cut}。同一方向内并排呈现不表示发生过交流。</small></div>${breadth(matches)}
 <div class="duo"><section class="card"><h3>${year} 年的对话 · ${now.n} 期</h3>${gs.map(t=>`<div class="source"><small>${t.date}　${E(t.show)}</small><b>${E(t.guests)}</b><p>${E(t.title)}</p><div class="row">${ext(t.url,'访谈来源')}${t.video?ext(t.video,'视频定位'):''}${linkCase(d.cases.findIndex(c=>c.episode===t.id))}</div></div>`).join('')||empty('该年在人工样本中没有这一主方向的访谈。')}</section>
 <section class="card"><div class="row"><h3>${year} 年的论文 · ${now.k} 篇</h3><button class="link push" data-browse="yes">查看全部 →</button></div><p class="dim">按同刊同年被引百分位展示前 8 条，缺值置后。</p>${rs.slice(0,8).map(p=>`<div class="source"><small>${p.code} · ${p.date}　${p.pct==null?'缺少被引数据':'百分位 '+p.pct.toFixed(1)}</small>${ext(p.url,p.title)}<small>${E(p.authors.slice(0,3).join(' · '))}</small></div>`).join('')||empty('该年没有题名命中，不能断言无人研究。')}</section></div>`;
}
function replayView(){
 const r=d.tests[test],a=r.year,b=a+1,points=[...r.points].sort((x,y)=>y[3]-x[3]);
 const complete=d.tests.filter(t=>t.year<2025);
 const ranges=(key,i)=>`<div><b>${key}</b><p>依次去掉一本期刊，相关系数从 ${rho(r.sensitivity[i])} 到 ${rho(r.sensitivity[i+2])}。</p></div>`;
 app.innerHTML=headline('访谈频次能提前排出明年的热门方向吗？',`在 ${complete.length} 个完整年度窗口中，访谈排序超过论文延续基线的次数为 ${complete.filter(x=>x.interview>x.prior).length}。下方比较的是方向热度，无法据此评定个人的预测能力。`)+`<section class="card"><div class="row"><h2>预测次年题名占比排序</h2><a class="push" href="技术方向预测回放.csv" download>下载全部回放 ↓</a></div>
 <p>每个窗口含 8 个方向。两个数字依次为访谈频次、当年论文占比与次年论文占比的 Spearman 秩相关，越接近 1 表示排序越相近。</p>
 <div class="row series section">${d.tests.map((x,i)=>`<button data-test="${i}" class="${i===test?'on':''}">${x.year} → ${x.year+1}${i===3?' *':''}<strong><span class="key">${rho(x.interview)}</span> / ${rho(x.prior)}</strong><small>访谈 / 论文延续</small></button>`).join('')}</div>
 <div class="strip"><b>${a} 年共 ${r.points.reduce((s,p)=>s+p[1],0)} 期访谈　·　${r.interview>r.prior?'访谈排序更接近次年':'论文延续排序更接近次年'}</b><p>若把检验目标改为次年的增量，访谈频次与占比变化的秩相关为 ${rho(r.growth)}。变化按次年占比减当年占比计算，正数表示上升。</p></div>
 <div class="scroll"><table><thead><tr><th>方向 · 按次年占比排序</th><th>${a} 访谈</th><th>${a} 论文</th><th>${b} 论文</th><th>变化 / 百分点</th></tr></thead><tbody>${points.map(([k,n,u,v])=>`<tr><td><a href="#topic=${k}&${b}">${E(d.topics[k])} ↗</a></td><td class="key">${n} 期</td><td>${pct(u)}</td><td><b>${pct(v)}</b></td><td>${sign(Number((v-u).toFixed(3)))}</td></tr>`).join('')}</tbody></table></div><div class="duo rule">${ranges('访谈排序的敏感度',0)}${ranges('论文延续的敏感度',1)}</div>
 <div class="note"><b>回放边界</b><p>访谈是事后挑选的，标题词表也是事后制定的。每期只记一个主方向，每篇文章可命中多项。10 刊各自计算题名命中比例后等权平均，并列取平均秩。只使用当年期数和占比，不使用被引数。* 2026 截至 ${d.cut}。</p><p>要检验真实预测，需要在结果出现前冻结样本、词表、方向排序及判定日期。这里还没有这种前瞻证据。</p></div></section>`;
}
function paint(){
 $('nav').innerHTML=Object.entries(tabs).map(([k,v])=>`<a href="#${k}" ${view===k?'class="on" aria-current="page"':''}>${v}</a>`).join('');
 $('asof').textContent=`2022 — ${d.cut}　·　${d.talks.length} 期访谈　·　${d.catalog.length} 本期刊`;
 ({cases:caseView,papers:paperView,edges:edgeView,topic:directionView,tests:replayView})[view]();
}
function route(hash){
 const [key,arg]=hash.slice(1).split('='),[k,y]=String(arg||'').split('&');
 view=Object.hasOwn(tabs,key)?key:'cases';
 if(key==='talk'){ci=Math.max(0,d.cases.findIndex(c=>c.episode===k));caseFilter=''}
 if(key==='cases'&&d.cases[+k]&&k!==''){ci=+k;caseFilter=''}
 if(key==='edges'&&d.edges[+k]&&k!=='')ei=+k;
 if(key==='topic'&&Object.hasOwn(d.topics,k)){topic=k;year=years.includes(+y)?+y:2026}
 if(key==='papers'){page=0;f={ven:'',yr:'',tag:'',query:'',sort:'new'}}
 if(key==='tests'&&k&&d.tests[+k])test=+k;
 paint();window.scrollTo(0,0);
}
document.addEventListener('click',ev=>{
 const a=ev.target.closest('a[href^="#"]');
 if(a){ev.preventDefault(); const hash=a.getAttribute('href');if(location.hash===hash)route(hash);else location.hash=hash;return}
 const b=ev.target.closest('button');if(!b)return;const v=b.dataset;
 if(v.case!==undefined){ci=+v.case;caseView()}
 if(v.edge!==undefined){ei=+v.edge;edgeView()}
 if(v.test!==undefined){test=+v.test;replayView()}
 if(v.year){year=+v.year;directionView()}
 if(v.paper||v.browse){history.pushState(null,'','#papers');toResults(v.paper?{query:v.paper}:{ven:'panel',yr:String(year),tag:topic,sort:'pct'})}
 if(v.spread){const [ven,yr]=v.spread.split('|');history.pushState(null,'','#papers');toResults({ven,yr,tag:topic})}
 if(v.cell){const [ven,yr]=v.cell.split('|');toResults({ven,yr})}
 if(v.page){page+=+v.page;results();$('results').scrollIntoView()}
 if(b.id==='clear'){route('#papers')}
});
document.addEventListener('change',ev=>{
 const {id,value}=ev.target;
 if(id==='chooseCase'){caseFilter=value;ci=d.cases.findIndex(eligible);caseView()}
 if(id==='topic'){topic=value;directionView()}
 if(['ven','yr','tag','sort'].includes(id)){f[id]=value;page=0;$('matrix').innerHTML=matrix();results()}
});
document.addEventListener('input',ev=>{if(ev.target.id==='query'){page=0;f.query=ev.target.value;results()}});
window.addEventListener('hashchange',()=>route(location.hash));
route(location.hash);
