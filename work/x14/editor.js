const SRC={},PHOTOS={},order=[...D.art,...all.map(o=>o.key).filter(k=>!D.art.includes(k))];
for(let k of order){
 let o=P[k];SRC[k]={cn:o.speaker||'@'+o.a,kind:'',date:o.date.replace(/-/g,'.'),year:o.date.slice(0,4),zh:o.abstract||o.note,show:''}
}
$('pick').innerHTML=order.map((k,i)=>'<option value="'+k+'">'+(i<16?String(i+1).padStart(2,'0'):'自写')+'　'+(P[k].label||P[k].title)+'</option>').join('');
const current=()=>({body:$('body').value,mode:2,ref:sel,extra:''});
function editor(){
 if(!P[sel])sel=D.art[0];let o=P[sel];$('pick').value=sel;$('by').value=pref.name;$('acc').value=pref.handle;$('color').value=pref.shade;$('ratio').value=pref.native?'post':'portrait';
 $('body').value=drafts[sel]??o.body??'';$('quote').innerHTML=esc(SRC[sel].zh)+'<div class="refs">'+(sel==='009475'?link(P['239007'].url,'首帖'):'')+link(o.url,'@'+o.a)+link(o.source,'延伸阅读')+'</div>';preview()
}
function preview(){
 let s=render(),empty=!$('body').value.trim(),pending=pref.avatar&&!pic(pref.avatar);
 $('dim').textContent=C.width+' × '+C.height+'　PNG';$('count').textContent=$('body').value.trim().length+' 字';
 $('status').textContent=s.overflow?'超出版面。请选择贴合正文或缩短文字。':pending?'头像加载中…':empty?'请填入自己的评论。':'';
 $('down').disabled=!!(s.overflow||empty||pending);$('copy').disabled=empty;$('unset').hidden=!pref.avatar;
}
$('pick').onchange=e=>{sel=e.target.value;editor()};$('body').oninput=e=>{drafts[sel]=e.target.value;preview();save()};$('back').onclick=()=>read(sel);
$('reset').onclick=()=>{if(drafts[sel]!==undefined&&!confirm('要恢复这篇的初始文字吗？'))return;delete drafts[sel];save();editor()};
$('color').onchange=e=>{pref.shade=+e.target.value;preview();save()};$('ratio').onchange=e=>{pref.native=e.target.value==='post';preview();save()};
$('by').oninput=e=>{pref.name=e.target.value;preview();save()};$('acc').oninput=e=>{pref.handle=e.target.value;preview();save()};
$('avatar').onclick=()=>$('upload').click();$('unset').onclick=()=>{pref.avatar='';preview();save()};
$('upload').onchange=async e=>{let f=e.target.files[0];if(!f)return;try{let im=await createImageBitmap(f),c=document.createElement('canvas');c.width=c.height=250;let s=Math.min(im.width,im.height);c.getContext('2d').drawImage(im,(im.width-s)/2,(im.height-s)/2,s,s,0,0,250,250);im.close();pref.avatar=c.toDataURL('image/jpeg',.92);preview();save()}catch{$('status').textContent='图片无法读取，请选择 JPG 或 PNG。'}};
$('down').onclick=()=>C.toBlob(b=>download(b,(P[sel].label||P[sel].title)+'.png'));
$('copy').onclick=async()=>{let s=[$('body').value.trim(),'相关材料',sel==='009475'?P['239007'].url:'',P[sel].url,P[sel].source].filter(Boolean).join('\n\n');try{await navigator.clipboard.writeText(s);$('status').textContent='已复制文字和出处。'}catch{let t=document.createElement('textarea');document.body.append(t);t.value=s;t.select();if(document.execCommand('copy')){t.remove();$('status').textContent='已复制文字和出处。'}else t.scrollIntoView()}};
function route(){let [v,k]=location.hash.slice(1).split('/');if(Object.hasOwn(P,k))sel=k;openTab(Object.hasOwn(headings,v)?v:'study')}
window.onhashchange=route;route();
