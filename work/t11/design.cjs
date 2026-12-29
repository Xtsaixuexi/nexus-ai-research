const extra=require('./extra-art.cjs')
function art(k,s,I,A,B){
 let o='';const a=x=>o+=x, pick=(...v)=>v[s],line=(x,y,X,Y,c=I,t=5)=>a(`<path d="M${x},${y}L${X},${Y}" stroke="${c}" stroke-width="${t}" stroke-linecap="round"/>`),txt=(x,y,t,f=44,c=I)=>a(`<text x="${x}" y="${y}" font-size="${f}" fill="${c}" text-anchor="middle" font-weight="700">${t}</text>`),box=(x,y,w,h,c=I,F=B,b=6,r=10)=>a(`<rect x="${x}" y="${y}" width="${w}" height="${h}" stroke="${c}" fill="${F}" stroke-width="${b}" rx="${r}"/>`),cir=(x,y,r,c=I,F=B,t=5)=>a(`<circle cx="${x}" cy="${y}" r="${r}" stroke="${c}" stroke-width="${t}" fill="${F}"/>`);
 if(k==='E07'){
 for(let i=0;i<10;i++){
 let x=(i%5)*151+148,y=106+Math.floor(i/5)*168,c=(s===0||i<5+s?A:I);
 if(!s){cir(x,y-17,33,c,c);a(`<path d="M${x-56} ${y+61}a56 46 0 0 1 112 0Z" fill="${c}"/>`)}
 else {box(x-53,y-55,106,130,c,B,4,3);line(x-30,y-25,x+13,y-25,c,8);line(x-30,y+4,x+31,y+4,c);if(s===1)line(x-30,y+31,x+16,y+31,c);else txt(x,y+55,i%4?'✓':'?',44,i%4?I:A)}
 }
 txt(450,457,pick('10 位工程师  ×  1 个问题','10 份年报，圈出承诺','兑现、落空、无法判断'),49,A)
 }else if(k==='F05'){
 for(let i=0;i<18;i++){let x=75+42*i,ht=Math.abs(11-i)*22;box(x,12*22+45-(i<12?ht:0),27,Math.max(ht,5),i<12?I:A,i<12?I:A,0,3)}
 line(60,310,840,310,I,3);txt(202,389,'每月 −10 万',42);txt(712,86,'第 12 个月',40,A);line(550,115,550,292,A,3);
 txt(450,493,pick('简化情景  /  初始资金 120 万','120 万 ÷ 10 万 ＝ 12 个月','等到第 18 个月末，还差 60 万'),43,A)
 }else if(k==='P01'){
 box(48,36,618,135,I,B,5,46);box(253,215,595,135,A,A,4,46);txt(357,122,pick('没关系，我理解你。','这次能重来吗？','刚才哪句话……'),46,I);txt(548,300,pick('换个回答','重新生成','让你难受了？'),46,B);
 a(`<path d="M122 309a54 54 0 1 1 48 12M122 268v42h-42" fill="none" stroke="${A}" stroke-width="10"/>`)
 txt(450,469,pick('对话  /  第 1 次','可以重答的关系','留一点时间，听对方说完'),43,A)
 }else if(k==='W04'){
 for(let i=0;i<3;i++){let x=200+247*i,y=200;cir(x,y,171,i===s?A:I,B,6);for(let j=0;j<12;j++){let r=j*Math.PI/6;line(x+145*Math.sin(r),y-145*Math.cos(r),x+155*Math.sin(r),y-155*Math.cos(r),i===s?A:I,5)}
 line(x,y,x,y-115,i===s?A:I,8);line(x,y,x+Math.cos(i*2)*89,y+Math.sin(i*2)*89,i===s?A:I,9);cir(x,y,13,i===s?A:I,i===s?A:I)}
 txt(450,460,pick('今晚  /  一年后  /  三年后','十句预测，先不看结果','两个人能给出同一个判定吗？'),47,A)
 }else if(k==='F06'){
 for(let i=0;i<3;i++){let y=93+i*131,x=292+215*i;txt(120,y+16,['付款','通电','计费'][i],46,i===s?A:I);line(254,y,820,y,I,3);cir(x,y,54,A,A);txt(x,y+15,['1 月','4 月','7 月'][i],36,B)}
 txt(450,487,pick('假设情景  /  三个日期','设备上线 ≠ 客户付费','现金支出可能早了半年'),44,A)
 }else if(k==='W01'){
 for(let i=0;i<3;i++){let x=47+i*273;box(x,48,234,303,I,B,5,12);line(x+30,92,x+111,92,I,11);for(let j=0;j<3;j++)line(x+30,145+j*31,x+194,145+j*31,I,4);txt(x+117,313,s===0?'×':s===1?['元','万元','亿元'][i]:'?',s===1?46:90,A)}
 txt(450,465,pick('本周发现  03  个错误','同一个数字，三种单位','猜一次它下回会怎么错'),46,A)
 }else if(k.startsWith('N'))return require('./bonus-art.cjs')(k,0,I,A,B);else return extra(k,s,I,A,B)
 return o
}
const heads=['多十个工程师|你想做什么？','方向猜对了|为什么还会输？','跟人说话|能按重来吗？','要做三年的事|今晚怎么试？','显卡买到了|就有收入吗？','只找到三个错|这周白过了？','导航认出台阶|就够了吗？','连败三次|还续租显卡吗？','省下来的半天|你会留给谁？','等实验结果时|你在怕什么？','只够租一晚|试哪个点子？','谁来验证|机器的新定律？','财报助手|好用在哪里？','研报自动写|新人怎么练？','卡了两小时|先别急着问','熬过一次通宵|就算成长吗？','作业写完了|还想问什么？','直接拿答案|会错过什么？','回测越漂亮|越该高兴吗？','机器会报价|谁去跑现场？','同一笔收入|三个人都对吗？','面包少扔了|谁省了钱？','安慰写好了|然后呢？','半年前的课题|要捡回来吗？','产品写到一半|客户改主意了','两个人的团队|什么该自己做？','从没出过错|还值得测吗？','没写进书里|手艺怎么传？','模型拿第一|谁真的赢了？','规则一换|满分还算数吗？','研究松鼠|能更懂人吗？','估值表里|哪一格最怕改？','一句我没事|它听懂了吗？','测试要提速|哪步不能省？']
heads.push('选错了一次|耽误一辈子？','不署你的名|你还会做吗？','先别搜|你怎么想？','同学又发论文|我今晚做什么','拿掉成绩|还剩下什么？','信心是从|哪里来的？','早上为何起床|夜里为何安睡','收到拒信|先做什么？')
function design(r,s,cue=-1){
 let no=Number(r.num)-1,[B,I,A]=[['#102928','#fffbe8','#caff75'],['#162332','#f5f5e8','#ffac73'],['#f1e9de','#282323','#ba3c32'],['#ebefe9','#16271d','#14704f'],['#191e28','#f6f4eb','#8fcdff'],['#232135','#fff4e8','#fab796']][no%6],h=heads[no].split('|'),cover=cue<0,source=r.sources.at(-1),label=r.key==='F05'?'J. Bezos  /  D. Amodei':source.person+'   ·   '+source.date.slice(0,4)
 let svg=art(r.key,s,I,A,B)
 let contents=cover?'':r.cues[cue][2].split('\n').map(q=>`<span style="font-size:${Math.min(65,Math.floor(822/q.length))}px">${q}</span>`).join('')
 const doc=`<section style="background:${B};color:${I};--a:${A};--b:${B}">
 <div class="grid"></div><header><b>再想一步</b><span>${r.topic}</span><i>${r.num} / 42</i></header>
 <h1>${h[0]}<br><span>${h[1]}</span></h1>
 <svg viewBox="0 0 900 510" xmlns="http://www.w3.org/2000/svg">${svg}</svg>
 <aside><span>灵感来自</span>　${label}</aside>
 <main>${cover?`<small>${r.post.split('\n')[0]}</small>`:contents}</main>
 <footer><em>${cover?'原创短评　·　AI 辅助制作':'AI 合成旁白　·　作者转述与评论'}</em><div>${Array.from({length:cover?3:r.cues.length},(_,i)=>`<b style="opacity:${i<=Math.max(cue,0)?1:.22}"></b>`).join('')}</div></footer>
 </section>`
 return doc
}
const css=`*{box-sizing:border-box}html,body,h1{margin:0}body{width:1080px;height:1920px;font:normal 38px "Microsoft YaHei",sans-serif}section{width:1080px;height:1920px;position:relative;isolation:isolate;overflow:hidden}.grid{position:absolute;inset:0;z-index:-1;background-image:radial-gradient(currentColor 1.25px,transparent 1.5px);background-size:23px 23px;opacity:.13;mask-image:linear-gradient(120deg,#0009,transparent 42%,black)}header,aside,footer{position:absolute;left:78px;width:859px;display:flex;align-items:center}header{top:137px;padding-bottom:26px;border-bottom:2px solid currentColor;gap:24px;font-size:34px}header b{display:inline-flex;align-items:center;gap:17px;font-size:41px;letter-spacing:4px}header b:before{content:"";width:17px;height:44px;background:var(--a);transform:skew(-12deg)}header span{opacity:.82;font-size:31px}i{margin-left:auto;font:600 33px Consolas;color:var(--a)}h1{position:absolute;left:67px;top:262px;font:bold 121px/1.19 'Noto Sans SC','Microsoft YaHei';letter-spacing:-3px}h1 span{color:var(--a)}svg{position:absolute;left:74px;top:622px;width:847px;height:480px;font-family:'Microsoft YaHei',sans-serif}aside{top:1154px;font-size:32px;font-weight:600;letter-spacing:.2px}aside span{font-size:28px;font-weight:500;opacity:.85}main{position:absolute;left:76px;top:1240px;width:853px;height:255px;display:flex;justify-content:center;flex-direction:column;border-top:2px solid currentColor;font-weight:700;line-height:1.43}main span{white-space:nowrap}small{font-size:40px;line-height:1.56;font-weight:500;text-wrap:pretty}footer{top:1563px;justify-content:space-between;font-size:27px}footer em{font-style:normal;opacity:.82}footer div{display:flex;width:310px;gap:9px}footer b{flex:1;height:8px;background:var(--a)}`
module.exports={design,css}

