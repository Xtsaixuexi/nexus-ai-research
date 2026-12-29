const yearList=[...new Set([...D.entries.map(t=>t.date.slice(0,4)),...D.programs.rows.map(x=>x[0].slice(0,4))])].sort().reverse()
const ep=id=>cache.talks.find(t=>t.id===id),yearName=()=>days>1900?days+' 年':days?'近 '+days+' 天':'全部年份';
const timestr=s=>[...s>=3600?[Math.floor(s/3600)]:[],Math.floor(s/60)%60,s%60].map(n=>String(n).padStart(2,'0')).join(':');
let track='guests',focusYear='',mediaFilter='',topicFilter='',language='',order6='recent',show6='',size6=30;
const player=(t,mini=false)=>(t.videos||[]).map((x,i)=>`<a class="play6 ${i?'second6':''}" target="_blank" rel="noreferrer noopener" title="${e(x.title||x.site)}" href="${e(x.start)}">▶　${e(x.site)}${x.sec?'　'+timestr(x.sec):''} ↗</a>`+(x.sec&&!mini?ext(x.url,'从头看'):'')+(x.fallback?label('播放待核',true)+ext(x.fallback,'备用音频'):'')).join(' ');
function cue6(t){
 const v=t.videos?.find(x=>x.site==='YouTube'&&x.sec);
 if(!v)return e(t.cue);
 return e(t.cue).replace(/(?<![\d:])(?:(\d{1,2}):)?(\d{1,2}):([0-5]\d)(?![\d:])/g,(raw,h,m,s)=>{
  let sec=Number(h||0)*3600+Number(m)*60+Number(s);
  return `<a class="stamp6" target="_blank" rel="noreferrer noopener" href="${e(v.url+'&t='+sec+'s')}" title="按章节跳转 YouTube">${raw}</a>`
 })
}
function extra6(t){return t.id==='tw1'?`<div class="box">${label('补充演讲 · 不计分',true)}<p>李沐 · 2025-10-27　语音智能体的商业实践</p>${ext('https://www.bilibili.com/video/BV1dZsCzfEMV/','硅谷 101 · 哔哩哔哩')}</div>`:''}
function episodes6(t,small=false){
 return `<section class="episode6"><div class="row"><small>${t.date} · ${e(t.show)}</small>${label(D.ideas[t.topicID][0])}<b class="push">${num(t.s)}</b></div><h3>${e(t.q)}</h3><p>${e(names(t,'hosts')||'未署名')} → <b>${e(names(t))}</b></p><p class="minor">${cue6(t)}</p><div class="row">${player(t,small)||ext(t.url,'原始节目')}${btn('查看评分','goto','talks:'+t.id,'text')}${pin('talks:'+t.id)}</div></section>`
}
function banner6(){
 const vid=cache.talks.filter(t=>t.videos?.length),n=vid.filter(t=>t.videos.some(x=>x.sec)).length;
 $('subtitle').textContent=`${yearList.at(-1)} — ${yearList[0]}　·　${cache.talks.length} 期已评对话　·　${vid.length} 期有视频　·　${n} 期可按章节跳转　·　截至 ${stamp}`;
 $('period').hidden=true;
 $('weights').hidden=$('preset').parentElement.hidden=mode==='library';
 $('query').placeholder=mode==='library'?'查标题、节目、原始链接':'查人物、节目、问题';
 $('hero').innerHTML=`<div class="hero h6">${[['annual','跨年比较',yearList.length+' 年访谈','看人物、主题和后续证据'],['video','访谈视频',vid.length+' 期视频','按年份、主题和语言选片'],['library','播客目录',D.programs.rows.length.toLocaleString()+' 条索引',D.programs.stats.length+' 路公开订阅 · 含未评分内容']].map(([k,b,t,s])=>`<button class="${k===mode?'sel6':''}" data-act="mode" data-id="${k}"><b>${b} ↗</b><strong>${t}</strong><small>${s}</small></button>`).join('')}</div>`
}
function sw6(id,name,opts,value){
 return `<select aria-label="${name}" data-field="${id}">${opts.map(([k,s])=>`<option value="${e(k)}" ${String(k)===String(value)?'selected':''}>${e(s)}</option>`).join('')}</select>`
}
const yr6=()=>sw6('year','档案年份',[['','全部年份'],...yearList.map(k=>[k,k+' 年'])],focusYear)
function annual6(){
 let group=cache[track],topic=track==='idea';
 const series=VB.series(group);
 rows=series.filter(x=>matches(searchText(x)));if(!rows.some(x=>x.id===sel))sel=rows[0]?.id||'';
 const selected=rows.find(x=>x.id===sel);
 let trend=`<div class="paneTop"><div class="row"><h2>跨年跟踪</h2><div class="row bar push">${[['guests','嘉宾'],['hosts','主持与采访'],['idea','技术方向']].map(([k,n])=>btn(n,'track',k,track===k?'on':'')).join('')}</div></div><p>至少覆盖两年，先按年数排序，同年数再比均分。每年先算单期均分，再对有样本的年份等权平均。格内数字是期数，颜色越深代表当年均分越高。空格表示未收录。</p></div>`;
 let ys=yearList.slice().reverse();
 trend+=`<div class="matrix6"><div class="grid6 labels6"><span>${rows.length} 项</span>${ys.map(y=>`<span>${y}</span>`).join('')}<span>年均分</span></div>`+rows.map(x=>`<button class="grid6 ${sel===x.id?'selected6':''}" data-act="select" data-id="${e(x.id)}"><span>${e(x.title)}<small>${x.count} 年 · ${x.n} 期</small></span>${ys.map(y=>{let z=x.years[y];return z?`<span class="heat6" style="background:hsl(158 43% ${96-z.avg*.67}%);color:${z.avg>=68?'white':'#143931'}" title="${y} 年 · ${z.n} 期 · 均分 ${num(z.avg)}">${z.n}</span>`:'<span class="no6">·</span>'}).join('')}<strong>${num(x.average)}</strong></button>`).join('')+'</div>';
 if(!selected)trend+=empty('没有匹配的跨年项目','可查看只出现一年的对话，或清空搜索。',btn('清空搜索','clear'));
 let detail='';
 if(selected){
  const x=selected,annual=Object.entries(x.years);
  detail=`<div class="row">${label('逐年回看')}${pin(track+':'+x.id)}</div><h2>${e(x.title)}</h2><p>${x.first} 至 ${x.date}　·　${x.shows} 个节目</p>${triplet([[num(x.average),'各年等权'],[num(x.raw),'各期等权'],[x.count,'有样本的年份']])}
  <p class="small">${x.shows===1?'只有一个节目来源。':''}${topic?'最多出场的嘉宾覆盖 '+x.top+' / '+x.n+' 期。':''}差值可能来自节目选择或话题变化。不可据此推断个人能力变化。</p><div class="row gap">${btn('只看相关视频','vperson',x.title,'main')}${btn('查看全部年份评分','allgoto',track+':'+x.id)}</div>`;
  for(let [yr,y] of annual.reverse()){
   detail+=`<div class="year6"><b>${yr}</b><span>${y.n} 期 · 均分 ${num(y.avg)}</span></div>`;
   for(let t of x.xs.filter(t=>t.date.startsWith(yr)).sort((a,b)=>b.date.localeCompare(a.date))){
    detail+=`<div class="cite"><small>${t.date.slice(5)} · ${e(t.show)} · ${e(names(t))}</small><p><b>${e(t.r[2])}</b></p><div class="row">${player(t,true)||ext(t.url,'原文')}${btn('查看详情','goto','talks:'+t.id,'text')}</div></div>`
   }
  }
  let links=new Map();
  if(!topic)for(let t of x.xs)for(let other of (track==='guests'?t.hosts:t.guests))links.set(other,(links.get(other)||0)+1);
  if(links.size)detail+='<h3>对话另一方</h3><p class="small">只计同一期的主持或采访与嘉宾，点击查看对方的全部访谈。</p><div class="row gap">'+[...links].map(([k,n])=>btn(cache.names[k]+' · '+n,'allgoto',(track==='guests'?'hosts:':'guests:')+k)).join('')+'</div>'
 }
 const path=`<div class="pane paths6"><div class="row"><h2>沿着一个问题看五年</h2><small>跨年对读 · 后续材料不参与评分</small></div><div class="tile6">${D.history.map(([name,k,tag],i)=>`<button data-act="path" data-id="${i}"><small>0${i+1}　${tag}</small><b>${name}　↗</b></button>`).join('')}</div></div>`;
 split(trend,detail||'<p>人物、采访人与技术方向独立统计。没有跨年记录时，请切换其他分组。</p>');
 $('main').insertAdjacentHTML('afterbegin',path)
}
function viewPath(i){
 let [heading,lead,tag,note,q,ids,dt,u,txt,verdict]=D.history[i];
 openPop(heading,`<div class="box teal"><div class="row">${label(tag)}${player(ep(lead),true)}</div><p>${e(note)}</p></div><h3>按时间对读</h3>${ids.split(' ').map(k=>episodes6(ep(k),true)).join('')}${i===4?extra6({id:'tw1'}):''}<div class="box"><b>${dt}</b><p>${ext(u,txt)}</p><p>${verdict}</p></div><div class="box gold"><b>怎样继续验证</b><p>${q}</p></div>`)
}
function media6(){
 const all=cache.talks.filter(t=>t.videos?.length);
 let list=all.filter(t=>(!focusYear||t.date.startsWith(focusYear))&&(!language||t.lang===language)&&(!mediaFilter||(mediaFilter==='定位'?t.videos.some(x=>x.sec):t.videos.some(x=>x.site===mediaFilter)))&&(!topicFilter||t.topicID===topicFilter)&&matches(searchText(t)+' '+t.videos.map(x=>[x.url,x.title,x.channel].join(' ')).join(' ')));
 if(order6!=='score')list.sort((a,b)=>order6==='recent'?b.date.localeCompare(a.date):a.date.localeCompare(b.date));
 rows=list;
 let filters=yr6()+sw6('lang','访谈语言',[['','所有语言'],['中文','中文'],['英文','英文'],['自录','自录']],language)+sw6('media','视频来源',[['','全部视频'],['YouTube','YouTube'],['哔哩哔哩','哔哩哔哩'],['定位','有章节定位']],mediaFilter)+sw6('topic','视频方向',[['','全部主题'],...Object.entries(D.ideas).map(([k,v])=>[k,v[0]])],topicFilter)+sw6('order','视频排序',[['recent','最新在前'],['old','最早在前'],['score','按单期分']],order6);
 const picks=[['zh25tian','低算力读博'],['dw40','Meta 研究'],['kp','自动科研'],['y23yann','世界模型'],['lex507','Claude 工具链']];
 let jump=`<div class="row gap"><small>快速定位</small>${picks.map(([k,s])=>btn(s,'videojump',k)).join('')}${btn('李沐 · 专访与演讲','muvid')}</div>`;
 $('main').innerHTML=`<section class="pane paneTop"><div class="row">${filters}${btn('重置','clear')}<b class="push">${list.length} 期</b></div>${jump}<p>点击章节时间可直接跳转。时间来自节目章节或文字稿，若剪辑或广告不同可从头看。同一期的不同平台只计一次。分数按当前目标计算。</p></section><div class="cards6">${list.slice(0,size6).map(t=>episodes6(t)).join('')}</div>${list.length>size6?btn('再看 '+Math.min(30,list.length-size6)+' 期','more6','','stretch gap'):!list.length?empty('没有匹配的视频','部分节目只提供音频或文字稿。',btn('清空筛选','clear')):''}`
}
function library6(){
 const a=D.programs.rows,shows=[...new Set(a.map(x=>x[1]))].sort(),lookup=new Map();
 for(let t of cache.talks)for(let link of [t.url,t.alt].filter(Boolean)){let k=VB.linkKey(link).replace(/-transcript$/,'');if(!k.endsWith('/podcast/twimlai'))lookup.set(k,t.id)}
 rows=a.map(([date,source,title,url,mins,audio],i)=>({date,source,title,url,mins,audio,i,match:lookup.get(VB.linkKey(url).replace(/-transcript$/,''))})).filter(x=>(!focusYear||x.date.startsWith(focusYear))&&(!show6||x.source===show6)&&matches(x.source+' '+x.title+' '+x.url));
 $('main').innerHTML=`<section class="pane paneTop"><div class="row">${yr6()}${sw6('show','播客节目',[['','全部节目'],...shows.map(s=>[s,s])],show6)}${btn('重置','clear')}<b class="push">${rows.length} 条</b></div><p>${D.programs.stats.filter(s=>s[2]).length?'部分订阅获取失败，保留旧条目。':''}原始目录保留订阅源中的各类长节目，含非 AI 内容、独白和回顾。仅按单集链接匹配已评访谈，其他入口可能重复。北京时间可能与节目页相差一天。直接音频仅在点击时打开。</p></section><div class="pane gap">${rows.slice(0,size6).map(x=>`<div class="entry6"><div><small>${x.date} · ${e(x.source)}${x.mins?' · '+x.mins+' 分钟':''}</small><h3>${e(x.title)}</h3></div><div class="row">${ext(x.url,x.audio?'原始音频':'节目页')}${x.match?btn('已入榜','goto','talks:'+x.match):btn('核对后录入','program',x.i)}</div></div>`).join('')||empty('没有匹配的节目','可换用原文关键词或重置筛选。',btn('重置','clear'))}</div>${rows.length>size6?btn('再看 30 条','more6','','stretch gap'):''}`
}
function reset6(){focusYear=mediaFilter=language=topicFilter=show6='';order6='recent';size6=30}
function export6(){
 let lines=mode==='annual'?[['分组','名称','目标','各年等权','各期等权','节目数','期数',...yearList.flatMap(y=>[y+' 期数',y+' 均分'])],...rows.map(x=>[track,x.title,profile,num(x.average),num(x.raw),x.shows,x.n,...yearList.flatMap(y=>[x.years[y]?.n||0,x.years[y]?num(x.years[y].avg):''])])]:mode==='video'?[['日期','节目','采访','嘉宾','问题','语言','目标','分数','章节','播放','完整视频','其他平台','原始材料'],...rows.map(t=>[t.date,t.show,names(t,'hosts'),names(t),t.q,t.lang,profile,num(t.s),t.cue,t.videos[0].start,t.videos[0].url,t.videos[1]?.url,t.url])]:[['日期','节目','标题','原始链接','分钟','入口'],...rows.map(x=>[x.date,x.source,x.title,x.url,x.mins||'',x.audio?'音频':'节目页'])];
 let esc=v=>{let s=String(v??'');return '"'+(/^\s*[-+=@]/.test(s)?"'":'')+s.replaceAll('"','""')+'"'};
 dl('AI交流-'+mode+'-'+stamp+'.csv','\ufeff'+lines.map(a=>a.map(esc).join(',')).join('\r\n'),'text/csv;charset=utf-8')
}
document.addEventListener('change',ev=>{
 let k=ev.target.dataset.field,v=ev.target.value;if(!k)return;
 if(k==='year')focusYear=v;if(k==='media')mediaFilter=v;if(k==='order')order6=v;if(k==='topic')topicFilter=v;if(k==='lang')language=v;if(k==='show')show6=v;
 if(k==='period'){days=Number(v);sel='';paint();return}
 size6=30;content()
})
