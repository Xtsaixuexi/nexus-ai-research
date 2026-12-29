'use strict';
const $=id=>document.getElementById(id),{summary:S,data:D}=JSON.parse($('raw').textContent),root=$('app'),M=Object.fromEntries(S.methods.map(m=>[m.id,m]));
const E=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c])),n=x=>x.toLocaleString('en-US'),pct=(a,b)=>(100*a/b).toFixed(1)+'%',tag=x=>`<span class="pill">${E(x)}</span>`,ext=(u,title)=>/^https:\/\//.test(u||'')?`<a href="${E(u)}" target="_blank" rel="noopener">${E(title)} ↗</a>`:E(title);
if(location.protocol==='http:'){const home=document.querySelector('.home');home.href='#home';home.textContent='检索首页';document.querySelector('.brand').href='#home'}
const nav={home:'年度对比',rank:'逐题排名',video:'访谈搜索',live:'自由提问'},live=location.protocol==='http:'&&location.hostname==='127.0.0.1';
const opts=(ps,s)=>ps.map(([v,t])=>`<option value="${E(v)}" ${String(s)===String(v)?'selected':''}>${E(t)}</option>`).join('');
let pool='cal',index=D.cal.items.findIndex(a=>a.id==='2026Q2-MSFT-cap'),group='',subset='',pg=0,custom=null,lastQuery='',livePool='cal';
const totals=(x,label)=>`<div class="measure"><small>${label}</small><b>${x}</b></div>`;
const marker=(x,y,w)=>`<div class="nm ${w?'a':''}">${x} / ${y}　<b>${pct(x,y)}</b><div><i style="width:${pct(x,y)}"></i></div></div>`;
function home(){
 const a=M.sec,c=M.cal;
 root.innerHTML=`<section class="hero"><div><h1>查财报，BGE 能找对季度吗？</h1><p>2022–2026　·　4 家公司　·　304 个单季问题。每题与 356 条 SEC 财务记录逐一计算余弦相似度。只改变日期写法，比较前五名能否找齐全部证据。</p></div><div class="bar"><div><small>单版全量比较</small><strong>${n(a.pairs)}</strong></div><div><small>两版合计</small><strong>${n(a.pairs*2)}</strong></div></div></section>
 <section class="card"><div class="bar"><h2>单份证据与双份证据，结果相反</h2><button class="primary push bigtn" data-jump="2026Q2-MSFT-cap">看微软错季案例 →</button></div>
 <div class="numbers">${totals('107 / 304','原始日期 · 找齐')+totals('198 / 304','标出季度 · 找齐')+totals('99 题','从未找齐到找齐')+totals('8 题','从找齐到未找齐')}</div>
 <div class="scroll section"><table><thead><tr><th>查询所需证据</th><th>题数</th><th>原始日期 · 找齐率</th><th>加注自然季度 · 找齐率</th><th>净变化</th></tr></thead><tbody>
 ${[['单份可直取',a.single,c.single],['两份需相减',a.multi,c.multi],['全部题目',a,c]].map(([k,x,y])=>`<tr><td><b>${k}</b></td><td>${x.n}</td><td>${marker(x.all5,x.n,true)}</td><td>${marker(y.all5,y.n)}</td><td class="${y.all5<x.all5?'criterion':'em'}"><b>${y.all5>x.all5?'+':''}${y.all5-x.all5} 题</b></td></tr>`).join('')}</tbody></table></div>
 <div class="call"><b>季度标签帮助定位直接披露的数值，却容易漏掉前期累计值。</b><p>单季差额要同时拿到两条记录。举例说，微软 2026 年自然第二季度是它的第四财季，需用全年值减前三财季累计。前一期证据可能因为标的是另一季度而被排到后面。这个解释仍需独立验证。</p></div>
 <small>问题由模板生成。两版都使用中文 BGE-small v1.5，候选只有快照中的结构化财务记录。加注版是在看到原始结果后设计的，属于探索性对照。</small></section>
 <section class="card"><div class="bar"><h2>按问题里的自然年份分组</h2><a href="BGE年度评测.csv" download class="push">下载年度结果 ↓</a></div><p>点击年份看该年问题。每年都在同一个跨年候选库里查找，年份只用于展示结果。</p><div class="scroll"><table><thead><tr><th>自然年</th><th>题数</th><th>原始日期 · 找齐</th><th>加注季度 · 找齐</th><th>加注后首位命中</th><th>加注后前五命中任一</th></tr></thead><tbody>${Object.keys(c.years).reverse().map(y=>{let u=a.years[y],v=c.years[y];return `<tr><td><button class="link" data-year="${y}">${y}${y==='2026'?' *':''} →</button></td><td>${v.n}</td><td>${marker(u.all5,u.n,true)}</td><td>${marker(v.all5,v.n)}</td><td>${v.hit1}</td><td>${v.hit5}</td></tr>`}).join('')}</tbody></table></div><p class="tiny">* 2026 年覆盖第一至第三自然季度。检索包含后续申报的记录，不能将这些成绩解释为当时的预测能力。</p></section>
 <section class="card"><div class="bar"><h2>全量计算核对表</h2><a class="push" href="#rank">逐题检查 →</a></div><p>每条候选都参与打分。多段长页取最高段分数，只占一个排名。以下题库和候选难度不同，请分别解读。</p>
 <div class="scroll"><table><thead><tr><th>语料</th><th>问题 × 候选</th><th>逐对得分</th><th>实际向量点积</th><th>前五命中任一</th><th>前五找齐</th><th>MRR</th></tr></thead><tbody>${S.methods.map(m=>`<tr><td><button class="link" data-pool="${m.id}">${m.name} →</button></td><td>${m.n} × ${m.bank}</td><td>${n(m.pairs)}</td><td>${n(m.dots)}</td><td>${m.hit5??'—'}</td><td>${m.all5??'—'}</td><td>${m.mrr?.toFixed(3)??'—'}</td></tr>`).join('')}</tbody></table></div>
 <details><summary>为什么比较次数和点积次数不同？</summary><p>总计 ${n(S.pairs)} 个问题与候选配对、${n(S.dots)} 次向量点积。FinanceBench 的 168 个标注页共拆成 355 段，段长上限 448 词元，段间重叠 64 词元。每条问题和所有段都进行点积，再按页取最大值。MRR 是第一个正确候选排名倒数的平均值。</p><p>原始模型使用 ${ext('https://huggingface.co/BAAI/bge-small-zh-v1.5','BGE 中文版')} 和 ${ext('https://huggingface.co/BAAI/bge-small-en-v1.5','BGE 英文版')}。中文推理采用 ${ext('https://huggingface.co/Xenova/bge-small-zh-v1.5','Xenova 的 ONNX 转换')}。归一化后计算完整矩阵，按得分降序，同分按固定的候选顺序。</p></details></section>`;
}
function ranked(key,i){
 const d=D[key],q=d.items[i],s=d.scores[i],gold=q.gold||[],ord=s.map((v,j)=>j).sort((a,b)=>s[b]-s[a]||a-b),ranks=gold.map(g=>1+ord.findIndex(j=>d.bank[j].id===g));
 return {q,s,ord,gold,ranks,bank:d.bank}
}
function routeRank(k,i=0,y='',filter=''){
 pool=k;index=i;group=y;subset=filter;pg=0;const hash=k==='video'?'#video':'#rank';
 if(location.hash===hash)render();else location.hash=hash
}
function rank(){
 let d=D[pool],isVideo=pool==='video',sec=['cal','sec'].includes(pool);
 const rows=d.items.map((q,i)=>({q,i})).filter(({q,i})=>{
 if(group&&String(q.year)!==group)return false;
 if(!subset)return true;
 let last=Math.max(...ranked(pool,i).ranks);
 return subset==='multi'?q.gold.length>1:subset==='single'?q.gold.length===1:subset==='miss'?last>5:subset==='hit'?last<=5:subset==='lost'?Math.max(...ranked('sec',i).ranks)<=5&&Math.max(...ranked('cal',i).ranks)>5:false});
 const ps=isVideo?['video']:['sec','cal','fb','fa'];
 root.innerHTML=`<div class="bar"><h1>${isVideo?'用研究问题找访谈':'逐题检查候选排名'}</h1><a class="push" href="#live">输入新问题 →</a></div>
 <div class="tabs">${ps.map(k=>`<button data-pool="${k}" class="${pool===k?'on':''}">${M[k].name}</button>`).join('')}</div>
 <section class="card"><div class="bar"><h2>${isVideo?'12 个示例问题':M[pool].name}</h2><small class="push">${d.stats.dimension} 维　·　每题打分 ${d.bank.length} 条　·　${d.stats.chunks} 次点积</small></div>
 <p class="med">${isVideo?'覆盖 2022–2026 年 143 期节目，按节目标题、嘉宾、章节和研究问题编码。没有人工相关性标签，结果供发现材料。':sec?'两版使用相同的问题和财务记录。绿色表示取数所需的原始证据，其他候选即使分数更高也不等于正确。':pool==='fb'?'按主文档名称中的报告年分组，实际跨度 2015–2024 年。只在标注页之间排序，未加入文件名或其他非正文信息。':'34 个事实问题均询问 2024 财年。部分证据来自后来报告的对比栏。短摘可能缺少公司名，只评估能否找到对应短摘。'}</p>
 ${isVideo?'':`<div class="selectbar"><select id="year" aria-label="问题年份">${opts([['','全部年份'],...Object.keys(M[pool].years).reverse().map(y=>[y,y])],group)}</select><select id="subset" aria-label="证据与结果筛选">${opts([['','全部结果'],['single','单份证据'],['multi','多份证据'],['hit','前五已找齐'],['miss','前五未找齐'],...(sec?[['lost','加季度后漏检']]:[])],subset)}</select><b>${rows.length} 题</b></div>`}
 <div id="pick"></div><div id="case"></div></section><section id="results" class="card results"></section>`;
 if(!rows.length){$('pick').innerHTML='<p>该组没有结果，换一个分组试试。</p>';$('results').hidden=true;return}
 if(!rows.some(r=>r.i===index))index=rows[0].i;
 $('pick').innerHTML=`<select id="question" class="qpick" aria-label="选择问题">${opts(rows.map(({q,i})=>[i,q.id+'　'+(q.text||q.company+' · '+q.year)]),index)}</select>`;
 const {q,ranks,gold,bank}=ranked(pool,index),ok=Math.max(...ranks)<=5;
 const v=sec?(pool==='sec'?'cal':'sec'):'';
 $('case').innerHTML=`<div class="qbox"><h3>${E(q.text||q.id+' · '+q.company)}</h3>${isVideo?'':`<div class="bar section">${tag(ok?'前五找齐':'前五未找齐')}<b>标注排名　${ranks.join('、')}</b>${v?`<button class="tinybtn" data-compare="${v}">切换到${M[v].name}　${ranked(v,index).ranks.join('、')} 名</button>`:''}</div>
 ${sec?`<p>取数公式　${gold.map(g=>{let a=bank.find(x=>x.id===g);return ext(a.url,n(a.val))}).join(' − ')}${gold.length===2?' = '+n(q.answer):''}　百万美元　·　证据齐备日 ${q.filed}</p>`:`<small>题目及正文请到 ${ext(pool==='fb'?'https://github.com/patronus-ai/financebench':'https://huggingface.co/datasets/finagent-benchmark/finagent-benchmark','原数据集')} 按编号核查。</small>`}
 <details><summary>展开标注证据</summary>${gold.map((id,j)=>{const c=bank.find(x=>x.id===id);return `<p>第 ${ranks[j]} 名　${ext(c.url,c.text||c.id)}</p>`}).join('')}</details>`}</div>`;
 drawPage();
}
function drawPage(){
 let liveView=location.hash==='#live';const {bank,gold,s,ord}=liveView?custom:ranked(pool,index);
 const pages=Math.ceil(ord.length/10);pg=Math.min(pg,pages-1);
 const positions=ord.slice(pg*10,pg*10+10);
 $('results').innerHTML=`<div class="bar"><h2>所有候选 · ${ord.length} 条</h2><small>按完整精度排序，显示 6 位小数</small><div class="bar push"><button class="tinybtn" data-page="-1" ${pg===0?'disabled':''}>上一页</button>${pg+1} / ${pages}<button class="tinybtn" data-page="1" ${pg+1===pages?'disabled':''}>下一页</button></div></div>
 <div class="scroll"><table class="ranks"><thead><tr><th>名次</th><th>候选内容或原始编号</th><th>余弦分数</th></tr></thead><tbody>${positions.map((j,i)=>{const x=bank[j];return `<tr class="${gold.includes(x.id)?'focus':''}"><td>${pg*10+i+1}</td><td>${gold.includes(x.id)?tag('标注')+' ':''}${x.title?ext(x.url,x.guest+' · '+x.title):E(x.text||x.id)}${x.title?`<small>${x.date} · ${x.video?'视频可用':'文字或音频入口'}</small>`:x.url?`<small>${x.date}　${ext(x.url,'原表')}</small>`:''}</td><td>${s[j].toFixed(6)}</td></tr>`}).join('')}</tbody></table></div>`
}
function liveView(){
 root.innerHTML=`<div class="hero"><div><h1>输入问题，逐条计算 BGE 相似度</h1><p>中文用来查近年财务记录和访谈，英文用来查原始英文题库。问题在本机编码。</p></div></div><section class="card">${live?`<form id="form"><div class="selectbar"><select aria-label="候选库" id="which">${opts(Object.entries(M).map(([k,m])=>[k,m.name+' · '+m.bank]),livePool)}</select><input type="search" required id="query" class="livearea" aria-label="输入新问题" maxlength="500" value="${E(lastQuery)}" placeholder="例如　微软 2026 年第二季度的营业利润是多少？"><button class="primary" type="submit">全量计算</button></div></form><div id="status" role="status"><p>首次加载模型可能需要几秒钟。</p></div>`:`<h2>在本机运行新问题</h2><p>当前是离线快照，可以查阅每道已跑问题的所有分数。若要自己输入问题，请双击同目录中的 <b>启动BGE检索.cmd</b>。启动后会在本机浏览器打开问答页，关闭命令窗口即可停止。</p><p>当前工作区已有中英文模型。移到新设备后请按<a href="BGE检索说明.md">复算说明</a>准备模型。完整包不包含模型权重。</p><div class="bar"><a href="#video">先看访谈搜索样例 →</a><a href="#rank">检查一笔财报 →</a></div>`}</section><section id="results" hidden class="card results"></section>`;
 if(!live)return;
 $('form').onsubmit=async ev=>{
 ev.preventDefault();const form=ev.currentTarget,q=$('query').value.trim();if(!q||form.querySelector('button').disabled)return;
 livePool=$('which').value;lastQuery=q;form.querySelector('button').disabled=true;
 const msg=$('status'),area=$('results');area.hidden=true;msg.textContent='正在计算所有候选…';
 try{const res=await fetch('./ask',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({query:q,pool:livePool})});
 const z=await res.json();if(!res.ok)throw Error(z.error);if(!form.isConnected)return;
 custom={bank:z.rows,s:z.rows.map(x=>x.score),ord:z.rows.map((x,i)=>i),gold:[]};pg=0;area.hidden=false;msg.textContent='已与全部 '+z.rows.length+' 条候选逐一比较。相似度只用于定位材料，不代表答案正确。';drawPage();
 }catch(ex){msg.textContent='未能完成计算。'+ex.message}finally{form.querySelector('button').disabled=false}
 }
}
function render(){
 const key=location.hash.slice(1),v=Object.hasOwn(nav,key)?key:'home';
 $('nav').innerHTML=Object.entries(nav).map(([k,label])=>`<a href="#${k}" class="${k===v?'on':''}">${label}</a>`).join('');
 if(v==='video'&&pool!=='video'){pool='video';index=0;subset=group='';pg=0}
 if(v==='rank'&&pool==='video'){pool='cal';index=0;subset=group='';pg=0}
 ({home,rank,video:rank,live:liveView})[v]();window.scrollTo(0,0)
}
document.addEventListener('click',ev=>{let b=ev.target.closest('button');if(!b)return;let a=b.dataset;
 if(a.jump)routeRank('cal',D.cal.items.findIndex(x=>x.id===a.jump));
 if(a.year)routeRank('cal',0,a.year);
 if(a.pool)routeRank(a.pool);
 if(a.compare){pool=a.compare;pg=0;subset='';rank()}
 if(a.page){pg+=Number(a.page);drawPage();$('results').scrollIntoView()}
});
document.addEventListener('change',ev=>{const {id,value}=ev.target;if(!['question','year','subset'].includes(id))return;
 if(id==='year')group=value;if(id==='subset')subset=value;if(id==='question')index=Number(value);pg=0;rank()});
window.addEventListener('hashchange',render);render();
