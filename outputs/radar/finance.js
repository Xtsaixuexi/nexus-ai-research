'use strict';
const $=id=>document.getElementById(id),D=JSON.parse($('data').textContent),root=$('app'),views={cards:'访谈叠屏',videos:'视频总库',panel:'财报回放',lab:'评测与论文'};
const E=v=>String(v??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c])),out=(url,t)=>`<a href="${E(url)}" rel="noopener noreferrer" target="_blank">${E(t)} ↗</a>`;
const options=(pairs,x)=>pairs.map(([k,label])=>`<option value="${E(k)}"${x===k?' selected':''}>${E(label)}</option>`).join(''),stamp=n=>[Math.floor(n/3600)||null,Math.floor(n/60)%60,n%60].filter(x=>x!==null).map(a=>String(a).padStart(2,'0')).join(':'),cue=(url,s)=>url+(s?'&t='+s+'s':'');
const ml=v=>Number(v).toLocaleString('en-US'),pct=n=>(100*n).toFixed(1)+'%',tag=(t,warm=false)=>`<span class="pill ${warm?'gold':''}">${E(t)}</span>`;
const companies={MSFT:'Microsoft',META:'Meta',GOOGL:'Alphabet',AMZN:'Amazon'},path=c=>'金融访谈叠屏/'+c.file;
let current='cards',idx=0,ticker='MSFT',day='2026-04-15',cat='fin',year='',query='',page=0,labcat='';
function cards(){
 const c=D.cards[idx],z=c.lines,file=path(c);
 root.innerHTML=`<div class="bar title"><h1>从一段访谈，追到一笔账</h1><a href="访谈原话长图.html">全部 34 张双语长图 ↗</a><a href="BGE全量检索.html">BGE 全量检索 ↗</a><small class="push muted">07 组双语叠屏　/　29 张原片截图　/　2025–2026 金融专题</small></div>
 <div class="chips">${D.cards.map((x,i)=>`<button data-card="${i}" class="${i===idx?'on':''}">${x.id.slice(1)}　${E(x.person)}</button>`).join('')}</div>
 <div class="layout"><div><a href="${file}" target="_blank" rel="noopener"><img class="poster" src="${file}" width="1080" height="1440" style="height:auto" alt="${E(c.person)} · ${E(c.title)}，双语访谈叠屏"></a></div>
 <section class="stage"><div class="card"><div class="bar">${tag(c.org)}<b>${E(c.person)}</b><small class="push">${c.date}</small></div><h1>${E(c.title)}</h1>
 <small>${E(c.show)}　·　${c.pure?'连续原文节选与中译':'首句为原文节选，余下四行为研究笔记'}</small>
 <div class="links">${out(cue(c.url,c.sec),c.sec?'▶  播放 '+stamp(c.sec):'▶  从片头播放')}${out(c.url,'原片')}${out(c.source,'查文字稿')}<a class="alt" href="${file}" download>保存长图 ↓</a></div>
 <div class="quote"><b>${E(z.map(x=>x[0]).join(''))}</b><p>${E(z.map(x=>x[1]).join(' '))}</p></div><p>${E(c.note)}</p>
 <div class="call"><b>如何验证</b><p>${E(c.check)}</p></div>
 <div class="bar"><a href="#panel=${idx}">按这期节目日期查看财报 →</a><a href="#lab">查看检索实验 →</a></div>
 <details><summary>逐帧看出处与字幕</summary><p class="tiny">截图选自原话所在时段，按发言顺序排版。以下时间是画面附近的播放位置，英中两行依语义排版，不代表逐帧口型或逐秒对白。</p>${c.shots.map((s,i)=>`<div class="entry">${out(cue(c.url,Math.floor(s.fromSec)),stamp(Math.floor(s.fromSec)))}　${tag(c.pure||!i?'原文节选':'研究笔记',!c.pure&&i)} <b>${E(s.caption[0])}</b><p>${E(s.caption[1])}</p></div>`).join('')}<a href="双语叠屏出处.csv" download>下载逐帧出处与字幕 ↓</a></details>
 </div></section></div><div class="thumbs">${D.cards.map((x,i)=>`<button class="${idx===i?'on':''}" data-card="${i}" title="${E(x.title)}"><img src="${path(x)}" alt=""><span>${E(x.org)}</span></button>`).join('')}</div>
 <div class="card"><div class="bar"><h2>金融专题还可以从哪里看？</h2><a class="push" href="#videos" id="open12">打开全部 12 期 →</a></div>
 <div class="split">${D.quotes.slice(0,2).map(x=>`<section class="rule">${tag('Jane Street')}　<b>${x.speaker}</b><p>${E(x.zh)}</p><small>${E(x.en)}</small><div class="bar">${out(cue(x.url,x.start),stamp(x.start)+' 附近')}${out(x.source,'文字稿')}</div><small>节目视频为播客封面配音频，时间依据文字稿。</small></section>`).join('')}</div></div>`;
 const b=document.querySelector('.chips .on');if(b)b.parentElement.scrollLeft=b.offsetLeft-b.parentElement.offsetLeft-24;
}
function videos(){
 const a=D.episodes,ok=a.filter(t=>t.links.length),links=ok.reduce((n,t)=>n+t.links.length,0);
 root.innerHTML=`<div class="hero"><div class="bar"><h1>视频总库</h1><a href="访谈原话长图.html">原话长图与视频 ↗</a><a class="push" href="访谈视频总索引.csv" download>下载全部 ${a.length} 期链接 ↓</a></div><p>原库 131 期中 114 期有视频，本次另编 12 期金融专题。共 ${ok.length} 期、${links} 个视频入口。其余 ${a.length-ok.length} 期保留节目原页与未匹配原因。</p></div>
 <section class="card" id="results"><div class="bar filters"><input id="q" placeholder="搜嘉宾、机构、主题或节目" aria-label="搜索视频" type="search" value="${E(query)}"><select id="cat" aria-label="视频范围">${options([['fin','金融专题 · 12'],['cards','叠屏用片 · 7'],['all','全部记录 · 143'],['yes','有视频 · 126'],['yt','YouTube'],['bili','哔哩哔哩'],['none','待核视频 · 17']],cat)}</select><select aria-label="节目年份" id="yr">${options([['','全部年份'],...['2026','2025','2024','2023','2022'].map(y=>[y,y])],year)}</select><button id="reset">查看全部</button></div><div id="rows"></div></section>`;list()
}
function list(){
 const xs=D.episodes.filter(x=>{
 const sites=x.links.map(s=>s[0]),y=x.date.startsWith(year),q=query.toLowerCase().trim().split(/\s+/).every(k=>[x.guests,x.title,x.cue,x.show,x.host,x.angle,x.note,...x.links.flat()].join(' ').toLowerCase().includes(k));
 return y&&q&&({fin:x.finance,cards:D.cards.some(c=>c.key===x.id),all:true,yes:sites.length,none:!sites.length,yt:sites.includes('YouTube'),bili:sites.includes('哔哩哔哩')}[cat])});
 const pages=Math.max(1,Math.ceil(xs.length/12)),pg=`<div class="bar pager"><button data-page="-1" ${page<=0?'disabled':''}>上一页</button><small>${page+1} / ${pages}</small><button data-page="1" ${page>=pages-1?'disabled':''}>下一页</button></div>`;
 $('rows').innerHTML=`<div class="bar">${tag(xs.length+' 期')}${pg}<small class="push">章节用于定位，广告与版本差异可能使时间偏移。</small></div>`+(xs.slice(page*12,page*12+12).map(x=>{
 let i=D.cards.findIndex(c=>c.key===x.id);
 return `<div class="entry"><div class="bar">${tag(x.finance?x.type:x.links.length?'原访谈库':'未核到原片',!x.links.length)}<b>${E(x.guests)}</b><small>${E(x.show)}　·　${x.date}</small>${i>=0?`<a class="push" href="#cards=${i}">查看叠屏 →</a>`:''}</div>
 <h3>${E(x.title)}</h3><small>${E(x.cue)}</small>
 <div class="links">${x.sec?out(x.start,'▶ '+stamp(x.sec)):''}${x.links.map(([name,u])=>out(u,name+' 原片')).join('')}${x.links.some(v=>v[1]===x.source)?'':out(x.source,x.finance?'相关出处':'原始节目')}${x.proof&&x.proof!==x.source?out(x.proof,'核查出处'):''}</div>
 <p>${E(x.angle)}</p><small>${E(x.note)}</small></div>`}).join('')||'<p>没有匹配结果。试试「查看全部」。</p>')+(pages>1?pg:'')
}
function panel(){
 const c=D.cards[idx];
 root.innerHTML=`<section class="hero"><h1>这场访谈发生时，能看到哪份财报？</h1><p>先看当时已提交的 SEC 财报，再打开下一期。覆盖 4 家公司、19 个自然季度。单位为百万美元，支出按正数列示。</p></section>
 <section class="card"><div class="bar filters"><label>访谈参照<select id="compare">${options(D.cards.map((x,i)=>[String(i),x.person+'　'+x.date]),String(idx))}</select></label><label>参照公司<select id="ticker">${options(Object.entries(companies),ticker)}</select></label><label>查询日（含当天）<input type="date" id="day" value="${day}" min="2022-01-01" max="2026-12-22"></label><button id="latest" class="push">截至采集日</button></div><small>${out(cue(c.url,c.sec),c.person+' · 原访谈')}　｜　参照公司可切换，无法据此归因给某位嘉宾或某项 AI 业务。</small><div id="point"></div></section>
 <section class="card"><div class="bar"><h2>时点测试 · 112 题</h2><a class="push" href="时点测试题.csv" download>空白题表 ↓</a><a href="时点测试答案.csv" download>对照答案 ↓</a></div>
 <p>7 个节目日期 × 4 家公司 × 4 个指标。每题只认当日及之前的样本内 SEC 10-K 和 10-Q。以下例题固定为本期节目的发布日期，与上方手选查询日独立。</p><div id="quiz"></div>
 <details><summary>怎样独立评测</summary><p>只把空白题表和允许的来源交给被测系统。结果填入状态、百万美元、文件编号三列。涉及两份申报时用 | 分隔编号。未披露题只填状态，另两格留空。严格评分同时检查披露、值和引用，单独统计未披露却给数或给出处的题数。</p><p class="tiny">这 112 题由规则生成，包含共享财报和相同披露窗口。没有在此数据上宣称任何模型得分。</p><a href="radar/filing_quiz.py">查看评分脚本</a></details></section>`;point()
}
function point(){
 const anchor=D.cards[idx],stampDate=anchor.date.split('-').map(Number),q=Math.floor((stampDate[1]-1)/3),target=(stampDate[0]-(q?0:1))+'Q'+(q||4),key=D.panel.find(t=>t.period===target&&t.ticker===ticker),ok=key.filed<=anchor.date;
 $('quiz').innerHTML=`<div class="call"><b>${anchor.date}　·　${E(anchor.person)} 这期节目上线时，能查到 ${ticker} ${target} 的单季现金购建支出吗？</b><details><summary>核对结果</summary><p>${ok?'可以，金额为 '+ml(key.cap)+' 百万美元。':'尚未在限定申报中公开，应留空数值。'} 这一季结束于 ${key.end}，${out(key.refs.cap[0].url,'申报文件')} 提交于 ${key.filed}。</p>${ok?calcQuiz(key):''}</details></div>`;
 function calcQuiz(t){return t.refs.cap.map(x=>out(x.url,x.acc)).join('　减　')}

 const xs=D.panel.filter(x=>x.ticker===ticker).sort((a,b)=>a.filed.localeCompare(b.filed)),seen=xs.filter(x=>x.filed<=day),x=seen.at(-1),next=xs[seen.length];
 const keys={cap:'现金购建支出',ocf:'经营现金流',rev:'营业收入',op:'营业利润'};
 const book=t=>`<div class="numrow">${[['收入',t.rev],['经营现金流',t.ocf],['现金购建支出',t.cap],['经营现金流减购建支出',t.ocf-t.cap]].map(([k,v])=>`<div><small>${k}</small><span class="big">${ml(v)}</span></div>`).join('')}</div>`;
 const calc=t=>`<div class="scroll"><table><thead><tr><th>指标</th><th>本期原数</th><th>减去累计</th><th>单季度</th><th>申报日 / 点击查 SEC</th></tr></thead><tbody>${Object.keys(keys).map(k=>{const [a,b]=t.refs[k];return `<tr><td>${keys[k]}</td><td>${ml(a.v)}</td><td>${b?out(b.url,ml(b.v)):'直接披露'}</td><td><b>${ml(t[k])}</b></td><td>${out(a.url,a.filed)}</td></tr>`}).join('')}</tbody></table></div>`;
 $('point').innerHTML=`<div class="rule"><h2>${companies[ticker]}　·　${x?x.period+'　'+tag('已于 '+x.filed+' 申报'):'此时尚无样本申报'}</h2>${x?book(x)+`<div class="bar">${tag('购建支出 / 收入　'+pct(x.cap/x.rev))}${tag('营业利润率　'+pct(x.op/x.rev))}</div><details><summary>核对该季度公式与原表</summary>${calc(x)}</details>`:''}</div>
 ${next?`<details class="call"><summary>揭晓查询日后第一份财报　·　${next.period}　${next.filed} 才披露</summary>${book(next)}${calc(next)}<small>该数据当时不可见。请仅用于事后核查。</small></details>`:'<p>已到本次采集的最后一期。</p>'}
 <p class="tiny">购建支出按现金流量表的公司整体数据计算，可能包括物流、办公场所等。未计入未付现的租赁资产，不能把整笔支出视为 AI 投资。公司可能早于 SEC 申报日发布业绩。</p>
 <div class="bar rule"><h3>查询日可见的 ${seen.length} 个季度</h3><a href="四家公司季度财报.csv" class="push" download>全部季度 ↓</a><a href="财报取数明细.csv" download>原始取数 ↓</a></div>
 <div class="scroll"><table><thead><tr><th>自然季</th><th>申报日</th><th>收入</th><th>经营现金流</th><th>购建支出</th><th>购建 / 收入</th><th>营业利润率</th></tr></thead><tbody>${seen.reverse().map(t=>`<tr><td>${t.period}</td><td>${out(t.refs.cap[0].url,t.filed)}</td><td>${ml(t.rev)}</td><td>${ml(t.ocf)}</td><td>${ml(t.cap)}</td><td>${pct(t.cap/t.rev)}<div class="scale"><i style="width:${Math.min(100,200*t.cap/t.rev)}%"></i></div></td><td>${pct(t.op/t.rev)}</td></tr>`).join('')}</tbody></table></div><small>横条满格为 50%。自然季度与公司财季可能不同。时间精度为日，日内顺序未知。</small>`
}
function lab(){
 const b=D.lab,opts=[...new Set(D.studies.map(x=>x.category))];
 root.innerHTML=`<div class="hero"><div class="bar"><h1>BGE 全量检索 · 2022 至 2026 年财报</h1><a class="push" href="BGE全量检索.html">打开逐题排名 ↗</a></div><p>对每个问题计算所有候选的向量相似度。每题 356 条财务记录，不按公司、年份或关键词预筛。</p></div>
 <section class="card"><div class="bar"><h2>能不能找齐计算一个季度所需的证据？</h2><a class="push" href="BGE年度评测.csv" download>导出年度结果 ↓</a></div>
 <p>前五名找齐表示所有所需的标注记录都在前五名内。命中任一条只能说明找到部分线索。以下三个题库的候选粒度不同，结果应分别解读。</p>
 <div class="scroll"><table><thead><tr><th>候选内容</th><th>问题 × 候选</th><th>首位命中</th><th>前五任一</th><th>前五找齐</th><th>多份找齐</th></tr></thead><tbody>${b.methods.filter(m=>m.id!=='video').map(m=>`<tr><td>${E(m.name)}</td><td>${m.n} × ${m.bank}</td><td>${m.hit1}</td><td>${m.hit5}</td><td><b>${m.all5} / ${m.n}</b>　${pct(m.all5/m.n)}<div class="scale"><i style="width:${pct(m.all5/m.n)}"></i></div></td><td>${m.multi?m.multi.all5+' / '+m.multi.n:'—'}</td></tr>`).join('')}</tbody></table></div>
 <div class="call"><b>给候选加上自然季度，单份结果改善，双份结果下降。</b><p>单份证据找齐从 96 道增到 193 道。需要两份相减的 108 题，找齐从 11 道降到 5 道。第二版在观察第一版后设计，尚未经过独立测试。</p></div>
 <div class="links"><a href="BGE全量检索.html">查看 BGE 结果</a><a href="BGE全量检索.html#video">按问题找访谈</a><a href="BGE检索说明.md">模型与复算</a><a href="BGE逐题结果.csv" download>逐题明细 ↓</a></div>
 <small>SEC 题依据真实披露构造，使用固定模板。FinanceBench 仅有 168 个标注证据页，FinAgent 为 34 条短摘。评测只统计证据检索，不代表答案正确性或预测能力。</small></section>
 <section class="card"><div class="bar"><h2>12 份研究与机构调查</h2><select class="push" id="studyfilter" aria-label="研究方向">${options([['','全部方向'],...opts.map(k=>[k,k])],labcat)}</select><a href="金融论文与报告.csv" download>导出 ↓</a></div><p>以下为作者或机构报告的结果，含预印本。上方为本地检索实验。</p><div id="papers"></div></section>`;papers();
}
function papers(){
 $('papers').innerHTML=D.studies.map((x,i)=>[x,i]).filter(([x])=>!labcat||x.category===labcat).map(([x,i])=>`<div class="ref"><em>${String(i+1).padStart(2,'0')}</em><div><div class="bar">${tag(x.category)}<small>${E(x.org)}　·　${x.date}</small></div><h3>${out(x.url,x.title)}</h3><p>${E(x.data)}</p><small>${E(x.limit)}</small><div class="call"><b>可做的小实验</b>　${E(x.test)}</div></div></div>`).join('');
}
function navigate(){
 const [key,n]=location.hash.slice(1).split('=');
 current=Object.hasOwn(views,key)?key:'cards';
 if(n&&D.cards[Number(n)])idx=+n;
 $('nav').innerHTML=Object.entries(views).map(([k,x])=>`<a href="#${k}" ${k===current?'class="on" aria-current="page"':''}>${x}</a>`).join('');
 if(current==='panel'){day=D.cards[idx].date;ticker=D.cards[idx].company}
 ({cards,videos,panel,lab})[current]();window.scrollTo(0,0)
}
document.addEventListener('click',ev=>{
 if(ev.target.closest('#open12')){cat='fin';page=0;query=year=''}
 const b=ev.target.closest('button');if(!b)return;
 const a=b.dataset;
 if(a.card!==undefined){idx=+a.card;history.replaceState(null,'','#cards='+idx);cards();window.scrollTo(0,0)}
 if(a.page){page+=+a.page;list();$('results').scrollIntoView()}
 if(b.id==='reset'){page=0;cat='all';query=year='';videos()}
 if(b.id==='latest'){day='2026-12-22';$('day').value=day;point()}
});
document.addEventListener('input',ev=>{if(ev.target.id==='q'){query=ev.target.value;page=0;list()}});
document.addEventListener('change',ev=>{
 const {id,value}=ev.target;
 if(id==='cat'||id==='yr'){if(id==='cat')cat=value;else year=value;page=0;list()}
 if(id==='compare'){idx=+value;day=D.cards[idx].date;ticker=D.cards[idx].company;panel()}
 if(id==='ticker'){ticker=value;point()}
 if(id==='day'){day=value&&value>='2022-01-01'&&value<='2026-12-22'?value:D.cards[idx].date;$('day').value=day;point()}
 if(id==='studyfilter'){labcat=value;papers()}
});
window.addEventListener('hashchange',navigate);navigate();

