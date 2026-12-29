const {chromium}=require('playwright-core'),fs=require('fs'),path=require('path'),{pathToFileURL}=require('url');
const deck=JSON.parse(fs.readFileSync(path.join(__dirname,'deck.json'),'utf8'));
const dist=path.join(__dirname,'../v10');
const esc=t=>t.replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;');
const layout=c=>{
 const k=c.key;
 const n=c.lines.length;
 const h=605;
 const footer=67;
 const height=(1440-h-footer)/(n-1);
 const cn=n===6?53:n===5?58:60;
 const en=n===6?34:37;
 const show=c.show.split(' · ')[0];
 const right=['G06','P01','E03','F04','E07','G04','X01'].includes(k);
 const id=c.key;
 const color={'看向未来':'#a9e6ff','给自己打气':'#ffe2a4','值得深思':'#c0edd8','商业与选择':'#a7e6da'}[c.topic];
 return `<!doctype html><html lang="zh"><meta charset="utf-8"><style>
 *{box-sizing:border-box}html,body{margin:0;color:white;background:#0a1420;font-family:"Microsoft YaHei","Segoe UI",sans-serif}
 article{position:relative;isolation:isolate;text-align:center;overflow:hidden;height:${height}px;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:${n>5?3:6}px;background:#102134;border-top:2px solid #ffffff2e}
 article:first-child{height:${h}px;justify-content:flex-end;padding-bottom:32px;border:0}
 img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;object-position:50% 78%;z-index:-2}
 article:nth-child(3) img{object-position:50% 71%}article:nth-child(4) img{object-position:50% 88%}article:nth-child(5) img{object-position:50% 74%}
 article:first-child img{object-position:center}
 article:before{content:"";background:linear-gradient(90deg,#07141e66,#080f1b91,#07141e66);position:absolute;inset:0;z-index:-1}
 article:first-child:before{background:linear-gradient(#06142219,#0a131600 41%,#07111a42 62%,#050c18e3)}
 h1,p{margin:0;white-space:nowrap;text-shadow:0 3px 5px #000e,0 0 4px #000a,0 0 10px #0008;color:#fffefa}
 h1{font-size:${cn}px;line-height:1.29;font-weight:900;-webkit-text-stroke:3.6px #101217;paint-order:stroke fill;letter-spacing:1px}
 p{font:500 ${en}px/1.24 "Segoe UI",Arial,sans-serif;-webkit-text-stroke:1.6px #101217;paint-order:stroke fill}
 article:first-child h1{font-size:60px}article:first-child p{font-size:38px}
 .tag{position:absolute;top:27px;${right?'right':'left'}:28px;text-align:left;display:flex;align-items:center;font:600 24px "Segoe UI",sans-serif;color:#fffeff;text-shadow:0 1px 3px #0007;background:#07111cba;border-radius:5px;padding:8px 15px;gap:13px}
 .tag i{background:${color};height:16px;width:4px;border-radius:1px}
 footer{height:${footer}px;font-size:21px;display:flex;align-items:center;justify-content:space-between;padding:0 30px;letter-spacing:.15px;background:#0a1520;color:#ccd6df}
 footer b{font-weight:600;color:#f6f6f3;font-family:"Segoe UI","Microsoft YaHei",sans-serif}footer .dot{color:${color};font-size:19px;letter-spacing:1px}footer span{text-align:right;font:500 20px "Segoe UI",sans-serif;font-variant-numeric:tabular-nums}
 #G07 article img{width:181%;left:-40.5%;object-position:50% 37%}#G07 article:first-child img{height:181%;top:0;object-position:50% 0}
 #G05 article img{width:196%;left:-48%;object-position:50% 76%}#G05 article:first-child img{height:196%;top:-85%}
 #P03 article:first-child img{width:112%;height:112%;left:-6%;top:-2%}
 #P02 article:first-child img{width:100%;height:100%;left:0;top:0}
 #G03 article:first-child img{width:194%;height:194%;left:-56%;top:-77%}
 #G03 article:not(:first-child) img{object-position:50% 87%}
 #G06 article:first-child img{width:117%;height:117%;top:-2%;left:0}
 #E08 article:first-child img{width:121%;height:121%;left:-21%;top:-9%}
 </style><body id="${id}">`+c.lines.map(([cn,en],j)=>`<article><img src="${c.shots[j].frame}.jpg">${!j?`<div class="tag"><i></i>${esc(c.person)}</div>`:''}<h1>${esc(cn)}</h1><p>${esc(en)}</p></article>`).join('')+`<footer><b>${esc(show)}　·　${c.date}</b><span><span class="dot">${c.topic}</span>　　 ${c.time} – ${c.end}</span></footer></body></html>`};
const url=f=>pathToFileURL(path.resolve(f)).href;
async function compose(p){
const render=async(imgs,cols,W,target,gap=6)=>{
 let H=W/3*4, rows=Math.ceil(imgs.length/cols);
 let s='<!doctype html><meta charset="utf-8"><style>*{box-sizing:border-box}html,body{margin:0;background:#111922}body{display:grid;grid-template-columns:repeat('+cols+',1fr);gap:'+gap+'px}img{display:block;width:'+W+'px;height:'+H+'px}</style>'+imgs.map(c=>`<img src="${url(path.join(dist,c.src))}">`).join('');
 fs.writeFileSync(__dirname+'/sheet.html',s);await p.setViewportSize({width:W*cols+gap*(cols-1),height:H*rows+gap*(rows-1)});await p.goto(url(__dirname+'/sheet.html'));if(!(await p.evaluate(()=>[...document.images].every(i=>i.naturalWidth===1080&&i.naturalHeight===1440))))throw Error('missing png');
 await p.screenshot({path:target});
};
const select=s=>s.split(' ').map(id=>deck.find(c=>c.key===id));
await render(select('G02 P01 W04 X01'),4,393,dist+'/访谈原话预览.png',8);
await render(select('F01 F02 F03 F04 F05 F06 F07'),7,246,dist+'/金融访谈叠屏预览.png');
for(let i=0;i<deck.length;i+=12)await render(deck.slice(i,i+12),4,300,__dirname+'/proof'+i+'.png',4)
}
(async()=>{const b=await chromium.launch({channel:'chrome',headless:true});try{
let p=await b.newPage({viewport:{width:1080,height:1440}});let subset=process.argv.slice(2);
for(let c of deck){if(subset.length&&!subset.includes(c.key))continue;
const out=path.join(dist,c.src);fs.mkdirSync(path.dirname(out),{recursive:true});
fs.writeFileSync(__dirname+'/frame.html',layout(c));
await p.goto(url(__dirname+'/frame.html'));const r=await p.evaluate(()=>{
 let min=[80,80];for(let t of document.querySelectorAll('h1,p')){let fs=parseFloat(getComputedStyle(t).fontSize);while((t.scrollWidth>1010||t.getBoundingClientRect().width>1032)&&fs>20)t.style.fontSize=(--fs)+'px';let i=+(t.tagName==='P');min[i]=Math.min(min[i],fs)}
 return [document.documentElement.scrollHeight,document.querySelector('footer').scrollWidth,[...document.images].every(i=>i.complete&&i.naturalWidth>0),...min]});
 if(r[0]!==1440||r[1]>1080||!r[2]||r[3]<44||r[4]<30)throw Error(c.key+JSON.stringify(r));await p.screenshot({path:out});console.log(c.key,...r)}
await compose(p)
}finally{await b.close()}})()
