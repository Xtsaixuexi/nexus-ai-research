function lab(){
 const b=D.lab,opts=[...new Set(D.studies.map(x=>x.category))];
 root.innerHTML=`<div class="hero"><h1>只看文件名，能找对多少财报证据？</h1><p>FinanceBench 公开子集　/　${b.questions} 题　·　${b.companies} 家公司　·　${b.documents} 份报告　·　${b.pages} 个已标注证据页</p></div>
 <section class="card"><div class="bar"><h2>同一批问题，四种检索方法</h2><a href="radar/financebench.py" download class="push">复算脚本 ↓</a>${out(b.source,'原始数据')}</div>
 <p>只从问题文本提取查询词。前五页中找到任意一个标注页算命中，涵盖所需的全部标注页才算找齐。</p><div class="scroll"><table><thead><tr><th>方法</th><th>首页命中</th><th>前五命中</th><th>前五找齐</th><th>多页题找齐</th><th>MRR</th></tr></thead><tbody>${[0,1,3,2].map(i=>{let m=b.methods[i];return `<tr class="${i===2?'pick':''}"><td>${E(m.name)}</td><td>${m.hit1} / ${m.n}</td><td><b>${m.hit5} / ${m.n}</b>　${pct(m.hit5/m.n)}<div class="scale"><i style="width:${pct(m.hit5/m.n)}"></i></div></td><td>${m.all5} / ${m.n}</td><td>${m.multi.all5} / ${m.multi.n}</td><td>${m.mrr.toFixed(3)}</td></tr>`}).join('')}</tbody></table></div>
 <div class="call"><b>先分清公司和报告期，再衡量读懂正文的贡献。</b><p>只靠文件名就命中 119 题。加入 BM25 正文检索后净增 20 题，但两种方法在 35 道多页题中都找齐了 32 题。每份财报平均只有 2 个候选页，定位文件本身已经解决了一大部分任务。</p></div><p>${E(b.limit)} 方法设计时已经看过样本，尚无独立测试集。</p>
 <details><summary>实验规则、误例和复核入口</summary><p>${E(b.protocol)}</p><p>${E(b.metrics)}</p>${b.methods.map(m=>`<p class="tiny">${E(m.name)}　·　漏检示例　${E(m.misses.slice(0,3).join('、'))}</p>`).join('')}<a href="radar/financebench.json">实验记录 ↗</a></details>
 <div class="rule"><b>下一步可以实测的三个问题</b><p>① 换成整本财报后，前五页能否找齐证据？　② 放入同公司上季和去年同期的表格，模型会不会取错列？　③ 目标季尚未公布时，它会不会说证据不足？</p></div></section>
 <section class="card"><div class="bar"><h2>12 份研究与机构调查</h2><select class="push" id="studyfilter" aria-label="研究方向">${options([['','全部方向'],...opts.map(k=>[k,k])],labcat)}</select><a href="金融论文与报告.csv" download>导出 ↓</a></div><p>以下为各文作者或机构报告的结果，含预印本。上方的检索实验为本地复算。</p><div id="papers"></div></section>`;papers();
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
