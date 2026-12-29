const $=id=>document.getElementById(id),esc=s=>String(s??'').replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;'),modes=['单帖','对话','引用','串帖','投票','数字','配图'],ids=Array.from({length:42},(_,i)=>String(i+1).padStart(2,'0')),keys=ids.concat(modes.slice(1).map((_,i)=>'29-'+(i+1))),alternates=modes.map((_,i)=>i?'29-'+i:'29');
const pathIcons=['M4 5h16M4 12h16M4 19h9','M3 4h15v9H9l-4 3v-3H3zM12 16h4l4 3v-3h1V9','M4 6h7v7l-4 5M4 6v7h7M14 6h7v7l-4 5M14 6v7h7','M4 4h3v3H4zM4 17h3v3H4zM5.5 8v8M11 5h9M11 10h6M11 18h9','M3 4h18v6H3zM3 14h18v6H3zM6 7h5M6 17h2','M4 20v-8h3v8zM11 20V4h3v16zM18 20V9h3v11z','M3 4h18v16H3zM3 17l6-6 5 5 3-3 4 4M15 8h1v1h-1z'];
const localTime=()=>{let d=new Date();return new Date(+d-d.getTimezoneOffset()*60000).toISOString().slice(0,16)};
const START=localTime();
let pref={layout:'post',shade:0,sample:true,date:true,follow:false,nav:true,when:'',name:'再想一步',handle:'',theme:0,size:0,avatar:'',bar:true,native:true},drafts={},id='29-2',cat='全部',timer;
const sample=m=>structuredClone(POSTS[alternates[m]]),storage='postStudio.v13.1';
try{let d=JSON.parse(localStorage.getItem(storage));if(d){Object.assign(pref,d.pref);drafts=d.drafts||{};id=d.id||id}else{let old=JSON.parse(localStorage.getItem('postStudio.v12.2'));if(old){for(let key of ['name','handle','avatar','bar','theme'])if(key in old.pref)pref[key]=old.pref[key];drafts=old.drafts||{};id=old.id||id}}}catch{}
const current=()=>drafts[id]||POSTS[id];
function change(patch){drafts[id]={...current(),...patch};save();preview()}
function save(){try{localStorage.setItem(storage,JSON.stringify({pref,drafts,id}));$('status').textContent='已保存在本机浏览器 · 仅供排版，不会自动发布'}catch{$('status').textContent='本机暂存空间不足，改动仅在本页。请及时导出。'}}
function toast(s){$('toast').textContent=s;$('toast').style.display='block';clearTimeout(timer);timer=setTimeout(()=>$('toast').style.display='none',2600)}
function popup(html){$('panel').innerHTML=html;$('popup').showModal()}
$('close').onclick=()=>$('popup').close();
function plain(p){
 const s=SRC[p.ref],e=options(p.extra);let t=p.body.trim();switch(+p.mode){
 case 1:t+='\n\n'+e.map(a=>'「'+a+'」').join('\n');break;
 case 2:t+='\n\n'+s.cn+(s.lang==='中文'?'（原文）':'（中译）')+'\n'+s.zh+'\n'+s.source;break;
 case 3:{let a=blocks(t);t=a.map((s,i)=>(i+1)+'/'+a.length+'  '+s).join('\n\n');break}
 case 4:t+='\n\n'+e.map((a,i)=>'ABCD'[i]+'  '+a).join('\n');break;
 case 5:{let {nums,unit,note}=numeric(p);t+='\n\n'+nums.map(v=>v[0]+'  '+v[1]+unit).join('\n')+'\n'+note;break}
 case 6:t+='\n\n'+(p.custom?p.credit||'':'画面来自 '+s.person+' · '+s.occasion+' · '+s.anchor+'\n'+s.video);break
 }return t.trim()
}
function preview(){
 let p=current(),e=options(p.extra),s=render(),warn='';
 if(p.mode==6&&!p.custom&&!PHOTOS[p.ref])warn='请先选择相关画面。';
 else if(pref.layout!=='old'&&p.mode===2&&p.ref==='29'&&!pic(PHOTOS['29']))warn='正在载入引用图片。';
 else if(!p.body.trim())warn='先写一句正文。';
 else if(s.overflow)warn='文字过长，请选择贴合内容或分成两篇。';
 else if([1,4].includes(p.mode)&&(e.length<2||e.length>4))warn='请填写 2 到 4 行。';
 else if(p.mode==3&&blocks(p.body).length<2)warn='在两条帖子之间留一个空行。';
 else if(p.mode==6&&!pic(p.custom||PHOTOS[p.ref]))warn='等图片载入，或选择本机图片。';
 else if(p.mode==5){let a=numeric(p);if(a.nums.length!=2||a.nums.some(v=>!v[0]||!v[1]||!isFinite(+v[1])||+v[1]<0)||!a.note.trim())warn='请填两个非负数、名称和数据说明。'}
 $('warning').textContent=warn;$('download').disabled=!!warn;$('copy').disabled=!!warn&&!warn.includes('图片')&&!warn.includes('文字过长');
 $('counter').textContent=[...p.body.replace(/\s/g,'')].length+' 字'+(p.mode===3?'  ·  '+blocks(p.body).length+' 帖':'');
 $('dim').textContent='1080 × '+C.height+'  ·  PNG';
 $('bar').checked=pref.bar;$('native').className=pref.native?'active':'';$('poster').className=pref.native?'':'active';
 syncLayout();
 Array.from($('themes').children).forEach((el,i)=>el.classList.toggle('active',i==(pref.layout==='old'?pref.theme:pref.shade)))
}
function refOptions(p,image){return '<label class="lab">'+(image?'现场画面':'引用原文')+'</label><select id="refsel" aria-label="选择出处">'+(image&&!PHOTOS[p.ref]?'<option value="" selected disabled>选择相关画面</option>':'')+ids.filter(k=>!image||PHOTOS[k]).map(k=>'<option value="'+k+'" '+(k==p.ref?'selected':'')+'>'+k+'　'+esc(SRC[k].cn)+' · '+SRC[k].year+'　'+esc(POSTS[k].title)+'</option>').join('')+'</select>'}
function extras(){
 let p=current(),m=p.mode,e=esc(p.extra),html='';
 if(m==1||m==4)html='<label class="lab" for="extra">'+(m==1?'对话，每行一句':'选项，每行一个，图片不统计投票')+'</label><textarea id="extra" maxlength="320" spellcheck="false">'+e+'</textarea>';
 if(m==3)html='<p>用空行隔开两条帖子。单次换行留在同一条里。</p>';
 if(m==2)html=refOptions(p,false)+'<p>'+esc(SRC[p.ref].zh)+'</p>';
 if(m==5){let a=numeric(p),arr=[...(a.nums[0]||[]),...(a.nums[1]||[]),a.unit,a.note];html='<label class="lab">两项比较，使用同一个单位</label><div class="fields">'+['名称 A','数值 A','名称 B','数值 B','单位','假设或数据出处'].map((k,i)=>'<input data-field="'+i+'" aria-label="'+k+'" placeholder="'+k+'" maxlength="'+[9,8,9,8,5,28][i]+'" value="'+esc(arr[i])+'">').join('')+'</div>'}
 if(m==6)html=(p.custom?'<div class="fields"><input id="ownCredit" placeholder="我的图片说明" maxlength="31" value="'+esc(p.credit)+'"></div>':refOptions(p,true))+'<input type="file" accept="image/*" hidden id="photofile"><button id="ownphoto">使用本机图片</button>'+(p.custom?'<button id="stock">换回访谈帧</button>':'');
 $('extras').innerHTML=html;
 if($('extra'))$('extra').oninput=e=>change({extra:e.target.value});
 if($('refsel'))$('refsel').onchange=e=>{change({ref:e.target.value});extras()};
 if(m==5)document.querySelectorAll('[data-field]').forEach(input=>input.oninput=()=>{let a=Array.from(document.querySelectorAll('[data-field]'),i=>i.value.replaceAll('|',' '));change({extra:a[0]+'|'+a[1]+'\n'+a[2]+'|'+a[3]+'\n'+a[4]+'\n'+a[5]})});
 if(m==6){$('ownphoto').onclick=()=>$('photofile').click();$('photofile').onchange=e=>upload(e.target.files[0],false);
 if(p.custom){$('ownCredit').oninput=e=>change({credit:e.target.value});$('stock').onclick=()=>{change({custom:'',credit:''});extras()}}}
 let s=SRC[p.ref];
 $('source').innerHTML='<summary>灵感出处　'+esc(s.cn)+' · '+s.year+'</summary><div id="credit">'+esc(s.occasion)+'　'+esc(s.level)+'<p>'+esc(s.zh)+'</p>'+(s.lang==='中文'?'发言原文':'发言中译')+'。正文和举例由作者另写。<p><a target="_blank" rel="noopener" href="'+esc(s.source)+'">查原文 ↗</a>'+(s.video?'<a rel="noopener" target="_blank" href="'+esc(s.video)+'">看视频 ↗</a>':'')+(p.n&&POSTS[p.n]?'<details><summary>对照原口播 · 第 '+p.n+' 条</summary><p>'+esc(SRC[p.n].script)+'</p></details>':'')+'</p></div>'
}
function show(id2){
 if(!POSTS[id2]&&!drafts[id2])id2='29';id=id2;let p=current();
 $('body').value=p.body;$('name').value=pref.name;$('handle').value=pref.handle;
 $('reset').textContent=POSTS[id]?'恢复示例':'删除草稿';$('mode').value=p.mode;$('title').textContent=p.title;$('num').textContent=p.n?'第 '+p.n+' 条　/　'+p.cat:'自己的草稿';
 $('face').style.backgroundImage=pref.avatar?'url('+pref.avatar+')':'';$('clearface').hidden=!pref.avatar;
 Array.from($('switcher').children).forEach((el,i)=>el.classList.toggle('active',id===alternates[i]));
 extras();preview();save()
}
function page(v){for(let t of ['edit','list','refs'])$(t).hidden=v!==t;document.querySelectorAll('[data-view]').forEach(el=>el.classList.toggle('active',el.dataset.view===v));if(v==='list')library();window.scrollTo(0,0)}
function go(k){show(k);try{history.replaceState(null,'','#'+k)}catch{}page('edit')}
document.querySelectorAll('[data-view]').forEach(el=>el.onclick=()=>page(el.dataset.view));
$('choose').onclick=()=>page('list');
$('switcher').innerHTML=modes.map((s,i)=>'<button title="第 29 条 · '+s+'写法"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="'+pathIcons[i]+'"/></svg>'+s+'</button>').join('');
Array.from($('switcher').children).forEach((el,i)=>el.onclick=()=>go(alternates[i]));
$('mode').innerHTML=modes.map((s,i)=>'<option value="'+i+'">'+s+'</option>').join('');
$('mode').onchange=e=>{
 let m=+e.target.value,p=current(),ar=p.acc||{};ar[p.mode]=p.extra;
 let extra=ar[m]??({1:'',4:'',5:'甲|\n乙|\n个\n'}[m]||'');
 let ref=p.ref;
 if(m==6&&!PHOTOS[p.ref])toast('原条目没有截图，先选一张相关画面。');
 change({mode:m,extra,acc:ar,ref});extras()
};

function style(p){Object.assign(pref,p);preview();save()}
function syncLayout(){
 let old=pref.layout==='old',t=$('themes'),p=current();
 $('meta').hidden=old;
 if(t.dataset.old!==String(old)){
 t.dataset.old=String(old);
 t.innerHTML=(old?['雾蓝','深夜','暖纸','松绿']:['纯白','纯黑','深蓝']).map((s,i)=>'<button aria-label="'+s+'" title="'+s+'" style="background:'+(old?colors[i][1]:xp[i][0])+'"></button>').join('');
 Array.from(t.children).forEach((el,i)=>el.onclick=()=>style(old?{theme:i}:{shade:i}))}
 for(let el of document.querySelectorAll('[data-viewmode]'))el.classList.toggle('active',el.dataset.viewmode===pref.layout);
 for(let k of ['sample','nav','follow','date'])$(k).checked=pref[k];
 if(document.activeElement!==$('when'))$('when').value=pref.when||START;
 $('layouthelp').textContent=old?'':p.mode===3?'串帖使用时间线布局':!pref.handle.trim()&&pref.sample?'示例账号仅供预览，导出不带占位符':'';
 $('sample').disabled=!!pref.handle.trim();$('follow').disabled=$('nav').disabled=pref.layout!=='post'||p.mode===3
}
for(let k of ['sample','nav','follow','date'])$(k).onchange=e=>style({[k]:e.target.checked})
$('when').onchange=e=>style({when:e.target.value,date:!!e.target.value})
$('now').onclick=()=>style({when:localTime(),date:true})
for(let el of document.querySelectorAll('[data-viewmode]'))el.onclick=()=>style({layout:el.dataset.viewmode,native:el.dataset.viewmode!=='old'})
$('native').onclick=()=>style({native:true});$('poster').onclick=()=>style({native:false});
$('less').onclick=()=>style({size:Math.max(-12,pref.size-3)});$('more').onclick=()=>style({size:Math.min(18,pref.size+3)});
$('bar').onchange=e=>style({bar:e.target.checked});$('body').oninput=e=>change({body:e.target.value});
for(let k of ['name','handle'])$(k).oninput=e=>style({[k]:e.target.value});
$('tip').onclick=()=>{let m=current().mode;popup('<h2>'+m+'怎么写</h2><p>'+['开头说一句自己愿意认领的判断。接一个例子，说完就停。','让两句话之间的落差替你表达态度。虚构的对话，记得在正文交代。','第一句写自己的反应。下方的引文单独留给原作者。','每段只推进一步。把中途改变主意的具体原因也写出来。','两个选项最好各有代价。可以加第三项，指出还缺哪条信息。','比较的范围和单位保持一致。假设就写假设，实测就附上出处。','写你看见的细节。原片时间码随图保留，避免让人误会是嘉宾发的帖。'][m]+'</p><pre>'+esc(TIPS[m])+'</pre><button class="b primary" id="grab">复制空白模板</button>');$('grab').onclick=()=>copyText(TIPS[m])};
function fresh(){
 let p=current(),k='mine'+(Date.now());drafts[k]={...structuredClone(p),body:'',title:'新帖子',n:'',cat:'我的草稿',extra:p.mode===5?'甲|\n乙|\n个\n':'',acc:{},custom:'',credit:''};go(k);$('body').focus()
}
$('blank').onclick=fresh;
$('fork').onclick=()=>{let p=current(),k='mine'+Date.now();drafts[k]={...structuredClone(p),title:'我的改写',n:'',cat:'我的草稿'};go(k);$('body').focus();toast('已复制到我的草稿，原帖保留')};
$('reset').onclick=()=>{if(!drafts[id]){toast('当前就是示例原稿');return}let orig=!!POSTS[id];if(!confirm(orig?'恢复这篇示例？对这篇的修改将被清除。':'删除这篇自建草稿？'))return;delete drafts[id];go(orig?id:'29')};
$('face').onclick=()=>$('avatarfile').click();$('avatarfile').onchange=e=>upload(e.target.files[0],true);
$('clearface').onclick=()=>{style({avatar:''});show(id)};
async function upload(f,head){
 if(!f)return;const k=id;
 try{let im=await createImageBitmap(f),cv=document.createElement('canvas'),s=Math.min(1,(head?300:1450)/Math.max(im.width,im.height));cv.width=im.width*s;cv.height=im.height*s;cv.getContext('2d').drawImage(im,0,0,cv.width,cv.height);im.close();let url=cv.toDataURL('image/jpeg',.9);
 if(k!==id)return;if(head)style({avatar:url});else change({custom:url});show(id)}catch{toast('无法打开图片，请选 PNG 或 JPG。')}
}
function download(blob,name){let url=URL.createObjectURL(blob),a=document.createElement('a');a.download=name;a.href=url;a.click();setTimeout(()=>URL.revokeObjectURL(url),5000)}
$('download').onclick=()=>{let name=(current().n||'我的')+'-'+modes[current().mode]+'.png';let keep=pref.sample;try{pref.sample=false;render();C.toBlob(b=>download(b,name))}finally{pref.sample=keep;preview()}};
async function copyText(t){
 try{await navigator.clipboard.writeText(t);toast('已复制');if($('popup').open)$('popup').close()}
 catch{let area=document.createElement('textarea');($('popup').open?$('panel'):document.body).append(area);area.value=t;area.select();let ok=document.execCommand('copy');area.remove();if(ok){$('popup').close();toast('已复制')}else{popup('<textarea id="manual">'+esc(t)+'</textarea>');$('manual').select()}}
}
$('copy').onclick=()=>copyText(plain(current()));
$('backup').onclick=()=>{let list=Object.keys(drafts);if(!list.length)list=[id];download(new Blob(['\ufeff'+list.map(k=>'—— '+k+' · '+modes[(drafts[k]||POSTS[k]).mode]+' ——\n\n'+plain(drafts[k]||POSTS[k])).join('\n\n\n')],{type:'text/plain;charset=utf8'}),'观点帖-文字草稿.txt')};

