// Hand-drawn diagram layer for a transparent 900 x 510 viewBox.
module.exports = function art(key,stage,ink,accent,base){
 const I=ink,A=accent,B=base;
 let svg='';
 const loop=(n,f)=>{for(let i=0;i<n;i++) f(i)};
 const p=(d,c=I,w=6,f='none',opacity=1,dash='none')=>{
   svg+='<path d="'+d+'" stroke="'+c+'" stroke-width="'+w+'" fill="'+f+'" opacity="'+opacity+'" stroke-dasharray="'+dash+'" stroke-linecap="round" stroke-linejoin="round"/>';
 };
 const rect=(x,y,w,h,c=I,r=9,f='none',sw=6,op=1)=>{
   svg+='<rect x="'+x+'" y="'+y+'" width="'+w+'" height="'+h+'" rx="'+r+'" stroke="'+c+'" stroke-width="'+sw+'" fill="'+f+'" opacity="'+op+'"/>';
 };
 const oval=(x,y,rx,ry,c=I,w=6,f='none',op=1)=>{
   svg+='<ellipse cx="'+x+'" cy="'+y+'" rx="'+rx+'" ry="'+ry+'" stroke="'+c+'" stroke-width="'+w+'" fill="'+f+'" opacity="'+op+'"/>';
 };
 const circle=(x,y,r,c=I,w=6,f='none',op=1)=>oval(x,y,r,r,c,w,f,op);
 const label=(x,y,value,size=43,c=I)=>{
   svg+='<text x="'+x+'" y="'+(y+size*.34)+'" fill="'+c+'" font-size="'+size+'" font-family="Microsoft YaHei, PingFang SC, sans-serif" font-weight="700" text-anchor="middle">'+value+'</text>';
 };
 const note=value=>label(450,451,value,50,A);
 const tick=(x,y,w,c=A)=>p('M'+(x-w)+' '+y+' l'+(.72*w)+' '+(.72*w)+' '+(1.4*w)+' '+(-1.52*w),c,Math.max(7,w*.24));
 const star=(x,y,r,c=A)=>p('M'+x+' '+(y-r)+'v'+(r*2)+'M'+(x-r)+' '+y+'h'+(r*2),c,5);
 const arrow=(x,y,x1,y1,c=A)=>{
   const t=Math.atan2(y1-y,x1-x);
   p('M'+x+' '+y+'L'+x1+' '+y1,c,8);
   for(const a of [-.65,.65])p('M'+x1+' '+y1+'l'+(-22*Math.cos(t+a))+' '+(-22*Math.sin(t+a)),c,8);
 };
 switch(key){
 case 'N01':
   // A trial month ends at a fork. Neither exit is marked wrong.
   rect(53,61,392,305,I,23);
   p('M53 133H445M138 28V88M360 28V88',I,9);
   loop(30,i=>{
     const x=92+(i%6)*63,y=166+Math.floor(i/6)*41;
     circle(x,y,10,A,2,A,.25+.75*i/29);
   });
   p('M449 213H516Q564 213 564 164V143Q564 99 611 99H634M516 213Q564 213 564 262V283Q564 327 611 327H634',I,7);
   p('M616 83L636 99L616 115M616 311L636 327L616 343',I,7);
   circle(516,213,12,A,3,A);
   label(755,99,'继续',50);label(755,327,'转向',50);
   note('先试一个月，再做选择');
   break;
 case 'N02':
   // Mask just the byline on the second manuscript.
   loop(2,i=>{
     const x=58+i*482;
     p('M'+x+' 368V37h228l74 74v257Z');
     p('M'+(x+228)+' 37v74h74',I,5);
     p('M'+(x+39)+' 93h142',I,13);
     if(i===0)label(x+151,164,'你的名字',41,A);
     else rect(x+39,140,224,48,A,5,A,1);
     loop(4,j=>p('M'+(x+39)+' '+(227+j*33)+'h'+(j===3?141:222),I,7,'none',.56));
   });
   arrow(396,166,504,166);
   note('拿掉署名，还想做吗？');
   break;
 case 'N03':
   // Ten minutes occupies exactly one sixth of the dial.
   circle(240,212,179);
   p('M240 212V54A158 158 0 0 1 376.832 133Z',A,0,A,.29);
   p('M240 54A158 158 0 0 1 376.832 133',A,14);
   loop(12,i=>{
     const t=i*Math.PI/6;
     p('M'+(240+Math.cos(t)*145)+' '+(212+Math.sin(t)*145)+' l'+(13*Math.cos(t))+' '+(13*Math.sin(t)),I,5);
   });
   p('M240 84V212L354 146',A,9);
   circle(240,212,11,A,1,A);
   label(242,280,'10 分钟',39);
   label(657,115,'先不搜索',48);label(657,309,'写下猜想',48);
   p('M513 209H801',I,4,'none',.32);
   circle(657,209,10,A,2,A);
   note('每天留一点独自思考的时间');
   break;
 case 'N04':
   // Each open notebook has room for exactly one question.
   p('M119 287V44H363V288M85 305V75H329V305',I,5,'none',.35);
   rect(51,106,244,215,I,6,B,6);
   p('M87 149H203',I,12);
   loop(4,j=>p('M86 '+(194+j*29)+'h'+(j===3?103:172),I,6,'none',.6));
   p('M414 54V376',I,4,'none',.27,'9 14');
   rect(531,44,273,263,A,15,'none',7);
   loop(5,i=>p('M512 '+(86+i*45)+'h40',I,8));
   label(670,165,'?',121,A);p('M595 257H746',I,7);
   label(204,369,'同行的新论文',37);
   label(664,369,'我手上的难题',37);
   note('今天，先解开一个问题');
   break;
 case 'N05':
   // Regulation doubles-court proportions, with a ball travelling past the line.
   rect(32,158,414,191,I,2,'none',6);
   p('M33 181H445M33 326H445M125 181V326M353 181V326M125 254H353',I,4);
   p('M239 150V357',A,9);
   p('M111 275Q307 -28 550 95',A,6,'none',1,'10 15');
   circle(459,60,30,A,4,A);
   p('M433 46Q461 66 441 82M476 37Q452 57 485 73',B,4);
   circle(675,216,161,I,7);
   oval(675,216,83,161,I,5);
   p('M515 216H835M675 55V377M541 129Q675 173 809 129M541 303Q675 259 809 303',I,5);
   star(819,57,18);star(523,361,12);star(63,65,14);
   note('球场之外，还有整个世界');
   break;
 case 'N06':
   // The first step is an experiment, not a claimed result.
   p('M37 368H853',I,4,'none',.33);
   p('M64 367V283H321V184H578V85H836V367',I,6);
   rect(68,287,249,77,A,0,A,0);
   label(192,324,'做一次',43,B);
   label(450,279,'留证据',44);
   label(707,223,'再往前',44);
   circle(193,195,51,A,6);tick(191,196,26);
   p('M394 50H502V149H394ZM416 79H477M416 100H477M416 121H453',I,5);
   arrow(622,46,793,46,A);
   note('信心从第一小步开始');
   break;
 case 'N07':
   // Parallel horizons, sunrise and moon.
   p('M54 243H402M117 279H337M503 243H853M568 279H787',I,6);
   p('M123 242A105 105 0 0 1 333 242Z',A,5,A);
   loop(9,i=>{
     const a=Math.PI+(i+1)*Math.PI/10;
     p('M'+(228+133*Math.cos(a))+' '+(242+133*Math.sin(a))+' l'+(42*Math.cos(a))+' '+(42*Math.sin(a)),A,8);
   });
   p('M673 34A92 92 0 1 0 772 170A105 105 0 0 1 673 34Z',I,5,I);
   star(806,66,15);star(747,105,10);star(530,158,12);
   label(228,352,'清晨的热情',44);label(678,352,'夜里的踏实',44);
   note('为什么起床，为什么能安睡？');
   break;
 case 'N08':
   rect(43,109,298,203,I,10,'none',7);
   p('M49 116L192 222L335 116M47 307L153 195M337 307L231 195',I,5);
   circle(306,115,54,A,5,A);
   p('M285 94L327 136M285 136L327 94',B,10);
   arrow(382,215,498,215);
   loop(3,i=>{
     const y=81+i*106;
     rect(553,y,59,59,i===0?A:I,9,'none',6,i===0?1:.5);
     p('M654 '+(y+30)+'h'+(i===2?115:179),i===0?A:I,9,'none',i===0?1:.5);
   });
   tick(582,111,19);
   label(192,366,'收到拒信',40);
   label(700,396,'能做的事',40);
   label(450,468,'先挑一件，今天就能开始',46,A);
   break;
 }
 return svg;
};
