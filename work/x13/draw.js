const C=document.getElementById('art'),ctx=C.getContext('2d'),pictures=new Map(),FONT='Arial,"Microsoft YaHei UI","Microsoft YaHei","PingFang SC","Noto Sans CJK SC",sans-serif';
const colors=[
 ['#e5efff','#bcd6fb','#ffffff','#101823','#596b7c','#dce4eb','#1479d5','#ecf5ff'],
 ['#293a52','#101925','#0c141f','#f6f8fc','#a7b8ca','#314055','#72baff','#1c2b40'],
 ['#f8eedf','#ecd9c5','#fffdf8','#292018','#837266','#dfd7ce','#ab4a29','#f7ede4'],
 ['#d8f2ee','#9ccfc8','#ffffff','#122524','#547472','#d1e5e1','#007971','#e4f6f2']];
const icons=[
'M21 11.5a8.8 8.8 0 0 1-9 8.5H5l1.4-2.7A8 8 0 0 1 3 11C3 6.4 7 3 12 3s9 3.6 9 8.5Z',
'M2 8l4-4 4 4M6 4v11a3 3 0 0 0 3 3h3M22 16l-4 4-4-4M18 20V9a3 3 0 0 0-3-3h-3',
'M12 21C4 15 2 12 2 8a5.25 5.25 0 0 1 10-2 5.25 5.25 0 0 1 10 2c0 4-2 7-10 13Z',
'M6 3h12v18l-6-4-6 4Z',
'M12 15V3M7 8l5-5 5 5M4 14v5a1 1 0 0 0 1 1h14a1 1 0 0 0 1-1v-5'];
function pic(url){
 if(!url)return null;
 if(!pictures.has(url)){let im=new Image();pictures.set(url,im);im.onload=()=>preview();im.src=url}
 let im=pictures.get(url);return im.naturalWidth?im:null
}
function box(x,y,w,h,r,col,line=null,stroke=2){
 ctx.beginPath();ctx.roundRect(x,y,w,h,r);if(col){ctx.fillStyle=col;ctx.fill()}if(line){ctx.lineWidth=stroke;ctx.strokeStyle=line;ctx.stroke()}
}
function line(x,y,w,color,th=2){box(x,y,w,th,th/2,color)}
function dot(x,y,r,col){ctx.fillStyle=col;ctx.beginPath();ctx.arc(x,y,r,0,7);ctx.fill()}
function font(sz,weight=400){ctx.font=weight+' '+sz+'px '+FONT}
function label(t,x,y,sz,color,weight=400,max=1000,align='left'){
 font(sz,weight);ctx.textAlign=align;ctx.textBaseline='middle';ctx.fillStyle=color;
 if(ctx.measureText(t).width>max){while(t&&ctx.measureText(t+'…').width>max)t=t.slice(0,-1);t+='…'}
 ctx.fillText(t,x,y)
}
function fillPic(im,x,y,w,h){let s=Math.max(w/im.width,h/im.height);ctx.drawImage(im,x+(w-im.width*s)/2,y+(h-im.height*s)/2,im.width*s,im.height*s)}
function avatar(x,y,d){
 const im=pic(pref.avatar);ctx.save();ctx.translate(x,y);ctx.scale(d/100,d/100);ctx.beginPath();ctx.arc(50,50,50,0,7);ctx.clip();
 if(im)fillPic(im,0,0,100,100);
 else{let g=ctx.createLinearGradient(0,0,0,100);g.addColorStop(0,'#2254ab');g.addColorStop(.56,'#86c6f3');g.addColorStop(.8,'#ffbc78');ctx.fillStyle=g;ctx.fillRect(0,0,100,100);dot(64,36,14,'#ffdf9f');
 for(const [path,a] of [['M0 49L16 36L33 50L43 44L70 65L100 49V100H0Z','#2f78c5'],['M0 67L22 73L69 53L80 46L100 37V100H0Z','#133887'],['M0 52L26 67L60 76L100 92V100H0Z','#071d44']]){ctx.fillStyle=a;ctx.fill(new Path2D(path))}}
 ctx.restore()
}
function rowsOf(t,w,sz){
 font(sz);let out=[];
 for(const part of t.split('\n')){let base=out.length;
 if(!part.trim()){out.push('');continue}
 let l='';for(let a of part.match(/[0-9]+(?:[.]\d+)? ?(?:个月|分钟|万|元|亿|分|月|%|年|岁|单|张|日|米|厘米|页|小时)|[A-Za-z0-9.%-]+|./gu)||[]){
  let tokens=ctx.measureText(a).width>w?[...a]:[a];for(let k of tokens){
  if(ctx.measureText(l+k).width>w&&l){
   let tail='';if(/[（「“《【(]$/u.test(l)||/^[，。！？」：；、）】”》,.!?]/u.test(k)){let m=l.match(/([a-z0-9.%-]+|.)$/iu);if(m&&l.length>m[1].length){tail=m[1];l=l.slice(0,-tail.length)}}
   out.push(l.trimEnd());l=tail+k.trimStart()
  }else l+=k}
 }if(l)out.push(l.trimEnd());
 if(out.length>base+1){
  let prev=out.at(-2),last=out.at(-1),breaks=[];
  for(let z=1;z<prev.length;z++){let rest=prev.slice(z)+last;if(ctx.measureText(rest).width>w)continue;
   if(/[。！？；，、]/.test(prev[z-1])&&!/[」”）】]/.test(prev[z])&&z>=prev.length*.52)breaks.push(z)}
  let z=breaks.at(-1);
  if(!z&&ctx.measureText(last).width<sz*3.5&&prev.length>6){
   let n=prev.length-3;while(n>=3&&(/[A-Za-z0-9%., ]/.test(prev[n-1])||/[，。！？、」”）】]/.test(prev[n])))n--;
   if(n>2&&ctx.measureText(prev.slice(n)+last).width<=w)z=n}
  if(z){out[out.length-2]=prev.slice(0,z);out[out.length-1]=prev.slice(z)+last}
 }
 }return out
}
function blocks(s){return s.trim().split(/\n\s*\n/).filter(Boolean)}
function options(s){return s.trim().split(/\n/).map(t=>t.trim()).filter(Boolean)}
function numeric(p){let a=p.extra.split('\n');return {nums:a.slice(0,2).map(t=>t.split('|')),unit:a[2]||'',note:a[3]||''}}
function paint(p,fs,show){
 const [_,__,bg,ink,muted,rule,blue,wash]=colors[pref.theme],border=pref.native?0:57,L=border+53,W=1080-L*2,R=L+W;
 const source=SRC[p.ref],body=p.body.trim()||'写下你的想法…',mode=p.mode;
 let y=52;
 function para(t,x,w,sz,col=ink,lh=1.49){
   for(const l of rowsOf(t,w,sz)){if(!l){y+=Math.round(sz*.69);continue}if(show)label(l,x,y+sz*lh/2,sz,col,400,w+5);y+=Math.round(lh*sz)}
 }
 function author(yy,idx=0,count=1){
  if(!show)return;let size=count>1?78:96;
  avatar(L,yy,size);let x=L+size+23,dy=yy+size/2;
  label(pref.name.trim()||'再想一步',x,dy-(pref.handle&&count==1?20:0),count>1?36:42,ink,700,W-310);
  if(pref.handle&&count==1)label(pref.handle,x,dy+28,30,muted,400,W-180);
  if(count>1)label((idx+1)+' / '+count,R,dy,30,muted,400,120,'right');
  else for(let i=0;i<3;i++)dot(R-49+i*20,dy,5,muted)
 }
 let parts=blocks(body);
 if(mode===3&&parts.length>1){
 parts.forEach((t,i)=>{let top=y;author(top,i,parts.length);y+=84;para(t,L+101,W-103,fs,ink,1.44);
 if(i<parts.length-1){y+=38;if(show)box(L+37,top+91,5,y-top-107,2,rule)}})
 }else{
 author(y);y+=136;para(body,L,W,fs);y+=mode==0?0:31;
 if(mode==1){
 options(p.extra).slice(0,4).forEach((t,i)=>{
 const b=Math.min(fs,46),ls=rowsOf(t,W*.84-56,b),h=ls.length*Math.round(b*1.45)+39;
 font(b);let width=Math.min(W*.84,Math.max(...ls.map(l=>ctx.measureText(l).width))+64),right=i%2===0,xx=right?R-width:L;
 if(show)box(xx,y,width,h,right?[39,39,6,39]:[39,39,39,6],right?'#126bd1':wash);
 y+=19;para(t,xx+30,width-58,b,right?'#fff':ink,1.45);y+=40
 });y-=18
 }
 if(mode==2){
 const q=source.zh,b=Math.min(fs,42),lines=rowsOf(q,W-74,b),height=lines.length*Math.round(1.48*b)+171;
 if(show){box(L,y,W,height,35,null,rule,3);box(L+34,y+34,9,40,4,blue);label(source.cn,L+62,y+54,36,ink,700,W-260);label(source.lang=='中文'?'发言原文':'发言中译',R-36,y+54,28,muted,400,190,'right')}
 y+=98;para(q,L+37,W-74,b,ink,1.48);if(show)label(source.show+'  ·  '+source.year,L+37,y+32,28,muted,400,W-75);y+=73
 }
 if(mode==4){
 options(p.extra).slice(0,4).forEach((t,i)=>{
 let sz=Math.min(fs,38);font(sz);while(ctx.measureText(t).width>W-135&&sz>26){font(--sz)}
 let ls=rowsOf(t,W-135,sz);let h=ls.length*sz*1.38+44;
 if(show){box(L,y,W,h,Math.min(h/2,51),null,blue,3);label('ABCD'[i],L+54,y+h/2,34,blue,700,60,'center');ls.forEach((l,j)=>label(l,L+105,y+22+sz*1.38*(j+.5),sz,blue,500,W-128))}y+=h+19
 });y-=19
 }
 if(mode==5){
 let {nums,unit,note}=numeric(p),max=Math.max(...nums.map(a=>+a[1]||0),1),height=335;
 if(show){box(L,y,W,height,30,wash);nums.forEach(([k,v],i)=>{
 let yy=y+54+i*114;label(k||'—',L+36,yy,36,ink,600,W*.59);label((v||0)+' '+unit,R-36,yy,36,ink,600,W*.33,'right');line(L+36,yy+40,W-72,rule,20);let bl=(W-72)*(+v||0)/max;if(bl>0)line(L+36,yy+40,bl,i?blue:muted,20)
 });label(note,L+36,y+285,27,muted,400,W-72)}y+=height
 }
 if(mode==6){
 let im=pic(p.custom||PHOTOS[p.ref]),h=Math.round(W*9/16);
 if(show){ctx.save();box(L,y,W,h,32,wash);ctx.clip();if(im)fillPic(im,L,y,W,h);else label('选择配图',540,y+h/2,36,muted,500,W,'center');ctx.restore();
 label(p.custom?(p.credit||''):'画面  ·  '+source.cn+'   /   '+source.show+'   '+source.anchor,L,y+h+39,27,muted,400,W)}
 y+=h+(p.custom&&!p.credit?0:60)
 }
 }
 if(pref.bar){
 y+=46;
 if(show){line(L,y,W,rule);icons.forEach((a,i)=>{ctx.save();ctx.translate(L+8+i*(W-58)/4,y+39);ctx.scale(1.94,1.94);ctx.strokeStyle=muted;ctx.lineWidth=1.6;ctx.lineCap='round';ctx.lineJoin='round';ctx.stroke(new Path2D(a));ctx.restore()})}y+=124
 }else y+=52;
 return Math.ceil(y)
}
function oldRender(){
 const p=current(),native=pref.native,[from,to,bg]=colors[pref.theme];let fs=([57,54,52,47,48,50,49][p.mode])+pref.size;
 let h=paint(p,fs,false);
 while(h>(native?3200:1310)&&fs>31)h=paint(p,--fs,false);
 let overflow=h>(native?4000:1328);
 C.width=1080;C.height=native?Math.min(4100,h):1440;let offset=native?0:Math.max(54,Math.round((1440-h)/2));
 if(!native){const g=ctx.createLinearGradient(100,0,960,1440);g.addColorStop(0,from);g.addColorStop(1,to);ctx.fillStyle=g;ctx.fillRect(0,0,1080,1440);
 ctx.save();ctx.shadowBlur=54;ctx.shadowOffsetY=21;ctx.shadowColor='#0a1a3b20';box(57,offset,966,h,55,bg);ctx.restore()}
 else box(0,0,1080,h,0,bg);
 ctx.save();ctx.translate(0,offset);paint(p,fs,true);ctx.restore();return {overflow,h,fs}
}
