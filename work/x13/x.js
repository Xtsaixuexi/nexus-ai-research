const xp=[
 ['#fff','#0f1419','#536471','#eff3f4','#cfd9de','#1d9bf0','#f7f9f9'],
 ['#000','#e7e9ea','#71767b','#2f3336','#333639','#1d9bf0','#16181c'],
 ['#15202b','#f7f9f9','#8b98a5','#38444d','#425464','#1d9bf0','#1e2b39']];
const symbols=[
'M8.45 19.15C5.3 18.8 2.3 15.8 2.3 11.4C2.3 6.9 5.9 3.4 10.4 3.4H13.6C18.3 3.4 21.7 6.9 21.7 11.3C21.7 15.9 17.3 19.3 9.35 22.1V19.2Z',
'M1.8 8.6 6.1 4.3 10.4 8.6M6.1 4.6v11a3.4 3.4 0 003.4 3.4h3.4M22.2 15.4 17.9 19.7 13.6 15.4M17.9 19.4v-11A3.4 3.4 0 0014.5 5h-3.4',
'M12 21.1C7.2 17.9 2.2 14.1 2.2 8.8C2.2 5.1 4.5 3.1 7.3 3.1C9.6 3.1 11.15 4.2 12 6.2C12.85 4.2 14.4 3.1 16.7 3.1C19.5 3.1 21.8 5.1 21.8 8.8C21.8 14.1 16.8 17.9 12 21.1Z',
'M5 3h14v18l-7-4.7L5 21Z',
'M12 15V3M6.5 8.6 12 3l5.5 5.6M3.4 13.2v5.4a2 2 0 002 2h13.2a2 2 0 002-2v-5.4',
'M4.4 10.5V21M9.4 3V21M14.6 8V21M19.6 12V21',
'M10.7 4 2.8 12 10.7 20M3 12H21'];
function sym(i,x,y,d,col,th=1.9){
 ctx.save();ctx.translate(x-d/2,y-d/2);ctx.scale(d/24,d/24);ctx.strokeStyle=col;ctx.lineWidth=th;ctx.lineJoin='round';ctx.lineCap='round';ctx.stroke(new Path2D(symbols[i]));ctx.restore()
}
function xmark(x,y,d,col){
 ctx.save();ctx.fillStyle=col;ctx.translate(x-d*.5,y-d*.5);ctx.scale(d/24,d/24);
 ctx.fill(new Path2D('M1.4 1.6H8.2L14.05 9.4L20.8 1.6H23L15.05 10.78L23.6 22.4H16.8L10.5 13.9L3.15 22.4H.9L9.46 12.55ZM4.6 3.2L17.59 20.8H20.4L7.4 3.2Z'),'evenodd');ctx.restore()
}
function xgrok(x,y,d,col){
 ctx.save();ctx.translate(x-d/2,y-d/2);ctx.scale(d/24,d/24);ctx.fillStyle=col;
 ctx.fill(new Path2D('M2 23L8.5 12.8 22.8 1 16.3 11.5ZM4.3 17.8C-.5 10 6.1 0 15.6 3.6L13.5 5.45C7.5 4.2 3 10.2 5.75 15.6ZM19.7 6.2C24.5 14 17.9 24 8.4 20.4L10.5 18.55C16.5 19.8 21 13.8 18.25 8.4Z'));ctx.restore()
}
function xHandle(){let t=pref.handle.trim().replace(/^@+/,'');return t?'@'+t:(pref.sample?'@your_handle':'')}
function stamp(short=false){
 let d=new Date(pref.when||START);if(!pref.date||!Number.isFinite(d.getTime()))return '';
 let h=d.getHours(),day=(d.getMonth()+1)+'月'+d.getDate()+'日';
 return short?day:(h>=12?'下午':'上午')+(h%12||12)+':'+String(d.getMinutes()).padStart(2,'0')+' · '+d.getFullYear()+'年'+day
}
function xdraw(p,fs,draw){
 const [bg,ink,gray,hair,edge,blue,wash]=xp[pref.shade],s=SRC[p.ref],m=p.mode;
 const thread=m===3&&blocks(p.body).length>1,feed=pref.layout==='line'||thread,share=pref.layout==='share'&&!thread;
 const name=pref.name.trim()||'再想一步',handle=xHandle(),showbar=pref.bar;
 const margin=feed?39:44,ax=margin,dia=feed?110:116,right=1080-margin,start=feed?ax+dia+29:margin,wide=right-start;
 let y=feed?36:0;
 function measure(t,size,bold=400){font(size,bold);return ctx.measureText(t).width}
 function type(t,x,yy,size,col,bold,w){if(draw)label(t,x,yy,size,col,bold,w)}
 function paragraph(t,x,w,size,col=ink,lh=1.4,gap=.73){
   let step=Math.round(size*lh);
   for(let row of rowsOf(t,w,size)){
     if(!row){y+=Math.round(size*gap);continue}
     if(draw){
      let dx=x;font(size);let chunks=row.split(/(https?:\/\/[^\s，。！？、」]+|@[a-zA-Z0-9_]+|#[\u3400-\u9fffa-zA-Z0-9_]+)/g);
      for(const frag of chunks){if(!frag)continue;label(frag,dx,y+step*.51,size,/^(?:https?:\/\/|@|#)/.test(frag)?blue:col,400,w+3);dx+=ctx.measureText(frag).width}
     }y+=step
   }
 }
 function dots(yy){if(!draw)return;for(let i=0;i<3;i++)dot(right-41+i*17,yy,5,gray)}
 function tools(yy){
 if(!draw)return;
 let xs=feed?[start+23,start+wide*.222,start+wide*.438,start+wide*.644,right-99,right-19]:[margin+34,margin+wide*.27,margin+wide*.50,margin+wide*.736,right-34];
 (feed?[0,1,2,5,3,4]:[0,1,2,3,4]).forEach((i,k)=>{let x=xs[k];sym(i,x,yy,feed?47:57,gray,i===5?2.2:1.85)})
 }
 function sourcePic(x,cy,r){
 if(!draw)return;
 let im=p.ref==='29'?pic(PHOTOS[p.ref]):null;
 if(im){ctx.save();ctx.beginPath();ctx.arc(x,cy,r,0,Math.PI*2);ctx.clip();let n=im.height*.63;ctx.drawImage(im,im.width*.67-n/2,im.height*.36-n/2,n,n,x-r,cy-r,2*r,2*r);ctx.restore()}
 else{dot(x,cy,r,ink);ctx.font='bold '+(r*1.95)+'px Georgia';ctx.textAlign='center';ctx.textBaseline='middle';ctx.fillStyle=bg;ctx.fillText('“',x,cy+r*.44)}
 }
 function quote(){
 let pad=31,x=start+pad,w=wide-pad*2,top=y,k=Math.min(42,fs),head=Math.min(39,k);
 y+=31;
 sourcePic(x+28,y+28,28);
 let nw=Math.min(measure(s.cn,head,700),w*.52),info=s.kind+(s.lang==='中文'?'原文':'中译')+' · '+(s.date||s.year+'年');
 type(s.cn,x+74,y+28,head,ink,700,nw+4);
 let p0=x+74+nw+18;
 if(measure(info,head-3)>x+w-p0) info=s.kind+(s.lang==='中文'?'原文':'中译')+' · '+s.year+'年';
 type(info,p0,y+28,head-3,gray,400,x+w-p0);
 y+=73;
 paragraph(s.zh,x,w,k,ink,1.38);
 y+=15;
 let labelText=s.show+(s.level==='原话时段'?'  ·  '+s.anchor:'');
 if(measure(labelText,33)>w)paragraph(labelText,x,w,31,gray,1.28);else{type(labelText,x,y+20,33,gray,400,w);y+=40}
 y+=31;
 if(draw)box(start,top,wide,y-top,43,null,edge,2.4)
 }
 function additional(){
 if(![1,2,4,5,6].includes(m))return;y+=28;
 if(m===1){
  options(p.extra).slice(0,4).forEach((t,i)=>{if(i)y+=18;paragraph('「'+t+'」',start,wide,fs,ink,1.38)})
 }else if(m===2){quote()}
 else if(m===4){
 options(p.extra).slice(0,4).forEach((t,i)=>{
 let z=Math.min(fs,40);while(z>32&&measure(t,z,700)>wide-84)z-=1;
 let ar=rowsOf(t,wide-86,z),step=z*1.32,height=Math.max(94,step*ar.length+35);
 if(draw){box(start+1,y,wide-2,height,47,null,blue,3);ar.forEach((row,j)=>label(row,start+wide*.5,y+height*.5+step*(j-(ar.length-1)*.5),z,blue,700,wide-62,'center'))}
 y+=height+17
 });y-=17
 }else if(m===5){
  let {nums,unit,note}=numeric(p),max=Math.max(...nums.map(a=>+a[1]||0),1),top=y;y+=29;
  nums.forEach(([k,v],i)=>{
   type(k||'—',start+34,y+27,38,ink,700,wide*.55);
   if(draw){label((v||0)+' '+unit,right-32,y+27,37,ink,600,wide*.345,'right');line(start+34,y+73,wide-68,hair,19);let len=(wide-68)*(+v||0)/max;if(len>0&&isFinite(len))line(start+34,y+73,len,i?blue:gray,19)}
   y+=120
  });
  paragraph(note||' ',start+34,wide-68,31,gray,1.34);y+=30;if(draw)box(start,top,wide,y-top,43,null,edge,2.4)
 }else if(m===6){
  let im=pic(p.custom||PHOTOS[p.ref]),h=Math.round(wide*9/16);
  if(draw){ctx.save();box(start,y,wide,h,43,wash);ctx.clip();if(im)fillPic(im,start,y,wide,h);else label('选择配图',start+wide/2,y+h/2,36,gray,500,wide,'center');ctx.restore();box(start,y,wide,h,43,null,edge,2)}
  y+=h;let t=p.custom?p.credit:s.cn+' · '+s.show+' · '+s.anchor;
  if(t){y+=15;paragraph(t,start,wide,33,gray,1.32)}
 }
 }
 const txt=p.body.trim()||'写下你的想法…';
 if(feed){
  let parts=thread?blocks(txt):[txt];
  parts.forEach((t,i)=>{
   let top=y,mid=y+23;
   if(draw)avatar(ax,y,dia);
   let nw=Math.min(measure(name,42,700),wide*.5);
   type(name,start,mid,42,ink,700,nw+4);
   let next=start+nw+15,dm=stamp(true),dw=dm?measure(' · '+dm,37):0;
   let room=right-78-next-dw;
   if(room>60&&handle){type(handle,next,mid,37,gray,400,room);next+=Math.min(room,measure(handle,37))}
   if(dm) type((handle?' · ':'')+dm,next,mid,37,gray,400,dw+2);
   dots(mid);
   y+=59;paragraph(t,start,wide,fs,ink,1.38,.76);
   if(!thread)additional();
   if(showbar){y+=46;tools(y);y+=29}
   if(i<parts.length-1){y+=49;if(draw)box(ax+dia/2-3,top+dia+12,6,y-top-dia-25,3,edge)}
  });y+=34;if(draw)line(0,y-3,1080,hair,3)
 }else{
  if(!share&&pref.nav&&(pref.native||m!==6)){if(draw){sym(6,margin+29,66,59,ink,2.25);label('帖子',margin+157,66,54,ink,700)}y+=136}
  else y+=37;
  let x=margin+dia+29;
  if(draw){avatar(margin,y,dia);
    if(share){xmark(right-44,y+48,77,ink)}
    else{if(pref.follow){const width=180,hh=85;box(right-350,y+15,width,hh,hh/2,ink);label('关注',right-350+width/2,y+56,40,bg,700,width,'center')}
     xgrok(right-113,y+56,58,gray);dots(y+56)}}
  let nameWidth=right-x-(share?105:pref.follow?379:165);
  type(name,x,y+(handle?29:57),45,ink,700,nameWidth);
  if(handle)type(handle,x,y+86,40,gray,400,nameWidth);
  y+=dia+38;paragraph(txt,margin,wide,fs,ink,1.39,.83);additional();
  let when=stamp();
  if(when){y+=36;type(when,margin,y+24,39,gray,400,wide);y+=50}
  if(showbar){y+=34;if(draw&&!share)line(margin,y,wide,hair,3);tools(y+65);y+=131;if(draw&&!share)line(0,y,1080,hair,3);y+=share?8:4}
  else y+=41
 }
 return Math.ceil(y)
}
function render(){
 if(pref.layout==='old')return oldRender();
 let p=current(),feed=pref.layout==='line'||p.mode===3,fs=(feed?44:pref.layout==='share'?49:51)+pref.size;
 let h=xdraw(p,fs,false),fixed=!pref.native;
 if(fixed&&h<1120&&!feed&&pref.size===0){while(h<1120&&fs<57)h=xdraw(p,++fs,false)}
 if(fixed)while(h>1435&&fs>32)h=xdraw(p,--fs,false);
 let tall=fixed?h>1440:h>7600;
 C.width=1080;C.height=fixed?1440:Math.min(7600,h);
 ctx.fillStyle=xp[pref.shade][0];ctx.fillRect(0,0,1080,C.height);
 let extra=fixed&&pref.nav&&pref.layout==='post'&&!feed&&pref.bar&&1440-h>211;
 let y=fixed?Math.max(0,Math.round((1440-h-(extra?174:0))*(feed||pref.layout==='share'||!pref.nav ? .5 : .23))):0;
 ctx.save();ctx.translate(0,y);xdraw(p,fs,true);ctx.restore();
 if(extra){
   let yy=y+h+83,[bg,ink,gray,hair,edge,blue,wash]=xp[pref.shade];
   avatar(44,yy-51,102);label('发布你的回复',179,yy,43,gray,400,584);
   ctx.save();ctx.globalAlpha=.52;box(844,yy-45,192,90,45,ink);label('回复',940,yy,39,bg,700,173,'center');ctx.restore();
   line(0,yy+89,1080,hair,3)
 }
 return {overflow:tall,h,fs}
}
