// Synthetic null experiment. All candidates have the same true effect, zero.
// Averages of m independent N(0,1) observations are exactly N(0,1/m).
// Sampling those averages directly keeps the runtime independent of m.
function biasTrial(k=20,m=4,seed=651){
 if(!Number.isInteger(k)||k<1||k>256||!Number.isInteger(m)||m<1||m>1024||!Number.isInteger(seed)||seed<0||seed>4294967295)throw new RangeError('k = 1–256, m = 1–1024, seed = 0–4294967295')
 const rounds=12000,z95=1.6448536269514722,se=1/Math.sqrt(m)
 let state=seed,spare=null
 // Mulberry32 for reproducible simulation; Marsaglia polar pairs.
 function uniform(){
  state=(state+0x6D2B79F5)>>>0
  let t=Math.imul(state^(state>>>15),state|1)
  t^=t+Math.imul(t^(t>>>7),t|61)
  return ((t^(t>>>14))>>>0)/4294967296
 }
 function normal(){
  if(spare!==null){const z=spare;spare=null;return z}
  let x,y,s
  do{x=uniform()*2-1;y=uniform()*2-1;s=x*x+y*y}while(s===0||s>=1)
  const f=Math.sqrt(-2*Math.log(s)/s)
  spare=y*f
  return x*f
 }
 let top=0,retest=0,hits=0,retestHits=0,confirmed=0
 for(let i=0;i<rounds;i++){
  let best=-Infinity
  for(let j=0;j<k;j++){const z=normal();if(z>best)best=z}
  // Re-evaluate only the chosen candidate on a fresh, independent sample.
  // Keep every winner, including the ones that missed the first threshold.
  const fresh=normal()
  top+=best
  retest+=fresh
  if(best>z95)hits++
  if(fresh>z95)retestHits++
  if(best>z95&&fresh>z95)confirmed++
 }
 const theoretical=-Math.expm1(k*Math.log1p(-.05))
 return {k,m,seed,rounds,se,threshold:z95*se,
  trainMean:top*se/rounds,testMean:retest*se/rounds,
  trainRate:hits/rounds,testRate:retestHits/rounds,theoretical,
  hits,retestHits,confirmed,confirmationRate:hits?confirmed/hits:null}
}

function biasLab(k=20,m=4,seed=651){
 const r=biasTrial(k,m,seed)
 const pct=x=>(100*x).toFixed(1)+'%'
 const mean=x=>(x>0?'+':'')+x.toFixed(3)+' σ'
 const choices=(nums,a,change)=>'<div class="nxbtns">'+nums.map(x=>nxbtn(String(x),change(x),x===a)).join('')+'</div>'
 const bar=(label,p,col)=>'<div class="nxline"><span>'+label+'</span><b class="nxmono">'+pct(p)+'</b></div>'+
 '<div style="background:#edf0f6;border-radius:4px;margin:3px 0 9px;overflow:hidden"><div style="height:8px;background:'+col+';width:'+(p*100)+'%"></div></div>'
 const refresh=(a,b,s)=>'biasLab('+a+','+b+','+s+')'
 showDialog('选优偏差 · 零提升模拟',
 '<div class="badgebar">'+badge('12,000 轮模拟','blue')+badge('种子 '+seed)+'</div>'+
 '<h3>所有方案都没进步，挑最好的会看到什么？</h3>'+
 '<p>每轮用相同的零基准比较多个方案，选平均得分最高的一个。只复测这一名，使用同样次数的全新数据。</p>'+
 '<div class="nxcalc"><div class="nxline"><b>候选数 k</b>'+choices([1,5,10,20,50,100],k,x=>refresh(x,m,seed))+'</div>'+
 '<div class="nxline" style="margin-top:10px"><b>每个方案测 m 次</b>'+choices([1,4,16,64],m,x=>refresh(k,x,seed))+'</div></div>'+
 '<div aria-live="polite"><div class="nxline"><b>平均表观提升</b><span class="nxquiet">真实提升为 0</span></div>'+
 '<div class="nxline gap"><div><div class="nxquiet">初筛冠军</div><b class="nxmetric">'+mean(r.trainMean)+'</b></div>'+
 '<div><div class="nxquiet">独立复测</div><b class="nxmetric">'+mean(r.testMean)+'</b></div></div>'+
 '<p class="nxquiet">σ 是单次测量噪声的标准差。初筛与复测都对全部轮次取平均。</p>'+
 '<h3>假阳性率</h3>'+
 bar('初筛至少一项过线 · 模拟',r.trainRate,'#275abc')+
 bar('初筛至少一项过线 · 理论',r.theoretical,'#7898d8')+
 bar('冠军独立复测过线 · 模拟',r.testRate,'#138267')+
 '<p>初筛有 '+r.hits+' 轮过线，其中 '+r.confirmed+' 轮在复测时再次过线。上图三项的分母都是 12,000 轮。</p></div>'+
 '<div class="nxcalc"><b>试一试</b><p>固定 k，把每个方案的测试次数从 1 加到 16。平均分的噪声缩小到四分之一，判断过线的门槛也同步缩小，初筛误报率保持不变。减少候选数或预留独立复测集，能控制选优造成的误报。</p></div>'+
 '<details><summary>假设和计算方法</summary><p>每次测量独立服从标准正态分布，均值的标准误为 σ/√m。模拟直接抽取这个均值，无需逐次生成。每个方案按单侧 5% 显著性检验，过线要求超过 1.64485 × σ/√m，当前门槛为 '+r.threshold.toFixed(3)+' σ。</p>'+
 '<p>独立方案下，初筛至少一次误报的概率是 1 − 0.95ᵏ。单次独立复测的理论误报率是 5%。同一随机种子和候选数会复用同一批标准化噪声，便于比较不同 m。</p>'+
 '<p>这是已知噪声、固定基准下的教学模拟。真实实验还可能有共享数据、相关误差或自适应选题。原讨论涉及重复测试和中位数，此处用均值说明选优偏差，未复跑仓库训练。</p></details>'+
 '<div class="actline">'+jump('换一批随机样本',refresh(k,m,(seed+1)>>>0),'nxblue')+jump('恢复默认','biasLab()','outline')+jump('查看原始讨论','dossier(3)')+'</div>')
}
if(typeof module!=='undefined'&&module.exports)module.exports={biasTrial,biasLab}
