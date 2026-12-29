module.exports = function art(key,stage,ink,accent,base){
 const I=ink,A=accent,B=base,s=stage,pick=(...v)=>v[s],hi=n=>s===n?A:I;
 let out='';
 const draw=x=>{out+=x},each=(n,f)=>{for(let i=0;i<n;i++)f(i)},
 path=(d,c=I,w=6,o=1,f='none',dash='')=>draw(`<path d="${d}" stroke="${c}" stroke-width="${w}" stroke-linejoin="round" stroke-linecap="round" opacity="${o}" fill="${f}" stroke-dasharray="${dash||'none'}"/>`),
 line=(x,y,X,Y,c,w,o,dash)=>path(`M${x} ${y}L${X} ${Y}`,c,w,o,'none',dash),
 box=(x,y,w,h,c=I,fill='none',r=8,lw=5,o=1)=>draw(`<rect x="${x}" y="${y}" width="${w}" height="${h}" rx="${r}" fill="${fill}" stroke="${c}" stroke-width="${lw}" opacity="${o}"/>`),
 dot=(x,y,r,c=A,fill=B,w=6,o=1)=>draw(`<circle cx="${x}" cy="${y}" r="${r}" fill="${fill}" stroke="${c}" stroke-width="${w}" opacity="${o}"/>`),
 text=(x,y,v,z=42,c=I,weight=700)=>draw(`<text x="${x}" y="${y+z*.34}" fill="${c}" font-size="${z}" font-weight="${weight}" text-anchor="middle" font-family="Microsoft YaHei, PingFang SC, sans-serif">${v}</text>`),
 note=(...labels)=>text(450,457,pick(...labels),46,A),
 arrow=(x,y,X,Y,c=A,w=7)=>{
  const t=Math.atan2(Y-y,X-x);
  line(x,y,X,Y,c,w);
  for(const a of [-.63,.63])line(X,Y,X-22*Math.cos(t+a),Y-22*Math.sin(t+a),c,w)
 },
 cross=(x,y,r,c=A)=>{line(x-r,y-r,x+r,y+r,c,9);line(x-r,y+r,x+r,y-r,c,9)},
 tick=(x,y,r,c=A)=>path(`M${x-r} ${y}l${r*.7} ${r*.75}l${r*1.4} ${-r*1.6}`,c,10),
 clock=(x,y,r,k=0)=>{
 dot(x,y,r,I);each(12,i=>{let u=i*Math.PI/6;line(x+Math.cos(u)*r*.83,y+Math.sin(u)*r*.83,x+Math.cos(u)*r*.9,y+Math.sin(u)*r*.9,I,4)});
 line(x,y,x,y-r*.65,I,8);line(x,y,x+Math.sin(k)*r*.61,y-Math.cos(k)*r*.61,A,11);dot(x,y,9,A,A)
 },
 paper=(x,y,w,h,n=5,highlight=-1)=>{
 box(x,y,w,h,I,B,8,5);
 line(x+w*.13,y+h*.16,x+w*.47,y+h*.16,A,11);
 each(n,i=>line(x+w*.13,y+h*(.34+i*.55/n),x+w*(i%3===2?.67:.86),y+h*(.34+i*.55/n),highlight===i?A:I,highlight===i?12:6,highlight===i?1:.56))
 },
 grid=(x,y,w,h,n,m,c=I)=>{box(x,y,w,h,c,B,5,5);each(n-1,i=>line(x+w*(i+1)/n,y,x+w*(i+1)/n,y+h,c,3,.55));each(m-1,i=>line(x,y+h*(i+1)/m,x+w,y+h*(i+1)/m,c,3,.55))},
 bubble=(x,y,w,label,c=I)=>{box(x,y,w,102,c,B,35,5);path(`M${x+60} ${y+100}l-4 24 37-24`,c,5,1,B);text(x+w/2,y+50,label,39,c)},
 pair=(a,b)=>{text(218,355,a,40);text(682,355,b,40)},
 nodes=(labels,values)=>{
 each(3,i=>{const x=155+295*i,c=hi(i);if(i<2)arrow(x+112,192,x+180,192,I,5);dot(x,192,98,c,B,i===s?12:4);text(x,192,values[i],values[i].length>3?39:55,c);text(x,349,labels[i],39,c)})
 },
 col=i=>[160,450,740][i];
 switch(key){
 case 'G06':
   path('M60 252H737M319 252V91H824',I,30,.2);
   path(s===2?'M60 252H319V91H792':`M60 252H${s===0?587:720}`,A,11);
   path('M724 271h40v-35h40v-35h40v-35',I,9);
   dot(319,252,18,I,B);text(317,331,'岔路口',41);text(778,334,'楼梯',41);text(585,38,'绕行路线',37);
   const gx=pick(586,706,319);dot(gx,183,34,A,A);text(gx,182,'!',46,B);
   note('提醒发在哪儿','到了才知道','提前一个路口');break;
 case 'E03':
   each(10,i=>{let x=50+i*82;box(x,63,64,82,I,'none',6,4);cross(x+32,104,13,A)});
   arrow(450,170,450,218,I);paper(74,216,210,167,3,s===0?-1:1);
   arrow(315,302,411,302);text(551,302,'补入原文',47,s?A:I);dot(770,301,61,s===2?A:I);text(770,301,'?',69,s===2?A:I);
   note('十道错题','先把证据给足','答案有改善吗');break;
 case 'G01':
   clock(229,213,166,[.12,1.05,.53][s]);
   each(4,i=>{let y=61+89*i; text(539,y,'第'+(i+1)+'周',36);line(629,y,841,y,I,16,.2);line(629,y,629+[26,103,206][s],y,A,16,s===2||i===0?1:.35)});
   note('腾出的时间','给自己留一小时','连续四周');break;
 case 'W03':
   clock(186,218,140,pick(Math.PI,4.1,5.55));
   path('M341 218H423V104H501M423 218V327H501',I,6);
   each(2,i=>{let y=104+i*223;dot(518,y,15,hi(i+1),hi(i+1));text(689,y-24,i?'分数下降':'分数上升',44,hi(i+1));text(687,y+37,s===0?'？':s===1?'原因是什么':'下一步查什么',34,A)});
   note('还要等六小时','先写两种解释','提前决定怎么查');break;
 case 'E04':
   each(10,i=>{let x=75+i*83;line(x,81,col(1)+(i%5-2)*136,201,I,3,.27);dot(x,66,22,hi(0),hi(0))});
   each(5,i=>{let x=178+i*136;line(x,227,i%2?570:330,340,I,4,.4);grid(x-49,164,98,87,2,3,hi(1))});
   [330,570].forEach((x,i)=>{dot(x,345,47,hi(2),B,8);text(x,345,i?'乙':'甲',44,hi(2))});
   note('十个点子','五张跨页表','前两名换题再试');break;
 case 'G02':
   each(2,i=>{const x=217+i*457,r=122+i*122,t=pick(-.52,.42,-.22)*(i?-1:1),X=x+r*Math.sin(t),Y=61+r*Math.cos(t);
    line(x-129,61,x+129,61,I,10);line(x,61,x,61+r,I,3,.45,'6 10');
    path(`M${x-r*.61} ${61+r*.793}A${r} ${r} 0 0 0 ${x+r*.61} ${61+r*.793}`,A,5,.72,'none','7 10');
    line(x,61,X,Y,I,5);dot(x,61,10,A,A);dot(X,Y,18,A,B,10);path(`M${X} ${Y+19}v42h16m-16-17h12`,A,9);
    text(x,391,i?'双倍绳长':'原绳长',38)});
   note('同一把钥匙','摆十次要多久','先预测，再掐表');break;
 case 'F02':
   each(3,i=>{const x=col(i);text(x,50,['原方案','换模型','关查表'][i],42,hi(i));dot(x,187,71,hi(i),B,8);text(x,185,i===1?'乙':'甲',56,hi(i));line(x,259,x,300,I,4);grid(x-81,300,162,88,3,2);if(i===2)cross(x,344,51)});
   note('同一组财报题','每次只改一项','盲评并计时');break;
 case 'P02':
   paper(80,49,306,332,5,s?2:-1);if(s===0)box(104,226,257,107,I,I);
   else dot(238,233,57,A,'none',9);
   arrow(431,213,504,213);if(s===2)clock(685,210,144,.53);else{paper(557,50,258,330,4);box(572,136,225,166,B,B);text(684,213,s?'我的理由':'确认？',44,A)}
   note('遮住模型结论','选一个数字追问','五分钟谈分歧');break;
 case 'E02':
   [0,1].forEach(i=>{let y=116+i*192;text(106,y,i?'程序':'手算',45);line(215,y,804,y,I,6,.35);each(5,j=>{let x=234+j*143;dot(x,y,37,j===2&&s===2?A:I,B,5);text(x,y,j<2?['2','4'][j]:j===2&&s>0?(i?'6':'8'):'?',40,j===2?A:I)})});
   if(s===2)box(458,43,120,340,A,'none',60,8);
   note('只留一条输入','中间值逐步核对','第一处分歧');break;
 case 'X01':
   grid(60,61,330,288,4,5);box(65,66,320,49,hi(1),hi(1),0,1,.6);
   arrow(431,211,531,211);dot(697,211,131,hi(2),B,8);
   if(!s)cross(697,211,58);else if(s===1)text(697,208,'空表',53,A);else tick(689,221,66);
   note('程序卡住了','保留出错的输入','每次发布前再测');break;
 case 'G07':
   path('M158 71L83 112 30 209 108 247 143 201V372H366V201L400 247 478 209 420 112 350 71 303 59Q252 161 204 59Z',I,7,1,B);
   text(255,239,'%',114,A);
   each(2,i=>{const y=121+175*i;path(`M521 ${y}l47-60h274v120H568Z`,hi(i),6);dot(571,y,9,A,A);text(706,y,i?'立减':'打折',49,hi(i))});
   note('球衣怎么买','两种优惠怎么算','换你来出题');break;
 case 'W06':
   each(5,i=>{let w=(5-i)*65;box(68,55+67*i,w,37,i===s*2?A:I,i===s*2?A:I,9,1,i===s*2?1:.36)});
   arrow(437,216,539,216);dot(685,180,117,I,B,10);line(772,264,849,344,I,20);text(685,180,pick('报错','猜测','验证'),54,A);
   note('先盖住补丁','把输入缩到最短','自己猜一次');break;
 case 'F01':
   box(591,35,260,356,A,A,4,1,.1);line(589,35,589,390,A,5,1,'10 13');
   text(311,68,'调参区',40);text(723,68,'最后一年',40,A);
   each(5,i=>{let d='M55 344';each(9,j=>d+=`L${99+j*58} ${321-17*j+Math.sin(i*6.1+j*i+4)*42+i*12}`);path(d,i===2?A:I,i===2?8:4,i===2||s===0?1:.3)});
   if(s<2){path('M678 233v-36a45 45 0 0 1 90 0v36',A,10);box(649,224,148,105,A,A);dot(723,275,14,B,B)}
   else text(723,251,'？',110,A);
   note('多次调参示意','封存最后一年','只检验一次');break;
 case 'P03':
   box(66,60,313,302,I,B,10,8);line(67,173,377,173,I,6);line(114,110,114,145,A,11);line(114,206,114,258,A,11);
   path('M550 380V38H833V380M580 380V69H803V380',I,7);
   arrow(405,208,512,208);each(2,i=>{let x=i?581:68,w=i?222:309;line(x,390,x+w,390,hi(i),6);each(11,j=>line(x+j*w/10,390,x+j*w/10,390-(j%5?12:26),hi(i),4))});
   note('冰柜有多宽','门口有多宽','留够搬运空间了吗');break;
 default: more();
 }
 function more(){
 switch(key){
 case 'F03':
   each(3,i=>{let y=82+i*133; text(169,y,['元','万元','亿元'][i],47,hi(i));line(300,y,379,y,I,5);text(602,y,s===0?'80': ['8,000,000,000','800,000','80'][i],54,hi(i))});
   note('三个八十','同一笔营收举例','统一成元再核对');break;
 case 'G03':
   each(20,i=>{const x=58+i%5*98,y=62+Math.floor(i/5)*91;box(x,y,76,59,hi(0),i<s*5?A:B,28,4);each(3,j=>line(x+19+j*17,y+11,x+13+j*17,y+27,i<s*5?B:I,4))});
   if(s===2)clock(704,214,135,Math.PI);else{text(701,123,'面粉钱',48,hi(0));text(701,218,'=',63);text(701,308,'软件费',48,hi(1))}note('每天少扔二十个','假如刚好抵消','师傅的半小时');break;
 case 'W05':
   bubble(38,51,388,pick('最近还好吗','周六有空吗','一起散步吗'),A);bubble(120,247,304,s===1?'练习面试':'……');clock(664,214,163,pick(.7,1.7,3.14));
   note('发完短信之后','看看自己的日历','留出三十分钟');break;
 case 'E01':
   paper(40,43,307,335,5,s?1:-1);paper(542,43,307,335,5,s?3:-1);
   if(s===2)clock(444,218,128,2.75);else{arrow(361,139,515,139);arrow(515,280,361,280)}
   note('十对旧段落','模型圈出变化','人工查漏也要计时');break;
 case 'E05':
   paper(55,37,320,352,6);each(3,i=>dot(131+69*i,156+64*i,28,hi(1),'none',7));arrow(413,209,544,209);
   if(s===2)bubble(562,152,300,'再来一份？',A);else{paper(597,55,226,300,5,s);text(709,392,s?'附上页码':'原文',36)}
   note('先挑三处','手工核一次','有没有第二次需求');break;
 case 'F04':
   each(10,i=>{let x=30+i%5*170,y=40+Math.floor(i/5)*183;grid(x,y,151,152,2,3);if(i!==6){box(x+4,y+50,143,52,B,B,0,0);text(x+75,y+77,s===2?'−12':'(12)',39,s?A:I)}})
   note('十页难表','同一种错误？','括号里的负数');break;
 case 'G04':
   [47,258].forEach((x,i)=>{paper(x,68,178,285,4);box(x+10,169,158,89,B,B);text(x+90,211,'#18',44,hi(i))});
   arrow(467,210,555,210);dot(722,211,125,hi(2),B,7);text(722,211,['账本','重复？','付几次'][s],49,A);
   note('模拟账本','同一张票交两遍','会拦下第二次吗');break;
 case 'G05':
   paper(51,57,270,311,5,s);
   path('M404 289C428 172 496 123 554 140Q636 194 694 139C792 123 855 242 846 310C833 403 388 405 404 289Z',I,8);
   path('M492 213Q615 276 758 209',A,6,.6,'none','12 12');
   arrow(621,s===0?36:121,621,s===0?124:36);
   note('菜谱与手感','按下去多深','看面团怎么回弹');break;
 case 'W02':
   each(3,i=>{let x=col(i);paper(x-120,47,240,322,4);box(x-109,177,218,107,B,B);text(x,227,['6月1日','6月2日','6月3日'][i],44,hi(i));if(i===s)line(x-88,272,x+88,272,A,8)});
   note('同一份虚构合同','每次只改一个日期','退款期限跟着变吗');break;
 case 'E06':
   each(2,i=>{const x=56+461*i;grid(x,35,326,326,3,3);[0,4].forEach(j=>cross(x+54+109*(j%3),89+109*Math.floor(j/3),30,I));[1,6].forEach(j=>dot(x+54+109*(j%3),89+109*Math.floor(j/3),34,I,B,7));if(i===0||s===1){cross(x+272,307,30,A);line(x+20,55,x+305,340,A,7,.68)}else text(x+272,306,'?',65,A)});
   note('三子连线就赢','反过来，连线就输','该落在哪一格');break;
 case 'E08':
   bubble(39,52,337,'现在上线',hi(0));bubble(523,52,337,'再测一周',hi(1));arrow(269,197,619,293,A);arrow(632,197,277,293,I);pair(s===2?'怕错过时机':'顾虑甲',s===2?'怕漏掉问题':'顾虑乙');
   note('两种判断','交换立场','说出对方的顾虑');break;
 case 'W07':
   each(2,i=>{const y=132+i*178;text(130,y,i?'70%':'90%',63,hi(i));each(10,j=>{let c=j<(i?7:9)?hi(i):I;box(236+j*61,y-47,43,94,c,j<(i?7:9)?c:'none',6,4,j<(i?7:9)?1:.28)})});
   note('续约率假设','只改这一格','比较两次估值');break;
 case 'X02':
   each(2,i=>{let x=31+451*i;bubble(x,45,365,i?'想聊一聊':'想静一静',s===1?A:I);bubble(x+65,199,320,'我没事',hi(0));text(x+212,373,s===2?(i?'继续听？':'停下来？'):'……',42,A)});
   note('同一句话','两种上下文','回应能证明感受吗');break;
 case 'F07':
   each(2,i=>{let x=70+466*i;each(3,j=>paper(x+j*13,33+j*13,260,259,3));box(x+38,137,228,116,B,B);text(x+156,190,i?'谁来报？':'3 + 2 ≠ 6',42,hi(i+1))});pair('金额不符','归属不明');
   note('票据分两摞','程序逐张核算','人工复核留在哪');break;
 default:nodes(['提问','尝试','验证'],['01','02','03']);
 }
}
 return out;
}

