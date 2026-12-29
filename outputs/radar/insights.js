
// Each chart reads the same arrays used by the downloadable tables.
const dataTabs={finance:'公司现金流',ideas:'访谈与论文',pulse:'X 互动',feed:'来源贡献',bge:'检索诊断'};
let scope='ALL',measure='net',yr='eq',yr0=2024,minViews=10000,pOrder='density',sourceGroup='',benchGroup='stress',selectedQ=18;
const f2=n=>n==null?'—':n.toFixed(2),fmt=(n,d=2)=>n==null?'—':n.toLocaleString('zh-CN',{minimumFractionDigits:d,maximumFractionDigits:d}),percent=n=>n==null?'—':f2(n)+'%',cash=n=>fmt(n/100),signed=n=>n>0?'+'+fmt(n):fmt(n),
  cells=a=>a.map(v=>`<td>${v}</td>`).join(''),
  tbl=(labels,rs,cls='')=>`<div class="scroll"><table class="analysis-table ${cls}"><thead><tr>${labels.map(s=>`<th>${s}</th>`).join('')}</tr></thead><tbody>${rs.map(row=>`<tr>${cells(row)}</tr>`).join('')}</tbody></table></div>`,
  band=(n,m,caption,c='')=>`<div class="band ${c}"><i style="width:${Math.min(100,100*Math.abs(n)/(m||1))}%"></i><b>${caption}</b></div>`,
  explain=(s,t)=>`<details><summary>${s}</summary><div class="medium">${t}</div></details>`,
  opt=(a,v)=>a.map(([k,t])=>`<option value="${e(k)}" ${String(k)===String(v)?'selected':''}>${e(t)}</option>`).join(''),
  sectionHead=(name,note)=>`<div class="spread"><div><h2>${name}</h2>${note?`<p class="meta">${note}</p>`:''}</div></div>`;
function analysis(k){
 if(!Object.hasOwn(dataTabs,k))k='finance'
 main.innerHTML=`<div id="analysis"><div class="spread"><div><div class="eyebrow">NEXUS　/　数据分析</div><h1>${({finance:'大厂的经营现金流，够不够支付购建支出？',ideas:'访谈能提前发现下一个热门研究方向吗？',pulse:'浏览涨得快，收藏也跟得上吗？',feed:'哪些来源带来的近期材料最多？',bge:'资料变多以后，原来的答案还找得到吗？'})[k]}</h1></div><div class="row">${local('AI数据分析报告.md','深度报告','btn small')}${btn('datajson',k,'导出本页数据 ↓','small')}</div></div><div class="seg datanav">${Object.entries(dataTabs).map(([id,t])=>`<a class="${k===id?'on':''}" href="#analysis/${id}">${t}</a>`).join('')}</div><div id="analysisbody"></div></div>`
 ;({finance:drawMoney,ideas:drawIdeas,feed:drawSources,pulse:drawXData,bge:drawDense})[k]()
}
function graph(qs,k){
 const x=i=>80+i*638/(qs.length-1),vs=qs.map(q=>k==='net'?q.net/100:q.ratio),top=Math.max(...vs,0),low=Math.min(...vs,0),step=Math.max(1,Math.ceil((top-low)/4/(k==='net'?50:5))*(k==='net'?50:5)),max=Math.max(step,Math.ceil(top/step)*step),min=Math.floor(low/step)*step,y=v=>22+(max-v)/(max-min)*186;
 let axes='',series=''
 for(let i=min;i<=max;i+=step)axes+=`<path d="M65 ${y(i)}H744" stroke="${i===0?'#718e86':'#dfe9e5'}" /><text x="56" y="${y(i)+4}" text-anchor="end">${i}</text>`
 vs.forEach((v,i)=>{let color=v<0?'#c55d2b':'#167a69';if(k==='net')series+=`<rect x="${x(i)-12}" y="${Math.min(y(v),y(0))}" width="24" height="${Math.abs(y(v)-y(0))}" rx="3" fill="${color}"/>`
 else series+=`<circle cx="${x(i)}" cy="${y(v)}" r="4" fill="${color}"/>`
 if(i%4===0&&i<vs.length-3||i===vs.length-1)axes+=`<text x="${x(i)}" y="233" text-anchor="middle">${qs[i].q}</text>`
 series+=`<rect x="${x(i)-16}" width="32" height="211" y="3" class="hoverQ" tabindex="0" data-qi="${i}" aria-label="${qs[i].q} ${fmt(v)}"><title>${qs[i].q}　${fmt(v)}</title></rect>`})
 return `<div class="plotwrap"><svg viewBox="0 0 770 244" role="group" aria-label="各季度走势">${axes}${k==='ratio'?`<polyline points="${vs.map((v,i)=>x(i)+','+y(v)).join(' ')}" fill="none" stroke="#167a69" stroke-width="3"/>`:''}${series}</svg></div>`
}
function drawMoney(){
 const f=D.analytics.finance,keys=Object.keys(D.panel),list=keys.filter(s=>s!==scope),latest=f.latest,qs=f.quarters.map((v,i)=>{
 const rows=list.map(t=>D.panel[t][i]),sumK=k=>rows.reduce((a,b)=>a+b[k],0),c=sumK('cash'),o=sumK('ocf'),r=sumK('sales')
 return {q:v.q,cash:c,ocf:o,sales:r,ratio:c/r*100,net:o-c}
 }),n=qs.at(-1),p=qs.at(-5),a=f.audit,neg=qs.filter(r=>r.net<0),ex=scope==='ALL'?'四家公司合计':'剔除 '+scope,amazon=f.companies.find(x=>x.ticker==='AMZN')
 $('#analysisbody').innerHTML=`<div class="grid money"><div class="card">${sectionHead('现金流与购建支出 · '+ex,'自然季度　/　'+(measure==='net'?'经营现金流减现金购建支出，亿美元':'现金购建支出占收入，%'))}
 <div class="opts"><select id="scope" aria-label="剔除公司">${opt([['ALL','四家公司合计'],...keys.map(k=>[k,'剔除 '+k])],scope)}</select>${btn('metric','net','现金差额',measure==='net'?'on':'')}${btn('metric','ratio','购建占比',measure==='ratio'?'on':'')}</div>
 ${graph(qs,measure)}<div id="qdetail" class="tip" style="margin-bottom:0"></div></div>
 <div class="card takeaway"><div class="eyebrow">${n.q}　/　${ex}　·　亿美元</div><div class="bigNum">${cash(n.net)}</div><p>上年同期 ${cash(p.net)}，同比${n.net>p.net?'增加':'减少'} ${cash(Math.abs(n.net-p.net))} 亿美元。</p><div class="line"></div>
 <div class="spread"><small>营业收入同比</small><b>${signed((n.sales/p.sales-1)*100)}%</b></div><div class="spread"><small>现金购建支出同比</small><b>${signed((n.cash/p.cash-1)*100)}%</b></div><div class="spread"><small>购建支出占收入</small><b>${percent(p.ratio)} → ${percent(n.ratio)}</b></div>
 <p class="medium block">${neg.length?`${qs.length} 季中有 ${neg.length} 季差额为负，首次出现在 ${neg[0].q}。`:'样本内无负值。'}${amazon&&scope==='ALL'&&amazon.withoutNet>0&&n.net<0?`剔除亚马逊，末季变成正 ${cash(amazon.withoutNet)} 亿美元。`:''}</p>
 ${btn('exclude',scope==='ALL'?'AMZN':'ALL',scope==='ALL'?'剔除亚马逊再看 →':'回到四家公司','full')}</div></div>
 <div class="card block">${sectionHead('谁贡献了最多新增支出？',latest.priorQ+' 至 '+latest.q+'　·　下表始终展示四家公司，金额为亿美元')}
 <p class="pad">合计经营现金流增加 <b>${cash(latest.ocfDelta)}</b>，现金购建支出增加 <b>${cash(latest.cashDelta)}</b>。两者相减后，差额同比变化 <b>${cash(latest.netDelta)}</b>。</p>
 ${tbl(['公司 / 披露','购建增量占比','本季购建','购建占收入','本季经营现金流','本季差额','剔除后合计差额'],[...f.companies].sort((a,b)=>b.cashDelta-a.cashDelta).map(x=>[link(x.url,x.ticker),band(x.capContribution,100,percent(x.capContribution)),cash(x.cash),percent(x.ratio),cash(x.ocf),`<b class="${x.net<0?'neg':'ok'}">${cash(x.net)}</b>`,cash(x.withoutNet)]))}
 <div class="tip">这些都是公司整体现金购建支出。无法单独归因于 AI，也不能由负差额推断融资困难。这里统一用经营现金流减现金购建支出，不含资产出售回款、融资租赁本金等调整。</div>
 ${explain('核对本季单季口径与公告原表',`<p>按本地 SEC 取数表复算 ${a.terms} 个输入，得到 ${a.rows} 个公司季度的 ${a.values} 个值。其中 ${a.derived} 项需要用累计数相减，以下公式用百万美元。季报披露日可能晚于新闻稿。</p>${tbl(['公司','购建支出','经营现金流','公开材料'],f.companies.map(x=>[x.ticker,e(x.capMath),e(x.ocfMath),[link(x.url,'本期'),x.prevUrl?link(x.prevUrl,'前期'):'',latest.q==='2026Q3'?link(announcements()[x.ticker],'新闻稿'):''].join(' ')]))}<p class="meta">${latest.q==='2026Q3'?'Meta 单季公告的经营现金流是 32,786，本地累计相减为 32,785。两者相差 1 百万美元，合计统一取后者。':''} ${local('财报取数明细.csv','原始分项')}　${local('四家公司季度财报.csv','四公司季度表')}</p>`)}
 ${explain('展开当前组合的 19 季数值',tbl(['自然季','收入','购建','经营现金流','差额','购建占比'],qs.map(q=>[q.q,cash(q.sales),cash(q.cash),cash(q.ocf),cash(q.net),percent(q.ratio)])))}</div>
 <div class="card">${sectionHead('猜中上涨容易，能不能认出未上升的季度？','预测下一季现金购建支出占收入的比例是否严格上升。前 12 季作历史，随后逐季回放。')}
 ${tbl(['规则','命中','升时猜对','未升时猜对','准确率','平衡准确率'],f.rules.map(x=>[x.name,x.hits+'/'+x.n,x.tp+'/'+x.up,x.tn+'/'+x.down,band(x.accuracy,100,percent(x.accuracy)),band(x.balanced??0,100,percent(x.balanced),'sandbar')]))}
 <p class="tip">总猜上升漏掉全部 ${f.rules[0].down} 次未上升。平衡准确率把“上升”和“未上升”两类命中率各算一半。样本内未上升次数很少，多猜对一次就能明显改变排名。</p>
 ${explain('换一个起点，结论还成立吗？',tbl(['起点 → 同一终点','次数','总猜上升','沿用上季','沿用去年同期'],f.windows.map(w=>[w.from+' → '+w.to,w.n,...['up','momentum','season'].map(k=>percent(w[k]/w.n*100))]))+'<p class="meta">这些窗口相互重叠。历史回放没有还原每个时点的所有修订版本。</p>')}
 <a href="#verify">查看逐季结果与前瞻预测 →</a></div>`
 $('#scope').onchange=ev=>{scope=ev.target.value;drawMoney()}
 function detail(i){selectedQ=i;let v=qs[i];$('#qdetail').innerHTML=`<b>${v.q}</b>　差额 ${cash(v.net)} 亿美元　·　购建占比 ${percent(v.ratio)}`}
 detail(Math.min(selectedQ,qs.length-1));document.querySelectorAll('[data-qi]').forEach(el=>{el.onmouseenter=el.onfocus=el.onclick=()=>detail(Number(el.dataset.qi))})
}
function announcements(){return {MSFT:ref('f05').url,AMZN:ref('f04').url,META:ref('f06').url,GOOGL:'https://www.sec.gov/Archives/edgar/data/1652044/000165204426000080/googexhibit991q32026.htm'}}



function drawIdeas(){
 let j=D.analytics.journals,ss=j.series,tests=j.tests[yr],complete=tests.filter(r=>r.end<Number(j.cut.slice(0,4))),i=j.years.indexOf(+yr0),leads=j.pairs.filter(a=>a.lag>0)
 let top=complete.reduce((a,b)=>a+b.top,0),prior=complete.reduce((a,b)=>a+b.prior,0)
 $('#analysisbody').innerHTML=`<div class="card">${sectionHead('热门与升温是两个问题',j.cut+' 题录快照　/　'+num(j.n)+' 条题录中取连续覆盖的 '+j.codes.length+' 刊，共 '+num(j.fixed)+' 条。每次在同一年内比较 8 个方向。')}
 <div class="opts">${btn('weight','eq','各期刊等权',yr==='eq'?'on':'')}${btn('weight','pool','各篇论文等权',yr==='pool'?'on':'')}</div>
 <div class="tip">${complete.length} 个完整窗口，访谈频次的次年排序有 <b>${sum(complete,r=>r.interest>r.carry)} 次</b>超过上年论文排名。每年只选两个方向，访谈预计命中 <b>${fmt(top)}/${complete.length*2}</b> 个前二席位，沿用论文排名命中 <b>${fmt(prior)}/${complete.length*2}</b> 个。并列随机打破，显示期望值。</div>
 ${tbl(['窗口','访谈数','访谈 → 次年占比','上年 → 次年占比','访谈 → 次年增量','逐个去掉方向后的增量相关'],tests.map(r=>[r.year+' → '+r.end+(complete.includes(r)?'':' *'),r.talks,band(r.interest,1,fmt(r.interest,3),r.interest<0?'negative':''),band(r.carry,1,fmt(r.carry,3),'sandbar'),fmt(r.growth,3),fmt(r.low,3)+' 至 '+fmt(r.high,3)]))}
 <p class="meta pad">* 采集年未完结，单列不计入胜场。Spearman 相关从 −1 到 1，同名次取平均。增量为次年与当年方向占比之差。每次去掉一个方向重算八次，展示最小和最大值。</p>
 ${explain('分母和样本如何选？',`<p>${j.codes.join('、')}。每刊等权先算刊内题名命中率再取均值，每篇等权用总命中数除以总题录数。方向由题名词表标注，可多选。访谈来自人工选编，年份、嘉宾及节目覆盖不均。三个历史窗口无法断定访谈没有价值或预测未来投资回报。</p>${local('技术方向逐刊分布.csv','逐刊分子与分母')}　${local('技术方向预测回放.csv','原始回放')}　${local('论文研究方法.md','选题边界') }`)}</div>
 <div class="card"><div class="spread"><h2>哪条线在升温？</h2><select aria-label="访谈起始年" id="yy">${opt(tests.map(x=>[x.year,x.year+' → '+x.end]),yr0)}</select></div>
 <p class="meta">按占比变化排序。最后两列观察扩散范围，避免只盯总篇数。</p>
 ${tbl(['方向','访谈','当年占比','次年占比','变化 / 百分点','篇数','覆盖期刊','至少两篇的期刊'],ss.map(s=>[s.rows[i],s.rows[i+1]]).sort(([a,b],[c,d])=>(d[yr]-c[yr])-(b[yr]-a[yr])).map(([x,y])=>[e(x.topic),x.interviews,percent(x[yr]),percent(y[yr]),band(y[yr]-x[yr],1,signed(y[yr]-x[yr]),y[yr]<x[yr]?'negative':''),x.hits+' → '+y.hits,x.cover+' → '+y.cover,x.double+' → '+y.double]))}
 <p class="tip">建议优先读“篇数增加、至少两篇的期刊也增加”的方向，再查论文是否解决同一个问题。标题热度只能帮你选题。</p></div>
 <div class="card">${sectionHead('采访到底领先了几天？','只比期刊上线日期，容易把已知信息当作预测。')}
 <p>${j.pairs.length} 组对读里，${leads.length} 组访谈早于期刊上线。其中 ${sum(leads,r=>r.early<0)} 组在访谈前已有公开材料。表中正值表示访谈在前，负值表示材料在前。</p>
 ${tbl(['嘉宾与原片','关系','距期刊 / 天','距早期资料 / 天','核对'],leads.map(v=>[link(v.talk,v.name),v.relation,v.lag,v.early??'—',link(v.url,v.status)]))}
 <p class="meta pad">首份可定位材料也未必是首次传播。${local('访谈与论文时间差.csv','查看全部对读和背景证据')}　${local('AI论文与思想追踪.html#tests','原始研究')}</p></div>`
 $('#yy').onchange=ev=>{yr0=Number(ev.target.value);drawIdeas()}
}
function drawXData(){
 let v=D.analytics.x,g=v.groups.find(k=>k.min===minViews),r=v.rows.filter(a=>a.views>=minViews).sort((a,b)=>b[pOrder]-a[pOrder]),m=Math.max(1,...r.map(x=>Math.abs(x.density))),n=Math.max(1,...r.map(x=>x.hourly))
 $('#analysisbody').innerHTML=`<div class="card">${sectionHead('把传播速度与收藏变化分开看',dt(v.stamp)+' UTC　/　'+v.total+' 条留存，'+v.measured+' 条有计数，本轮有 '+v.valid+' 份双快照。区间需为正，且浏览增长、收藏都有读数。')}
 <div class="opts"><small>新增浏览下限</small>${v.groups.map(q=>btn('floor',q.min,num(q.min),q.min===minViews?'on':'')).join('')}<span class="spacer"></span><select id="xpOrder" aria-label="X 排序">${opt([['density','每千新增浏览净收藏'],['hourly','每小时新增浏览'],['views','新增浏览量'],['saves','净增收藏']],pOrder)}</select></div>
 ${g.n?`<div class="tip">${g.n} 条进入比较。每千新增浏览的净收藏中位数为 <b>${f2(g.median)}</b>。${g.overlap==null?'样本不足三条。':`按新增浏览和每千浏览净收藏各取前三，交集 <b>${g.overlap} 条</b>。`} ${g.declines} 条净收藏下降。</div>`:'<div class="tip">本轮没有符合门槛的样本。可降低门槛，或在之后的手动更新中收集第二次读数。</div>'}
 ${tbl(['作者 / 编辑标题','间隔 h','新增浏览','每小时浏览增量','净增收藏','每千浏览净收藏'],r.map(x=>[link(x.url,'@'+x.handle)+`<br><small>${e(x.title||'待精读')}</small>`,f2(x.hours),num(x.views),band(x.hourly,n,num(Math.round(x.hourly))),num(x.saves),band(x.density,m,f2(x.density),x.density<0?'negative':'sandbar')]))}
 <p class="meta pad">净收藏为末次减上次读数，可以是负数。两次快照无法识别新增观看者中谁点了收藏。分母越小，比例越不稳。</p></div>
 <div class="card">${sectionHead('提高门槛，结论稳不稳？','每组单独重排。ρ 衡量新增浏览与净收藏密度的秩相关，分母本身含新增浏览，不能按因果解释。')}
 ${tbl(['浏览增量 ≥','条数','首位','密度中位数','两榜前三重合','ρ'],v.groups.map(q=>[num(q.min),q.n,q.lead?'@'+e(q.lead):'—',f2(q.median),q.overlap??'—',fmt(q.rho,3)]))}
 <p class="tip">选题时，先用浏览速度判断讨论是否活跃，再看收藏变化是否值得做成教程。用不同门槛复核后再做决定。这批样本按公开选编和读取顺序取得，无法代表 X 全站。</p><a href="#pulse">回到帖子与两次读数 →</a></div>`
 $('#xpOrder').onchange=ev=>{pOrder=ev.target.value;drawXData()}
}
function drawSources(){
 let s=D.analytics.source,r=s.rows.filter(v=>!sourceGroup||v.group===sourceGroup),mx=Math.max(1,...s.groups.map(x=>x.recent))
 $('#analysisbody').innerHTML=`<section class="card">${sectionHead('从来源返回数到可定位的近期新增',dt(D.stamp)+' 北京时间　/　按当前去重记录的主来源归属。来源未报错不代表每条材料都独有。')}
 ${stats([[s.raw,'来源合计'],[D.live,'去重后记录'],[s.n,'首次收录'],[s.recent,'有时分且在 72h 内']])}
 <p class="tip">${s.n} 条首次收录里，${s.quoted} 条只有 X 转述时间，${s.n-s.timed-s.quoted} 条精度不足或时间不确定。首页近 72h 还按零时近似计入 ${within.length-s.recent} 条仅有日期的材料。按精确时分，前五个来源贡献 ${s.top5}/${s.recent}。</p>
 ${tbl(['来源组','路数','原始条数','去重归属','首次收录','有时分且近 72h','新增带摘要'],s.groups.map(g=>[e(g.name),g.count,g.raw,g.live,g.n,band(g.recent,mx,num(g.recent)),g.extra]))}
 <p class="meta pad">摘要指记录含 extract 字段。来源限额、节目更新频率和去重优先级不同。低归属数不表示应删除该来源，例如同一访谈的文字稿和视频可能合并。</p></section>
 <section class="card"><div class="spread"><h2>来源明细</h2><select id="srcgrp" aria-label="来源组">${opt([['','全部来源'],...s.groups.map(g=>[g.name,g.name])],sourceGroup)}</select></div><p>存档首次收录只覆盖 ${s.days} 个不同的北京时间日期。按本轮近期材料数排序，尚不能断言谁长期最有效。</p>
 ${tbl(['来源','原始','去重归属','首次收录','精确近 72h','收录延迟中位 h','存档收录天数'],r.map(q=>[link(q.url,q.name),q.raw,q.live,q.n,q.recent,fmt(q.lag,1),q.days]))}
 <p class="meta pad">延迟从来源标注的时间算到本轮快照时刻，仅统计有时分的首次收录，排除 X 转述。它受两次手动更新间隔影响。</p></section>`
 $('#srcgrp').onchange=ev=>{sourceGroup=ev.target.value;drawSources()}
}
function drawDense(){
 let b=D.analytics.bge
 if(!b){$('#analysisbody').innerHTML='<div class="card">缺少扩库实验结果，请运行 radar/bge_analysis.py 再同步页面。</div>';return}
 const a=byid(b.groups,benchGroup),cases=[...a.cases].sort((x,y)=>y.full-x.full)
 $('#analysisbody').innerHTML=`<div class="card">${sectionHead('同一批问题，两种候选库',dt(b.stamp)+' 北京时间　·　'+num(b.pairs)+' 次 BGE 全量比较　·　24 道指定目标题和 7 道开放题')}
 ${b.current?'':'<p class="status">下方为历史快照。运行「重算扩库评测.cmd」再同步当前候选。</p>'}
 ${tbl(['问题组','库','首位命中','前五命中','平均倒数排名'],b.groups.flatMap(g=>['fixed','full','unique'].map(k=>[g.id==='stress'?'低线索':'明确线索',({fixed:'固定 '+b.base,full:'扩展 '+b.n,unique:'按网址合并 '+b.urls})[k],band(g[k].hit1,g[k].n,g[k].hit1+'/'+g[k].n),g[k].hit5+'/'+g[k].n,fmt(g[k].mrr,3)])))}
 <p class="tip">${b.n} 条扩展记录对应 ${b.urls} 个原始网址，逐网址保留最高分后仅 ${b.duplicateImpact} 道指定目标题的名次改变。目标是找回指定材料，排在前面的其他材料也可能更适合回答问题。</p>
 <div class="opts">${btn('bench','stress','低线索改写',a.id==='stress'?'on':'')}${btn('bench','queries','原题',a.id==='queries'?'on':'')}</div>
 ${tbl(['检索问题 / 原目标','固定','扩展','按网址','扩展首位'],cases.map(q=>[e(q.text)+'<br><small>'+link(q.goldUrl,q.goldTitle)+'</small>',q.fixed,`<b class="${q.full>q.fixed?'neg':'ok'}">${q.full}</b>`,q.unique,link(q.topUrl,q.top)]),'widecase')}
 <a href="#search">查看固定库逐题全部分数 →</a></div>
 <div class="card">${sectionHead('专题问题加入人工整理材料后，首位变成了什么？','每题各比较快照与扩展库。最早参考排名指编辑为该专题选定的任意一条参考材料的最高名次。')}
 ${tbl(['专题','只搜快照','扩展首位','最早参考排名'],b.topics.map(t=>[`<a href="#topic/${t.id}">${e(t.name)}</a>`,link(t.feedUrl,t.feedTop),link(t.topUrl,t.top),link(t.refUrl,String(t.firstRef))]),'widecase')}
 <p class="tip">专题问题和编辑材料存在主题重合。这个检查帮助发现漏检，不是独立测试集。看似偏题时，先查快照是否真的收录了想要的原始材料。</p>${local('radar/bge_analysis.json','原始分数矩阵')}</div>`
}
function analysisEvent(a,k){
 switch(a){
 case 'datajson':down('分析-'+k+'-'+D.stamp.slice(0,10)+'.json',JSON.stringify({stamp:D.stamp,data:D.analytics[({pulse:'x',ideas:'journals',feed:'source'})[k]||k],...k==='finance'?{panel:D.panel}:{}},null,2));break
 case 'metric':measure=k;drawMoney();break
 case 'exclude':scope=k;drawMoney();break
 case 'weight':yr=k;drawIdeas();break
 case 'floor':minViews=Number(k);drawXData();break
 case 'bench':benchGroup=k;drawDense();break
 }}

