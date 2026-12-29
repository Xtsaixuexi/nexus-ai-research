"""Render a portable, offline interview gallery next to its images and CSV."""
import json
from pathlib import Path


def build(folder: Path, rows: list[dict]):
    fields = 'key topic headline person show date link source src en zh time question kind'.split()
    data = [{k: str(r.get(k) or '') for k in fields} for r in rows]
    for item in data:
        item['src'] = item['src'].replace('\\', '/')
    payload = json.dumps(data, ensure_ascii=False, separators=(',', ':')).replace('<', r'\u003c')
    page = folder / '访谈原话长图.html'
    page.write_text(_HTML.replace('__ROWS__', payload), encoding='utf-8')
    return page


_HTML = r'''<!doctype html>
<html lang="zh-CN">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>访谈原话 · 双语长图</title>
<style>
*{box-sizing:border-box}
:root{--ink:#182927;--teal:#006859;--line:#d9ded8;--soft:#5a6865;--paper:#f7f7f2;--gap:clamp(18px,2.4vw,46px);--frame:calc(100vh - 158px)}
body{margin:0;background:var(--paper);color:var(--ink);font:15px/1.55 "Segoe UI","PingFang SC","Microsoft YaHei",sans-serif}
button,input,a{color:inherit;font:inherit}button,a{cursor:pointer;touch-action:manipulation}
a{text-decoration:none}button{border:0;background:none;padding:0}button:hover,a:hover{color:var(--teal)}
button:focus-visible,a:focus-visible,input:focus-visible{outline:2px solid #188a78;outline-offset:2px}
[hidden]{display:none!important}svg{width:18px;height:18px;stroke:currentColor;fill:none;stroke-width:1.65;stroke-linecap:round;stroke-linejoin:round;flex:none}
header,main,footer{width:min(95%,1540px);margin:auto}
header,.brand,nav,.search,.csv,.row,.pager,.pager button,.actions a,.actions,.aux,.zoom{display:flex;align-items:center}
header{gap:20px;min-height:80px;border-bottom:1px solid var(--line);white-space:nowrap}
.brand{font-weight:700;font-size:21px;letter-spacing:.04em;gap:10px;margin-right:auto}
.brand svg{width:30px;height:30px;color:var(--teal)}nav{gap:3px}
nav button{padding:7px 12px;border-radius:18px;font-size:14px}
nav button[aria-pressed=true]{background:var(--ink);color:white}
.search{height:36px;border:1px solid #cbd2cd;border-radius:7px;padding:0 10px;gap:6px;background:#fff;color:var(--soft)}
input{width:clamp(120px,12vw,220px);border:0;background:none;color:var(--ink);font-size:14px;min-width:0}
.csv,.aux{font-size:13px;gap:7px;color:var(--teal)}
main{display:grid;grid-template-columns:minmax(192px,1fr) min(43vw,calc(var(--frame)*.75)) minmax(290px,1.45fr);gap:var(--gap);align-items:start;padding:24px 0;justify-content:center}
aside{grid-area:1/1;min-width:0}figure{grid-area:1/2;margin:0;min-width:0}article{grid-area:1/3;overflow-wrap:anywhere;align-self:center;max-width:490px}
.row,.pager{justify-content:space-between}.row{color:var(--soft);font-size:13px;padding:1px 6px 12px}
.mono,time{font:13px/1.45 Consolas,monospace;letter-spacing:.035em}
#list{max-height:calc(var(--frame) + 17px);overflow-y:auto;overscroll-behavior:contain;scrollbar-width:thin;scrollbar-color:#b9c7bd transparent;padding-right:6px}
#list button{display:grid;grid-template-columns:32px 1fr;text-align:left;gap:2px 6px;width:100%;padding:12px 9px;border-bottom:1px solid var(--line);align-items:baseline}
#list button[aria-current=true]{background:#dcebe3;color:#00584b;border-radius:6px;border-color:transparent}
#list span{font-size:12px;color:var(--soft)}#list b{font-size:14px;font-weight:600}#list small{grid-column:2;color:var(--soft);font-size:12px}
.picture{display:block;position:relative;cursor:zoom-in;border-radius:7px;overflow:hidden;background:#182422;box-shadow:0 4px 16px #162b2314}
img{display:block;width:100%;height:auto;aspect-ratio:3/4;color:#fff}
.zoom{position:absolute;right:9px;top:12%;opacity:0;transition:opacity .15s;color:white;background:#121a1bb0;padding:8px;border-radius:50%}
.pager{padding-top:11px;font-size:14px}.pager button{gap:8px;padding:5px 0}.pager button:disabled{opacity:.35;cursor:default}
.pager .mono{color:var(--soft)}
.tag{color:var(--teal);font-size:14px;letter-spacing:.05em;font-weight:600}
h1{font-size:clamp(25px,2.08vw,38px);line-height:1.35;margin:10px 0 20px;letter-spacing:-.02em;text-wrap:balance}
.person{font-size:18px;font-weight:650;line-height:1.4}
.show{color:var(--soft);margin-top:4px;font-size:14px}
.quote{padding:19px 0;margin:19px 0;border-block:1px solid var(--line)}
p{margin:0}#en{font:clamp(18px,1.48vw,25px)/1.38 Georgia,"Times New Roman",serif;text-wrap:pretty}
#zh{margin-top:12px;font-size:16px;line-height:1.75}
.prompt{margin-bottom:24px;font-size:16px;line-height:1.75}
.prompt b{display:block;color:var(--teal);font-size:13px;letter-spacing:.09em;margin-bottom:4px}
.actions{gap:10px;flex-wrap:wrap}.actions a{font-size:14px;font-weight:600;border-radius:6px;border:1px solid #b5c4bc;min-height:42px;padding:8px 13px;gap:7px}
.actions a:first-child{color:white;background:var(--teal);border-color:var(--teal)}.actions a:hover{box-shadow:0 2px 8px #1232}
.aux{margin-top:15px;gap:20px}.aux a:hover,.aux button:hover,.csv:hover{text-decoration:underline}
footer{border-top:1px solid var(--line);font-size:13px;line-height:1.75;color:var(--soft);padding:15px 0 24px}
#empty{padding:12vh 20px;text-align:center}#empty button{margin-top:18px;color:var(--teal);text-decoration:underline}
@media(min-width:1021px) and (max-height:780px){
article{max-height:calc(var(--frame) + 48px);overflow:auto;scrollbar-width:thin;padding:2px 6px 5px 2px}
h1{margin:5px 0 12px;font-size:24px}.quote{margin:12px 0;padding:12px 0}.prompt{margin-bottom:16px}#zh{margin-top:7px}
}
@media(max-width:1120px){
header{gap:10px}.brand{font-size:18px;gap:6px}nav button{padding:7px 9px}
}
@media(max-width:1020px){
header{flex-wrap:wrap;padding:14px 0 8px}nav{order:5;width:100%;overflow:auto;padding:3px 0}
input{width:26vw}main{grid-template-columns:min(48vw,57vh) 1fr;gap:24px;max-width:930px}
aside{grid-area:2/1/3/3}figure{grid-area:1/1}article{grid-area:1/2}
#list{display:grid;grid-template-columns:1fr 1fr;gap:0 16px;max-height:none;padding:0}
}
@media(max-width:680px){
header,main,footer{width:92%}header{gap:10px 8px}.brand{font-size:18px}.brand svg{width:24px}
.search{order:4;width:100%}input{width:100%;font-size:16px}nav{gap:0}nav button{font-size:13px;padding:6px 9px;flex:auto}
main{display:flex;flex-direction:column;padding:15px 0;align-items:center;gap:20px}
figure{width:min(100%,52vh);width:min(100%,52svh)}article,aside{width:100%;max-width:none}aside{order:3;border-top:1px solid var(--line);padding-top:18px}
#list{display:block}.pager{padding-top:6px}h1{margin:5px 0 13px}.quote{margin:14px 0;padding:14px 0}
}
.picture:hover .zoom,.picture:focus-visible .zoom{opacity:1}
</style>
<header>
 <div class="brand"><svg viewBox="0 0 32 32" aria-hidden="true"><rect x="2" y="3" width="28" height="26" rx="4"/><path d="M2 21h28M2 25h28M13 8v8l7-4z" fill="currentColor"/></svg>访谈原话</div>
 <nav id="topics" aria-label="按主题筛选"></nav>
 <label class="search"><svg viewBox="0 0 24 24"><circle cx="10" cy="10" r="7"/><path d="m15 15 6 6"/></svg><input type="search" id="q" aria-label="搜索" placeholder="人物、标题或原话"></label>
 <a class="csv" href="访谈原话与视频.csv" download>视频索引 CSV <span>↓</span></a>
</header>
<main id="main">
 <figure>
  <a id="image" class="picture" target="_blank" rel="noopener" title="新窗口查看高清原图"><img id="photo" width="1080" height="1440" alt=""><span class="zoom"><svg viewBox="0 0 24 24"><path d="M14 4h6v6M20 4l-7 7M10 20H4v-6m0 6 7-7"/></svg></span></a>
  <div class="pager"><button id="prev" title="键盘 ←"><span>←</span>上一张</button><span class="mono" id="count"></span><button id="next" title="键盘 →">下一张<span>→</span></button></div>
 </figure>
 <article id="details" aria-live="polite">
  <div id="tag" class="tag"></div><h1 id="headline"></h1>
  <div class="person" id="person"></div><div class="show" id="meta"></div>
  <div class="quote"><p lang="en" id="en"></p><p id="zh"></p></div>
  <div class="prompt"><b>再想一步</b><p id="question"></p></div>
  <div class="actions">
   <a id="link" target="_blank" rel="noopener noreferrer"><svg viewBox="0 0 24 24"><path d="M6 4v16l14-8z" fill="currentColor"/></svg>原片 <time id="time"></time></a>
   <a id="save" download><svg viewBox="0 0 24 24"><path d="M12 3v13m-5-5 5 5 5-5M4 15v5h16v-5"/></svg>保存 PNG</a>
  </div>
  <div class="aux"><a id="source" target="_blank" rel="noopener noreferrer">查看文字稿 ↗</a><button id="copy">复制本页定位</button></div>
 </article>
 <aside><div class="row"><span>选读目录</span><span id="total"></span></div><div id="list"></div></aside>
</main>
<section id="empty" hidden><p>没有找到匹配的原话</p><button id="reset">清除筛选</button></section>
<footer>英文原句取自节目文字稿或字幕，中文为译文。图外标题和延伸问题由编辑撰写。画面选自原话所在时段，字幕与口型可能不逐字同步。原片链接预留几秒，方便回听上下文。</footer>
<script type="application/json" id="data">__ROWS__</script>
<script>
const $=id=>document.getElementById(id), rows=JSON.parse($('data').textContent);
const groups=['全部',...new Set(rows.map(r=>r.topic))], search=$('q'), list=$('list');
let topic='全部',filtered=[],current=null,timer;
function el(name,text,cls=''){const n=document.createElement(name);n.textContent=text;n.className=cls;return n}
function go(r){
 current=r;
 const i=filtered.indexOf(r);
 if(!r)return;
 if(location.hash!=='#'+r.key){
  try{history.replaceState(null,'','#'+r.key)}catch(_){location.hash=r.key}
 }
 for(const key of ['person','headline','en','zh','question','time'])$(key).textContent=r[key];
 $('tag').textContent=r.key+'　/　'+r.topic;
 $('meta').textContent=[r.show,r.kind,r.date].filter(Boolean).join(' · ');
 $('photo').alt=r.person+' · '+r.zh;
 $('image').href=$('photo').src=$('save').href=r.src;
 $('save').download=r.src.split('/').pop();
 for(const key of ['link','source']){$(key).hidden=!r[key];$(key).href=r[key]}
 $('count').textContent=String(i+1).padStart(2,'0')+' / '+filtered.length;
 $('prev').disabled=$('next').disabled=filtered.length<2;
 $('details').scrollTop=0;
 $('copy').textContent='复制本页定位';
 document.title=r.headline+' · '+r.person+' | 访谈原话';
 for(const b of list.children)b.setAttribute('aria-current',String(b.dataset.id===r.key));
 const active=list.children[i], box=list.getBoundingClientRect(),item=active.getBoundingClientRect();
 if(item.top<box.top)list.scrollTop+=item.top-box.top;
 if(item.bottom>box.bottom)list.scrollTop+=item.bottom-box.bottom;
}
function refresh(target){
 const words=search.value.trim().toLowerCase().split(/\s+/);
 filtered=rows.filter(r=>(topic==='全部'||topic===r.topic)&&words.every(w=>[r.key,r.topic,r.headline,r.person,r.show,r.date,r.kind,r.en,r.zh,r.question].join(' ').toLowerCase().includes(w)));
 for(const b of $('topics').children)b.setAttribute('aria-pressed',String(b.textContent===topic));
 $('main').hidden=!filtered.length;$('empty').hidden=!!filtered.length;
 $('total').textContent=filtered.length+' 张';
 list.replaceChildren();
 filtered.forEach(r=>{
  const b=el('button','');b.dataset.id=r.key;
  b.append(el('span',r.key,'mono'),el('b',r.headline),el('small',r.person));
  b.onclick=()=>{go(r);if(matchMedia('(max-width:1020px)').matches)$('image').scrollIntoView({block:'start'})};
  list.append(b)
 });
 go(filtered.includes(target)?target:filtered[0]);
}
function jump(){
 const target=rows.find(r=>'#'+r.key===location.hash)||rows[0];
 if(filtered.includes(target))go(target);
 else{topic='全部';search.value='';refresh(target)}
}
function step(d){
 if(filtered.length>1)go(filtered[(filtered.indexOf(current)+d+filtered.length)%filtered.length])
}
for(const group of groups){
 const b=el('button',group);b.onclick=()=>{topic=group;refresh()};$('topics').append(b)
}
search.oninput=()=>refresh(current);
$('reset').onclick=()=>{topic='全部';search.value='';refresh()};
$('prev').onclick=()=>step(-1);$('next').onclick=()=>step(1);
addEventListener('keydown',e=>{
 if(e.target===search||e.ctrlKey||e.altKey||e.metaKey)return;
 if(['ArrowLeft','ArrowRight'].includes(e.key)){e.preventDefault();step(e.key==='ArrowLeft'?-1:1)}
});
$('copy').onclick=async()=>{
 try{await navigator.clipboard.writeText(location.href);$('copy').textContent='已复制本地链接'}
 catch(_){prompt('复制本地定位链接',location.href)}
 clearTimeout(timer);timer=setTimeout(()=>$('copy').textContent='复制本页定位',2000);
};
addEventListener('hashchange',jump);jump();
</script>
</html>'''
