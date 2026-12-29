
const events24=()=>D.events.filter(x=>Date.parse(x.at)>Date.parse(D.asof)-86400000);
function matchTalk(x){return x.match||cache.talks.find(t=>[t.url,t.alt].filter(Boolean).some(u=>[x.url,x.alt].filter(Boolean).map(VB.linkKey).includes(VB.linkKey(u))))?.id}
function feed(){
 let opts={casts:['全部','关注相关','待核对','已入榜','播客','视频'],signals:['全部','关注相关',...Object.keys(D.ideas)],events:['全部','近 24 小时','本轮','状态与关联','新增','补录','变更','补充来源','日常维护'],xrows:['全部']};
 let desc={casts:'节目页、原始音频和 YouTube 长视频线索可能重合。核实嘉宾、节目和原文后手动评分。',signals:'最近 7 个自然日按标题关键词匹配，排除明显维护项。转载、技术提案和实测证据需要分别判断。',events:'最近 30 天内各次手动采集观察，最多 3,000 次。时间指发现时间，暂未采集的时段不推断为无变化。',xrows:'来自公开通讯的引用。时间和标题属于引用文章，未登录 X 或读取完整原帖。'};
 const watched=x=>db.pins.some(s=>{
   const [m,...rest]=s.split(':'),id=rest.join(':'),a=cache[m].find(t=>t.id===id);
   if(!a)return false;
   if(tab==='signals')return x.ids.some(k=>m==='idea'?id===k:(a.xs||[a]).some(t=>t.topicID===k));
   if(tab!=='casts')return false;
   if((a.xs||[a]).some(t=>t.id===matchTalk(x)))return true;
   return ['guests','hosts'].includes(m)&&VB.norm(x.title+' '+x.summary).includes(VB.norm(a.title))
 });
 const passes=x=>filter==='全部'||(filter==='关注相关'?watched(x):tab==='casts'?(filter==='待核对'?!matchTalk(x):filter==='已入榜'?!!matchTalk(x):x.kind===filter):tab==='signals'?x.ids.includes(filter):filter==='近 24 小时'?events24().includes(x):filter==='本轮'?x.stamp===D.stamp:filter==='状态与关联'?['状态','关联'].includes(x.type):filter==='日常维护'?x.noise:filter===x.type&&!x.noise);
 rows=D[tab].map((x,i)=>({...x,id:String(i),pass:passes(x)})).filter(x=>x.pass&&matches([x.title,x.summary,x.source,x.url,x.ref,x.extra,...(x.ids||[]).map(k=>D.ideas[k][0])].join(' ')));
 if(!rows.some(x=>x.id===sel))sel=rows[0]?.id||'';
 let left=`<div class="paneTop"><div class="row">${btn('查看历年播客目录 · '+D.programs.rows.length+' 条 →','mode','library','text')}</div><div class="row bar gap">${Object.entries(tabs).map(([k,t])=>btn(t,'tab',k,k===tab?'on':'')).join('')}</div><p>${desc[tab]}${filter==='关注相关'?(tab==='casts'?' 按已关注节目的关联记录或人物全名匹配，提到某人不代表他在场。':' 按关注项对应的技术方向筛选。'):''}</p><div class="row gap"><b>${rows.length} 条</b>${opts[tab].length>1?`<select id="filter" aria-label="筛选线索">${opts[tab].map(k=>`<option value="${k}" ${k===filter?'selected':''}>${D.ideas[k]?.[0]||k}</option>`).join('')}</select>`:''}${btn('＋ 录入对话','new','','push')}</div></div>`;
 const tag=x=>tab==='casts'?matchTalk(x)?'已入榜':'待核对':tab==='signals'?x.ids.map(k=>D.ideas[k][0]).join(' · '):tab==='events'?x.type+(x.noise?' · 维护':''):'引用';
 for(const x of rows)left+=`<button data-act="select" data-id="${x.id}" class="feedrow ${sel===x.id?'sel':''}">${label(tag(x),!!x.noise||tag(x)==='待核对')} <small>${e(x.at?.slice(5,16).replace('T',' ')||x.date?.slice(0,10))} · ${e(x.source)}</small><b>${e(x.title)}</b></button>`;
 let x=rows.find(x=>x.id===sel),right='';
 if(!x)left+=empty('没有匹配的线索','更换筛选条件，或手动补录一场对话。',btn('重置筛选','clear'));
 else{
 let matched=tab==='casts'?matchTalk(x):'';
 right=`<small>${e(x.source)} · ${e((x.at||x.date).slice(0,16).replace('T',' '))}</small><h2>${e(x.title)}</h2><div class="row gap">${ext(x.url,tab==='xrows'?'查看 X 原帖':/\.mp3(?:[?]|$)/i.test(x.url)?'原始音频':'打开来源')}${ext(x.ref,tab==='xrows'?'引用文章':'关联材料')}${ext(x.alt,'另一个入口')}</div>`;
 if(tab==='casts')right+=`<div class="box"><b>${e(x.extra)}</b><p>${e(x.summary||'暂无节目简介。请打开原页。')}</p></div><p>${e(x.hint)} 音频与视频没有自动转写。</p><div class="row gap">${matched?btn('查看已评对话','goto','talks:'+matched,'main'):btn('核对并评分','new',x.id,'main')}${btn('查找相似节目','findshow',x.source.split(' · ')[0])}</div>`;
 if(tab==='signals')right+=x.ids.map(j=>`<div class="box teal"><b>${e(D.ideas[j][0])}</b><p>${e(D.ideas[j][1])}</p>${btn('查看观点与实验','goto','idea:'+j)}</div>`).join('');
 if(tab==='events')right+=`<div class="box"><b>${e(tag(x))}</b><p>${e(x.before||'此前无记录')} → ${e(x.after||'本轮观察')}</p><p>${x.type==='关联'?'发现公开关联，修复是否已发版需要另查。':x.type==='补录'?'旧资料或缺少可靠的精确发布时间，未视为刚发布。':'新增只统计首次发现时来源时间在过去 24 小时内的记录。'}</p></div>`;
 if(tab==='xrows')right+='<div class="box gold">请先查看引用上下文，再回到原帖检查发帖人、回复对象和日期。未将转引作为直接对话。</div>'
 }
 let issues=D.stats.filter(x=>x.error),pods=D.stats.filter(x=>x.group==='播客');
 right+=`<h3>手动采集</h3><p>双击同目录下的「更新情报.cmd」，完成后重新打开本页。榜单只接收已评分的对话。</p>${triplet([[D.stats.length-issues.length+'/'+D.stats.length,'来源无报错'],[D.live,'本轮去重'],[D.total,'累计保留']])}<p>${pods.length} 路播客返回 ${VB.sum(pods.map(x=>x.count))} 期，含已有节目。${D.truncated?'变化记录已达上限。':''}</p>${issues.map(x=>`<p class="amber">${e(x.source)} · ${e(x.error)}</p>`).join('')}<div class="gap"><a href="AI情报工作台.html">打开完整情报库 ↗</a></div>`;
 split(left,right)
}
function logCard(t){let r=db.logs[t.id];return `<div class="box"><b>${r.good?'有实际收获':'暂未转化'} · ${r.mins} 分钟</b><p>${e(r.note)}</p><small>记录于 ${e(r.day)}</small></div>`}
function yieldCheck(){
 const a=VB.concordance(cache.talks,db.logs);
 let html=`<h2>哪种排序更适合你</h2><p>取已复盘的选编节目，把每一期有用的内容和每一期暂未转化的内容配对，看哪种排序更常把有用的一期排在前面。</p>${triplet([[a.positive,'有用'],[a.negative,'暂未转化'],[a.pairs,'跨组配对']])}`;
 if(!a.pairs)return html+'<div class="box teal">两类复盘各有至少一期后，显示四种权重与按日期倒序的比较。自录节目不参加这项对照。</div>';
 return html+a.rows.map(z=>`<div class="line"><span>${z.name}</span><div class="track"><i style="width:${100*z.ratio}%"></i></div><b>${Math.round(z.ratio*100)}%</b></div>`).join('')+`<div class="box gold"><b>回顾性排序一致率 · AUC</b><p>同分算半次。${a.n} 期产生的 ${a.pairs} 对并不独立。自录和未复盘节目未计入。你可以提前看到分数且自主选择节目，结果只描述已读样本。</p></div>`
}
function mine(){
 let all=db.pins.map(k=>{let [m,...id]=k.split(':'),x=cache[m]?.find(x=>x.id===id.join(':'));return x?{...x,group:m,k}:null}).filter(Boolean);
 let read=cache.talks.filter(x=>db.logs[x.id]).map(x=>({...x,group:'talks',k:'talks:'+x.id})).sort((a,b)=>db.logs[b.id].day.localeCompare(db.logs[a.id].day));
 let own=cache.talks.filter(x=>x.local).map(x=>({...x,group:'talks',k:'talks:'+x.id}));
 rows=[all,read,own][Number(showLogs)].filter(x=>matches(searchText(x)+' '+(db.logs[x.id]?.note||'')));
 let left=`<div class="paneTop"><div class="row bar">${['关注 '+all.length,'已复盘 '+read.length,'自录 '+own.length].map((s,i)=>btn(s,'mine',i,i===Number(showLogs)?'on':'')).join('')}</div><p>显示全部年份。单期只记录最近一次复盘。同一期在总计中只计一次。</p></div>`;
 for(let x of rows)left+=`<div class="paneTop cite" style="padding-inline:22px">${label(x.group==='hosts'?'主持 / 采访':modes[x.group])} <b>${e(x.title)}</b><p>${e(logText(x.log))}</p>${x.group==='talks'&&db.logs[x.id]?logCard(x):''}<div class="row gap">${btn('查看详情','goto',x.k)}${x.group==='talks'?btn('写复盘','log',x.id):''}${x.local?btn('编辑','edit',x.id):''}${pin(x.k)}</div></div>`;
 if(!rows.length)left+=empty('这里还没有匹配的内容','点击关注，或在单期详情记录阅读耗时和实际收获。',btn('从单期对话开始','mode','talks','main'));
 let right=yieldCheck()+`<h2>你的时间花在哪儿最值</h2><p>把能复用的实验、工作决策或产品假设记为一次收获。下方按每小时有用期数排序，优先显示至少复盘两期的组。</p>`;
 for(let k of ['idea','guests','hosts']){
 let a=cache[k].filter(x=>x.log.done>0).sort((a,b)=>Number(b.log.done>=2)-Number(a.log.done>=2)||b.log.yield-a.log.yield);
 right+=`<h3>${k==='hosts'?'主持 / 采访':modes[k]}</h3>`+(a.map(x=>`<div class="cite">${btn(x.title,'goto',k+':'+x.id,'text')} ${x.log.done<2?label('单期',true):''}<p>${e(logText(x.log))}</p></div>`).join('')||'<p>暂无已读样本</p>')
 }
 right+=btn('看关注相关动态','signal','关注相关')+'<div class="box gold">自行选择阅读对象会带来偏差。多人同台会在各自组内出现，不能横向相加。这些记录独立展示，不改变原始评分。</div>'+btn('＋ 录入对话','new')+' '+btn('导入或备份','backup');
 split(left,right)
}
function paint(){
 calc();status();content()
}
function content(){if(mode==='annual')annual6();else if(mode==='video')media6();else if(mode==='library')library6();else if(mode==='feed')feed();else if(mode==='mine')mine();else board()}
function openPop(t,body){$('popTitle').textContent=t;$('popBody').innerHTML=body;$('pop').showModal();$('pop').scrollTop=0}
function modalForm(t,body,ok,cb){
 openPop(t,`<form id="form">${body}<div class="error" id="error" role="alert"></div><button class="main">${ok}</button></form>`);
 $('form').onsubmit=ev=>{ev.preventDefault();try{cb(Object.fromEntries(new FormData(ev.currentTarget)));$('pop').close();paint()}catch(err){$('error').textContent=err.message}}
}
function rules(){
 modalForm('评分方法与权重',`<p>优先级只回答这批选编材料对当前目标有多实用。它不衡量个人能力、预测准确率或观点真伪。资料、提问和分数为单次编辑判断，未做多人盲评。</p><div class="box teal"><b>单期分 = 50 × 各维度加权平均</b><p>每项 0 到 2 分。调整右边的相对权重即可重新排序，权重无需合计 100。</p></div>${VB.rules.map(([t,...a],i)=>`<label class="rubric"><span><b>${t}</b><small>${a.map((s,j)=>j+' 分 '+s).join('　')}</small></span><input type="number" min="0" max="100" required name="w${i}" value="${w[i]}" aria-label="${t}权重"></label>`).join('')}<div class="box"><b>校正分 =（分数总和 + 2 × 窗口均分）÷（期数 + 2）</b><p>对少量样本向当期平均分收缩。2 是固定先验强度，14 天是展示门槛，均为设计选择。均值取所有已评期，搜索不改分。按未取整分数排名，显示到小数点后一位。</p></div><p>人物按角色与跨度分组。嘉宾跨节目且至少 14 天，主持与采访只要求跨 14 天。观点跨节目、跨 14 天且没有一位嘉宾覆盖全部期数才进入首组。多位嘉宾仍可能共享组织或观点。跨年比较页按覆盖年份数优先，再按各年均分的等权平均排序，至少两个自然年才列出。分数基于当前回顾，不代表当年已知信息。每期一个主方向，同一节目多入口只计一次。日期按选编中的原节目日期，窗口包含快照当日。未评内容、转引及对照资料均不计分。</p><p class="gap">权重只在本次打开期间生效。阅读反馈与自录资料可在本地数据里备份。</p>`,'应用权重',v=>{const z=w.map((_,i)=>Number(v['w'+i]));if(!VB.sum(z))throw Error('至少一项权重大于 0');w=z;profile=profiles.find(p=>String(VB.presets[p])===String(w))||'自定义';sel=''})
}
function record(id){
 let t=cache.talks.find(x=>x.id===id),r=db.logs[id]||{};
 modalForm('记录阅读收获',`<b>${e(t.q)}</b><label>实际投入多少分钟<input required type="number" min="1" max="5000" name="mins" value="${e(r.mins)}"></label><label>这期有用吗<select required name="good"><option value="">请选择</option><option value="yes" ${r.good?'selected':''}>有用，能指出一项具体收获</option><option value="no" ${r.good===false?'selected':''}>暂时没有</option></select></label><label>记下实验、决策或未采纳的原因<textarea name="note" required maxlength="1500">${e(r.note)}</textarea></label><p>每期保留一次复盘。修改会更新本期记录。</p>`,'保存复盘',v=>{if(!v.note.trim())throw Error('请写下判断依据');db.logs[id]={mins:+v.mins,good:v.good==='yes',note:v.note.trim(),day:new Date().toLocaleDateString('sv-SE')};save()})
}
