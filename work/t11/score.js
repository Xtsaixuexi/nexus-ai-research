const storageKey='quotes-choice-11-1';
let memory={votes:[],posts:[]},saved=true,dimension=0,category=0,pair=[],previous=null;
try{let x=JSON.parse(localStorage.getItem(storageKey));if(x&&Array.isArray(x.votes)&&Array.isArray(x.posts))memory=x}catch{saved=false}
function persist(){try{localStorage.setItem(storageKey,JSON.stringify(memory));saved=true}catch{saved=false}}
function exportData(){let a=document.createElement('a');a.href=URL.createObjectURL(new Blob([JSON.stringify(memory,null,2)],{type:'application/json'}));a.download='我的寄语评测.json';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),3000)}
const dim=['共鸣','启发','长期跟踪'],dq=['哪段话更像在说你自己的处境？','哪一段更可能改变你下一步的做法？','单看这句话，半年后你更想再听谁谈这个问题？']
function tally(r){let votes=memory.votes.filter(x=>x.d===dimension&&x.keys.includes(r.key)&&x.win!==''),n=votes.length,w=votes.filter(x=>x.win===r.key).length;return {n,w,rate:(w+1)/(n+2)}}
function newPair(){
 let people=rows.filter(x=>cats[category]===x.theme),vs=memory.votes.filter(x=>x.d===dimension),used=vs.map(z=>z.keys.slice().sort().join(' '));
 let options=[];for(let i=0;i<people.length;i++)for(let j=i+1;j<people.length;j++){
  let a=people[i],b=people[j];if(a.person===b.person)continue;
  let id=[a.key,b.key].sort().join(' '),n=used.filter(t=>t===id).length,count=vs.filter(z=>z.keys.includes(a.key)||z.keys.includes(b.key)).length;
  options.push([10000*n+count+Math.random(),a,b])
 }
 options.sort((a,b)=>a[0]-b[0]);pair=options[0].slice(1);if(Math.random()<.5)pair.reverse();previous=null
}
function blind(){
 if(!pair.length)newPair()
 let scores=rows.filter(r=>r.theme===cats[category]).map(r=>({...r,...tally(r)})).filter(r=>r.n).sort((a,b)=>b.rate-a.rate||b.n-a.n)
 root.innerHTML=`<div class="row"><h1>先听这句话，再看是谁说的</h1><button class="push" id="dump">导出我的记录</button></div>
 <p class="lead">每次比较同一主题下的两段中文，选择后才显示姓名、英文原文与出处。个人偏好只保存在本浏览器。${saved?'':'浏览器未开放本地存储，请在退出前导出。'}</p>
 <div class="tools"><select id="dim">${options(dim,dim[dimension])}</select><select id="theme">${options(cats,cats[category])}</select><span class="muted push">已做 ${memory.votes.length} 次选择，含跳过</span></div>
 <h2>${dq[dimension]}</h2>
 <div class="grid two">${pair.map((r,i)=>`<div class="versus ${previous?.win===r.key?'won':''}"><b class="k">${i?'B':'A'}　/　${r.theme}</b><blockquote>${e(r.zh)}</blockquote>${previous?`<h3>${e(r.cn)} · ${r.year}</h3><small>${e(r.occasion)}</small>${r.lang==='英文'?`<p style="font:18px/1.5 Georgia;margin-top:12px">${e(r.quote)}</p>`:''}<p class="muted" style="margin-top:12px">${e(r.ask)}</p>${refLinks(r)}`:`<button data-win="${i}" class="primary">选 ${i?'B':'A'}</button>`}</div>`).join('')}</div>
 <div class="tools">${previous?'<button class="primary" id="advance">下一组 →</button><button id="undo">撤销这次选择</button>':'<button data-win="-1">难分高下，跳过</button>'}</div>
 <details ${previous?'open':''}><summary>我的${cats[category]}榜 · 按${dim[dimension]}比较</summary>
 <p class="muted">只统计有明确选择的对局。平滑偏好值为（胜出次数＋1）÷（参选次数＋2）。每段不足 3 次时标为样本少。结果反映当前读者的偏好，不等同于受众效果。</p>
 <div class="table"><table><tr><th>发言人 / 片段</th><th>胜出 / 参选</th><th>平滑偏好</th></tr>${scores.map(x=>`<tr><td><a href="#quotes/${x.key}">${x.cn}　${x.key}</a></td><td>${x.w} / ${x.n}</td><td>${Math.round(x.rate*100)}% ${x.n<3?'· 样本少':''}</td></tr>`).join('')}</table></div>${scores.length?'':'还没有可排名的选择。'}</details>
 <details id="published"><summary>发布后复盘 · 第 7 天的真实数据</summary><p class="muted">手工记录同一时间窗的数据。分母用播放量，完播和收藏分别比较。不同发布时间、账号体量和封面都会影响结果。请勿把差异直接归因于发言人。</p>
 <form id="post" class="tools"><select name="item">${stories.map(r=>`<option value="${r.num}">${r.num} · ${e(r.title)}</option>`).join('')}</select><input name="day" type="date" required aria-label="发布日期" title="发布日期"><input name="views" type="number" min="1" required placeholder="播放量"><input type="number" min="0" name="finish" required placeholder="完播次数"><input type="number" min="0" name="likes" required placeholder="收藏数"><button>记录</button></form><div id="postError"></div>
 <div class="table"><table><tr><th>选题</th><th>发布日期</th><th>播放量</th><th>完播率</th><th>千次播放收藏</th><th></th></tr>${memory.posts.map((x,i)=>`<tr><td>${x.item} · ${e(stories[+x.item-1].title)}</td><td>${e(x.day)}</td><td>${x.views}</td><td>${(100*x.finish/x.views).toFixed(1)}%</td><td>${(1000*x.likes/x.views).toFixed(1)}</td><td><button data-remove="${i}">移除</button></td></tr>`).join('')}</table></div></details>`;
 $('dump').onclick=exportData;$('theme').onchange=()=>{category=$('theme').selectedIndex;newPair();blind()};$('dim').onchange=()=>{dimension=$('dim').selectedIndex;newPair();blind()}
 for(let button of root.querySelectorAll('[data-win]'))button.onclick=()=>{previous={keys:pair.map(x=>x.key),d:dimension,dim:dim[dimension],win:pair[+button.dataset.win]?.key||'',at:new Date().toISOString()};memory.votes.push(previous);persist();blind()}
 if(previous){$('advance').onclick=()=>{newPair();blind()};$('undo').onclick=()=>{memory.votes.pop();previous=null;persist();blind()}}
 function reopen(){persist();blind();$('published').open=true;$('published').scrollIntoView()}
 $('post').onsubmit=ev=>{ev.preventDefault();let data=Object.fromEntries(new FormData(ev.target));for(let a of ['views','finish','likes'])data[a]=Number(data[a]);if(data.finish>data.views||data.likes>data.views){$('postError').textContent='请核对数据，完播或收藏次数超过播放量。';return}if(memory.posts.some(x=>x.item===data.item&&x.day===data.day)){$('postError').textContent='同一天的这条作品已经记录过，请先移除旧数据。';return}memory.posts.push(data);reopen()}
 root.querySelectorAll('[data-remove]').forEach(b=>b.onclick=()=>{if(confirm('移除这条手填的发布数据？')){memory.posts.splice(+b.dataset.remove,1);reopen()}})
}
function evaluate(){
 function metric(field,k){return tests.filter(x=>x[field]<=k).length}
 function mrr(field){return (tests.reduce((n,x)=>n+1/x[field],0)/tests.length).toFixed(3)}
 root.innerHTML=`<div class="row"><h1>读者的困惑，能找到哪段话？</h1><a class="push" href="寄语检索全量结果.csv" download>下载 804 行排名 ↓</a></div>
 <p class="lead">用 12 个具体困惑检索全部 67 段中文。每段都用 BGE 中文向量计算余弦相似度。两轮各做 804 次比较，保留所有候选结果。参考项由 AI 按语义事先标注，尚未经过独立人工复核。</p>
 <div class="stats"><div><small>首位命中</small><b>${metric('rank',1)} → ${metric('vRank',1)} / 12</b></div><div><small>前五命中</small><b>${metric('rank',5)} → ${metric('vRank',5)} / 12</b></div><div><small>平均倒数排名</small><b>${mrr('rank')} → ${mrr('vRank')}</b></div><div><small>排名提升 / 持平 / 下降</small><b>${[1,0,-1].map(i=>tests.filter(x=>Math.sign(x.rank-x.vRank)===i).length).join(' / ')}</b></div></div>
 <h2>给原话补一行语境，哪些题受益？</h2>
 <p class="lead">第二轮追加出处语境或旧图集的编辑标题。查询与候选数保持一致，未加入姓名字段、后续提问或参考标签。语境可能含有人名。此对照在看过首轮结果后追加，只用于发现问题。</p>
 <div class="table"><table><thead><tr><th>读者提问</th><th>只看原话</th><th>加语境</th><th>加语境后排第一</th><th>参考答案</th></tr></thead><tbody>${tests.map((q,i)=>`<tr><td class="q"><a href="#explain" data-q="${i}">${e(q.q)}</a></td><td>第 ${q.rank}</td><td>第 ${q.vRank}</td><td>${e(by(q.reviews[0][0]).cn)}</td><td>${q.targets.map(k=>`<a href="#quotes/${k}">${e(by(k).cn)}</a>`).join('、')}</td></tr>`).join('')}</tbody></table></div>
 <div class="box" id="explain"></div><details><summary>如何读这些分数</summary><p>同一题可以对应多个参考片段，取第一个命中项的名次。平均倒数排名是所有题的倒数名次均值。其他排名靠前的片段也可能有价值。语义近邻只能提供对照阅读线索，不能据此断定人物相识、发生过引用或作出过可靠预测。主题和问题由编辑选定，未实际发布的稿件没有传播数据。</p></details>`
 function detail(q){$('explain').innerHTML=`<h2>${e(q.q)}</h2><p>参考理由　${e(q.why)}</p><div class="grid two">${[q.hits,q.reviews].map((ls,i)=>`<div><h3 style="margin-top:15px">${i?'加语境':'只看原话'} · 前三</h3>${ls.slice(0,3).map(([k,f])=>`<p style="margin:10px 0"><a href="#quotes/${k}">${q.targets.includes(k)?'✓ ':''}${e(by(k).cn)} · ${f.toFixed(3)}</a><br>${e(by(k).zh)}</p>`).join('')}</div>`).join('')}</div>`}
 detail(tests[2]);root.querySelectorAll('[data-q]').forEach(a=>a.onclick=ev=>{ev.preventDefault();detail(tests[+a.dataset.q]);$('explain').scrollIntoView({block:'center'})})
}
window.addEventListener('hashchange',enroll);enroll()
