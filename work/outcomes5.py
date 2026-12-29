from pathlib import Path
rad=Path('work/v5/radar')
def edit(file,*args):
 p=rad/file
 s=p.read_text(encoding='utf-8-sig')
 for a,b in args:
    assert a in s,a
    s=s.replace(a,b,1)
 p.write_text(s,encoding='utf8')
edit('value_logic.js',("return {presets,rules,day,sum,score,build,norm,linkKey}", """// Retrospective pairwise concordance on reviewed editorial episodes only.
function concordance(talks,logs){
 const used=talks.filter(t=>!t.local&&logs[t.id]?.mins>0),positive=used.filter(t=>logs[t.id].good),negative=used.filter(t=>!logs[t.id].good),pairs=positive.length*negative.length;
 const methods={...Object.fromEntries(Object.entries(presets).map(([p,w])=>[p,t=>score(t.r[1],w)])),'最新优先':t=>day(t.date)};
 const rows=Object.entries(methods).map(([name,f])=>{
   let wins=0,ties=0;
   for(let a of positive)for(let b of negative){
    const diff=f(a)-f(b);
    if(Math.abs(diff)<1e-9)ties++;else if(diff>0)wins++
   }
   return {name,wins,ties,ratio:pairs?(wins+ties/2)/pairs:null}
 });
 return {n:used.length,positive:positive.length,negative:negative.length,pairs,rows}
}
return {presets,rules,day,sum,score,build,norm,linkKey,concordance}"""))
edit('value_app.js',("let right=`<h2>你的时间花在哪儿最值","let right=yieldCheck()+`<h2>你的时间花在哪儿最值"),("function mine(){","""function yieldCheck(){
 const a=VB.concordance(cache.talks,db.logs);
 let html=`<h2>哪种排序更适合你</h2><p>取已复盘的选编节目，把每一期有用的内容和每一期暂未转化的内容配对，看哪种排序更常把有用的一期排在前面。</p>${triplet([[a.positive,'有用'],[a.negative,'暂未转化'],[a.pairs,'跨组配对']])}`;
 if(!a.pairs)return html+'<div class="box teal">两类复盘各有至少一期后，显示四种权重与按日期倒序的比较。自录节目不参加这项对照。</div>';
 return html+a.rows.map(z=>`<div class="line"><span>${z.name}</span><div class="track"><i style="width:${100*z.ratio}%"></i></div><b>${Math.round(z.ratio*100)}%</b></div>`).join('')+`<div class="box gold"><b>回顾性排序一致率 · AUC</b><p>同分算半次。${a.n} 期产生的 ${a.pairs} 对并不独立。自录和未复盘节目未计入。你可以提前看到分数且自主选择节目，结果只描述已读样本。</p></div>`
}
function mine(){"""),('select name="good"><option value="yes">','select required name="good"><option value="">请选择</option><option value="yes" ${r.good?\'selected\':\'\'}>'),("let opts={casts:['全部','待核对'","let opts={casts:['全部','关注相关','待核对'"),("signals:['全部',...","signals:['全部','关注相关',..."),(" const passes=x=>filter==='全部'||(",""" const watched=x=>db.pins.some(s=>{
   const [m,...rest]=s.split(':'),id=rest.join(':'),a=cache[m].find(t=>t.id===id);
   if(!a)return false;
   if(tab==='signals')return x.ids.some(k=>m==='idea'?id===k:(a.xs||[a]).some(t=>t.topicID===k));
   if(tab!=='casts')return false;
   if((a.xs||[a]).some(t=>t.id===matchTalk(x)))return true;
   return ['guests','hosts'].includes(m)&&VB.norm(x.title+' '+x.summary).includes(VB.norm(a.title))
 });
 const passes=x=>filter==='全部'||(filter==='关注相关'?watched(x):"""),('`<div class="paneTop"><div class="row bar">${Object.entries(tabs)', '`<div class="paneTop"><div class="row bar">${Object.entries(tabs)'),('${desc[tab]}</p><div class="row gap">','${desc[tab]}${filter===\'关注相关\'?(tab===\'casts\'?\' 按已关注节目的关联记录或人物全名匹配，提到某人不代表他在场。\':\' 按关注项对应的技术方向筛选。\'):\'\'}</p><div class="row gap">'),('right+=\'<div class="box gold">自行选择','right+=btn(\'看关注相关动态\',\'signal\',\'关注相关\')+\'<div class="box gold">自行选择'))
edit('value_actions.js',("}else if(a==='pin')", "}else if(a==='pin')"))
edit('value_main.js',('固定窗口均值后，每次去掉一期，校正分范围为 ','保持窗口均分不变，每次去掉一期，校正分范围为 '),("let role=mode==='hosts'?'hosts':'guests';","let role=mode==='hosts'?'hosts':'guests';"))
with (rad/'test_value.cjs').open('a',encoding='utf8') as f:f.write("""
{
 assert.notEqual(V.linkKey('https://example.org/play?episode=1'),V.linkKey('https://example.org/play?episode=2'));
 const x=[sample('a','2026-12-01','A',['a'],['b'],'22222'),sample('b','2026-12-02','B',['a'],['b'],'00000'),sample('c','2026-12-01','C',['a'],['b'],'22222'),{...sample('d','2026-10-09','D',['a'],['b']),local:true}];
 const yes={mins:10,good:true},no={mins:10,good:false};
 assert.equal(V.concordance(x,{a:yes}).rows[0].ratio,null);
 const z=V.concordance(x,{a:yes,b:no,c:no,d:yes});
 assert.equal(z.n,3);assert.equal(z.pairs,2);
 assert.equal(z.rows[0].ratio,0.75);assert.equal(z.rows.at(-1).ratio,0.25);
 console.log('阅读收获配对、时间基线与单集参数检查通过。')
}
""")
p=Path('work/value-ui5.cjs')
s=p.read_text(encoding='utf-8-sig').replace("await fill('[name=mins]','30');","await page.selectOption('[name=good]','yes');await fill('[name=mins]','30');").replace("await click(act('mode','feed'));await click(act('tab','events'))","""await click(act('mode','talks'));await click(act('select','sm'));await click(act('log','sm'));await page.selectOption('[name=good]','no');await fill('[name=mins]','15');await fill('[name=note]','No useful idea');await click('#form .main');await click(act('mode','mine'));assert.match(await get('#main'),/AUC/);await click(act('signal','关注相关'));assert.match(await get('#main'),/按关注项/);
 await click(act('mode','feed'));await click(act('tab','events'))""")
p.write_text(s,encoding='utf8')

