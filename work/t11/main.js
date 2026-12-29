'use strict';
const $=id=>document.getElementById(id),{stories,rows,eval:tests}=JSON.parse($('data').textContent),root=$('app'),R=window.readStudio,by=k=>rows.find(x=>x.key===k)
const e=v=>String(v??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c])),link=(url,label)=>url?`<a target="_blank" rel="noopener noreferrer" href="${e(url)}">${e(label)} ↗</a>`:'',save=(src,label)=>`<a download href="${e(src)}">${label} ↓</a>`,dlink=r=>r.num?`<a href="#studio/${r.num}">试音与字幕 →</a>`:'',ts=s=>String(Math.floor(s/60)).padStart(2,'0')+':'+String(Math.floor(s%60)).padStart(2,'0')
const cats=['共鸣与鼓励','未来与选择','人生哲学','给年轻人的话'],options=(ls,t='')=>ls.map(x=>`<option ${t===x?'selected':''}>${x}</option>`).join(''),playOrder=['42','35','39','40','38','41','36','37','06','01','02','03','04','05'],deck=[...playOrder.map(n=>stories[+n-1]),...stories.filter(r=>!playOrder.includes(r.num))];
let current='42',activeHash='',recordings=[],step=0;
function enroll(){if(R.running()){if(location.hash!==activeHash)location.hash=activeHash;return}document.querySelectorAll('audio').forEach(a=>a.pause());root.className='';const [p,k]=location.hash.slice(1).split('/');let tab=['quotes','blind','eval'].includes(p)?p:'studio';if(k&&stories[+k-1]&&tab==='studio')current=stories[+k-1].num;activeHash=location.hash;document.querySelectorAll('nav a').forEach(a=>a.className=a.getAttribute('href')==='#'+tab?'on':'');$('studioNav').href='#studio';({studio,quotes,blind,evaluate})[tab==='eval'?'evaluate':tab](k);window.scrollTo(0,0)}
const drafts={};function studio(){
 const r=stories[+current-1],ref=by(r.key);
 root.innerHTML=`<div class="layout"><div class="rail" id="rail"><div class="row"><b>选一篇来读</b><small class="push" id="num"></small></div><div class="tools"><input id="search" type="search" placeholder="姓名、主题、关键词"></div><div id="list" class="list"></div></div>
 <div class="studio"><div class="row"><span class="k">${r.num}　/　${ref.theme}</span><a class="push" href="#quotes/${r.key}">核对嘉宾原话 ↗</a></div>
 <h1>${e(r.title)}？</h1><p class="muted">${r.sources.map(a=>e(by(a.key).cn)).join('、')}　·　作者口播稿　·　参考时长 ${(r.ms/1000).toFixed(1)} 秒</p>
 <div class="stage" id="stage"><div class="row"><b id="mode">试音跟读</b><span id="line" class="push"></span><span class="onair" id="clock">00:00</span></div><div id="tele" class="main"></div><div class="next"><span>下一句</span><b id="up"></b></div></div>
 <div id="ref"><div class="row"><b>AI 旁白试音</b><small>通用男声，供节奏参考</small></div>
 <audio id="sample" controls preload="metadata" src="${e(r.mp3)}"></audio></div>
 <div class="row" id="begin"><button id="mic" class="primary">开始自己录音</button><button id="timer">只计时配字幕</button><button id="rewrite">改成我的话</button><button id="choose">换一篇</button></div>
 <div id="editor" class="box" hidden><h3>我的提词稿</h3><small>每行一屏，换行切分，建议一屏不超过 24 字。只改提词和新录字幕，原试音与原稿保留。</small>
<textarea id="custom" aria-label="我的提词稿" style="width:100%;font:16px/1.8 'Microsoft YaHei';padding:8px;height:220px;border:1px solid var(--line);margin:10px 0"></textarea>
<div class="row"><button class="primary" id="apply">应用提词</button><button id="original">恢复原稿</button><button id="textfile">下载稿件</button><button id="closeEd">收起</button></div><p id="editlog" class="muted"></p></div>
<div id="live" hidden><div class="row"><button class="primary" id="next">下一句 · 空格</button><button id="stop">结束并保存本段</button><button id="cancel">取消本轮</button></div></div>
 <p class="small" style="margin-top:10px">录音或计时会从第一句开始。每读完一屏按空格或点下一句。末句按空格即完成，可下载按你语速生成的 SRT 和录音 WAV。只计时适合另用手机录音。</p><div id="hint"></div>
 <div id="takes"></div><div class="links">${save(r.mp3,'试音 MP3')}${save(r.srt,'参考 SRT')}${save(r.cover,'封面 PNG')}${link(r.film,'看节奏样片')}</div>
 <details open><summary>口播全文　·　点句子可回听</summary><p id="full">${r.lines.map((t,i)=>`<a style="color:inherit" data-idx="${i}">${e(t)}</a>`).join('')}</p></details>
 <details><summary>发布简介、置顶问题与出处</summary><p>${e(r.post)}</p><b>置顶问题</b><p>${e(r.comment)}</p>${r.sources.map(s=>`<div class="links">${link(s.link,'原片 '+s.time)}${link(s.source,s.person+' 文字出处')}</div>`).join('')}<p class="muted">第一人称场景可按你的真实经历改写。嘉宾观点仅作转述，例子和追问来自编辑。</p></details>
 </div><div class="pic"><a href="${r.cover}" target="_blank"><img class="hero" alt="本期封面" src="${r.cover}"></a><div class="links">${r.film?link(r.film,'竖版样片'):'高清封面'}　1080 × 1920</div><small>按 ← → 切换选题</small></div></div>`;
 const audio=$('sample'),list=$('list');
 function filter(){let text=$('search').value.toLowerCase().trim(),items=deck.filter(x=>[x.num,x.title,x.script,x.topic,by(x.key).cn,by(x.key).person,by(x.key).theme].join(' ').toLowerCase().includes(text));
 $('num').textContent=items.length+' 篇';list.innerHTML=items.map(x=>`<button data-id="${x.num}" class="${x.num===current?'on':''}"><b>${x.num}　${e(x.title)}？</b><small>${e(by(x.key).cn)}　·　${Math.round(x.ms/1000)} 秒 ${x.film?'　▶ 样片':''}</small></button>`).join('')||'没有匹配的口播';
 for(let b of list.children)b.onclick=()=>{if(b.dataset.id===current)window.scrollTo(0,0);else location.hash='studio/'+b.dataset.id};
 let on=list.querySelector('.on');if(on&&on.offsetTop>list.clientHeight+list.offsetTop)list.scrollTop=on.offsetTop-list.offsetTop-70}
 filter();$('search').oninput=filter;
 $('choose').onclick=()=>{$('rail').scrollIntoView({block:'center'});$('search').focus({preventScroll:true})};
 const original=r.cues.map(x=>x[2]),lines=()=>drafts[current]||original;
 function resetMode(){audio.pause();audio.currentTime=0;display(0);$('rewrite').textContent=drafts[current]?'编辑我的稿子':'改成我的话';$('mode').textContent=drafts[current]?'我的提词稿':'试音跟读';$('hint').textContent=drafts[current]?'录音将使用你的提词稿。试音和参考 SRT 仍是原稿，个人改稿只在本次打开时保留。':''}
 $('rewrite').onclick=()=>{audio.pause();$('editor').hidden=false;$('custom').value=lines().map(t=>t.replace(/\n/g,'')).join('\n');$('editor').scrollIntoView({block:'center'})}
 $('closeEd').onclick=()=>$('editor').hidden=true;
 $('apply').onclick=()=>{let z=$('custom').value.split(/\r?\n/).map(t=>t.trim()).filter(Boolean);if(!z.length||z.some(t=>t.length>38)||z.length>100){$('editlog').textContent='每屏最多 38 字，最多 100 屏。请用换行分开长句。';return}
 drafts[current]=z.map(t=>{if(t.length<=14)return t;let h=Math.round(t.length/2),cut=h;for(let i=0;i<5;i++){let p=[h-i,h+i].find(x=>'，。！？、'.includes(t[x-1]));if(p){cut=p;break}}return t.slice(0,cut)+'\n'+t.slice(cut)});$('editor').hidden=true;resetMode();$('stage').scrollIntoView({block:'center'})}
 $('original').onclick=()=>{delete drafts[current];$('editor').hidden=true;resetMode()}
 $('textfile').onclick=()=>{const a=document.createElement('a');a.download=r.num+'-我的提词稿.txt';a.href=URL.createObjectURL(new Blob(['\uFEFF',$('custom').value],{type:'text/plain;charset=utf-8'}));a.click();setTimeout(()=>URL.revokeObjectURL(a.href),5000)}
 function display(i,ls=lines()){step=i;$('line').textContent=(i+1)+' / '+ls.length;$('tele').textContent=ls[i];$('up').textContent=ls[i+1]?.replace(/\n/g,'')||'本期结束';$('next').textContent=i+1===ls.length?'完成 · 空格':'下一句 · 空格'}
 resetMode();audio.onplay=()=>{$('mode').textContent='试音跟读 · 原稿'};audio.ontimeupdate=()=>{if(R.running()||(audio.paused&&drafts[current]))return;let t=audio.currentTime;$('clock').textContent=ts(t);let i=r.cues.findIndex(z=>z[1]>t*1000);display(i<0?r.cues.length-1:i,original)};
 $('full').onclick=ev=>{if(R.running())return;let i=ev.target.dataset.idx;if(i!=null){audio.currentTime=r.starts[i]/1000;audio.play().catch(()=>{})}};
 function toggle(on){$('live').hidden=!on;$('begin').hidden=$('ref').hidden=on;document.body.classList.toggle('recOn',on);$('mode').textContent=on?'准备中':'试音跟读'}
 function takes(){$('takes').innerHTML=recordings.filter(u=>u.num===current).map(u=>`<div class="take"><b>第 ${u.take} 遍 · ${u.count} / ${u.total} 屏 · ${u.duration.toFixed(1)} 秒</b>${u.wav?`<audio controls src="${u.wav}"></audio>`:''}<div class="links">${u.wav?`<a download="${u.name}.wav" href="${u.wav}">保存自己的 WAV ↓</a>`:''}<a download="${u.name}.srt" href="${u.srt}">保存本次 SRT ↓</a></div></div>`).join('')};takes()
 async function begin(mic){$('editor').hidden=true;
 document.querySelectorAll('audio').forEach(a=>a.pause());$('clock').textContent='00:00';$('hint').textContent='';toggle(true);$('next').disabled=true;display(0);$('stage').scrollIntoView({block:'center'})
 await R.start({withMic:mic,lines:lines(),onAdvance:i=>{display(i);$('mode').textContent=mic?'●  正在录音':'●  仅计时';$('next').disabled=false},onTick:s=>$('clock').textContent=ts(s),onError:m=>{toggle(false);$('hint').textContent=m},onStop:x=>{
 let take=recordings.filter(u=>u.num===current).length+1;
 recordings.unshift({...x,total:lines().length,take,num:current,name:r.num+'-'+r.key+'-第'+take+'遍',srt:URL.createObjectURL(new Blob(['\uFEFF',x.srt],{type:'application/x-subrip;charset=utf-8'})),wav:x.wav?URL.createObjectURL(x.wav):null});
 toggle(false);takes();$('takes').scrollIntoView({block:'center'});$('hint').textContent='本次文件只在当前页面内存里，请在关闭前保存。'}})
 }
 $('mic').onclick=()=>begin(true);$('timer').onclick=()=>begin(false);$('next').onclick=()=>R.next();$('stop').onclick=()=>{R.stop();if(!R.running())toggle(false)};$('cancel').onclick=()=>{R.cancel();toggle(false);display(0)}
}
window.addEventListener('keydown',ev=>{if(ev.ctrlKey||ev.metaKey||ev.altKey)return;if(R.running()&&ev.code==='Space'){ev.preventDefault();if(!ev.repeat)R.next();return}
 if(!R.running()&&$('sample')&&!['INPUT','TEXTAREA','SELECT','AUDIO'].includes(ev.target.tagName)&&['ArrowLeft','ArrowRight'].includes(ev.key)){let i=deck.findIndex(x=>x.num===current);location.hash='studio/'+deck[(i+(ev.key==='ArrowLeft'?-1:1)+deck.length)%deck.length].num}})
window.addEventListener('beforeunload',ev=>{if(R.running()||recordings.length||Object.keys(drafts).length){ev.preventDefault();ev.returnValue=''}})
function refLinks(r){return `<div class="links">${dlink(r)}${link(r.video,r.level==='原话时段'?'原片 '+r.anchor:r.level)}${link(r.source,r.key==='X01'?'年报引文':'文字出处')}</div>`}
function quotes(k){
 let x=by(k)
 root.innerHTML=`<div class="row"><h1>寄语库</h1><a class="push" href="寄语证据库.csv" download>全部出处 CSV ↓</a></div><p class="lead">61 位发言人，67 段原话。新增 33 段，29 段附同场视频，4 段只附高校原文。点开原文和追问查看语境与 BGE 近邻。</p>
 <div class="tools"><input id="query" type="search" placeholder="查中文名、原文或译文"><select id="category">${options(['全部主题',...cats])}</select><select id="subset">${options(['全部来源','本轮新增','有试音','原话有时码','仅文字'])}</select><select id="year">${options(['全部年份',2026,2025,2024,2023,2022])}</select><span id="hits"></span></div><div id="results" class="grid"></div>`
 if(x)$('query').value=x.key
 function show(){let q=$('query').value.toLowerCase().trim(),ss=$('subset').selectedIndex;let a=rows.filter(r=>[$('category').selectedIndex===0||r.theme===$('category').value,$('year').selectedIndex===0||r.year==+$('year').value,[true,r.key[0]==='N',r.num,r.level==='原话时段',!r.video][ss],r.key.toLowerCase()===q||[r.cn,r.person,r.quote,r.zh,r.occasion,r.context,r.ask].join(' ').toLowerCase().includes(q)].every(Boolean))
 $('hits').textContent=a.length+' 段';$('results').innerHTML=a.map(r=>`<article class="card"><div class="row"><span class="k">${r.key}　${r.year}</span><span class="push chip">${r.theme}</span></div><blockquote>${e(r.zh)}</blockquote><h3>${e(r.cn)}</h3><small>${e(r.occasion)}</small>
 <details ${r===x?'open':''}><summary>原文、语境与追问</summary>${r.lang==='英文'?`<p class="origin">${e(r.quote)}</p>`:''}<small>${r.lang==='英文'?'上方中文为译文':'中文原话节选'}　·　${r.level}　·　${e(r.anchor)}</small><p>${r.key[0]==='N'?'语境':'编辑选题'}　${e(r.context)}</p><p><b>换你来想</b>　${e(r.ask)}</p><small>不同讲者中语义最近的三段，余弦相似度</small><p>${r.near.map(([k,s])=>`<a href="#quotes/${k}">${by(k).cn} ${s.toFixed(2)}</a>`).join(' · ')}</p></details>${refLinks(r)}</article>`).join('')||'没有匹配结果，试试减少筛选条件。'}
 ;['category','query','year','subset'].forEach(n=>$(n).oninput=show);show()
}
