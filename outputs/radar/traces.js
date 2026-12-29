// Observational equivalence classes for labelled, sanitized local event logs.
// The best possible in-sample score is an oracle bound, never a fitted test score.
const traceLabels=['denied','failed','returned']
const traceFieldNames={output:'返回文字',error:'错误标记',started:'进入工具',allowed:'允许执行'}
function traceDemo(mode='a'){
 const out=[]
 for(let j=0;j<10;j++)for(let y=0;y<3;y++){
  out.push({truth:traceLabels[y],output:'相同回复 '+(j+1),error:y===1||(y===0&&mode==='b'),started:y!==0,allowed:y!==0})
 }
 return out
}
function cleanTraceRows(xs){
 if(!Array.isArray(xs)||xs.length<1||xs.length>5000)throw Error('需要 1 到 5,000 条记录组成的 JSON 数组。')
 return xs.map((x,j)=>{
  if(!x||!traceLabels.includes(x.truth)||typeof x.output!=='string'||x.output.length>500)throw Error('第 '+(j+1)+' 条的 truth 类别或 output 文本不合要求。')
  const row={truth:x.truth,output:x.output}
  for(let k of ['started','error','allowed']){
   if(x[k]!=null&&typeof x[k]!=='boolean')throw Error('第 '+(j+1)+' 条的 '+k+' 只能填布尔值或 null。')
   row[k]=x[k]??null
  }
  return row
 })
}
function traceBound(rows,keys){
 const groups=new Map()
 for(const r of rows){
  const sig=JSON.stringify(keys.map(k=>r[k]??null))
  if(!groups.has(sig))groups.set(sig,[0,0,0])
  groups.get(sig)[traceLabels.indexOf(r.truth)]++
 }
 let best=0,ambiguous=0,remainder=0,unique=0
 const parts=[]
 for(const [sig,counts] of groups){
  const n=counts.reduce((v,c)=>v+c,0),peak=Math.max(...counts)
  best+=peak;if(n>peak)ambiguous+=n
  if(n===1)unique++
  remainder+=counts.reduce((v,c)=>v+(c?c*Math.log2(n/c):0),0)
  parts.push({sig,counts,n,loss:n-peak})
 }
 return {n:rows.length,best,ambiguous,bits:remainder/rows.length,unique,parts:parts.sort((a,b)=>b.loss-a.loss||b.n-a.n)}
}
if(typeof module!=='undefined'&&module.exports)module.exports={traceBound,traceDemo,cleanTraceRows}
let trMode='a',trRows=traceDemo(),trKeys=['output','error']
function traceLab(mode='a'){
 trMode=mode
 if(mode!=='local')trRows=traceDemo(mode)
 trKeys=['output','error']
 showDialog('日志能区分多少种结果？',`<p>如果同一份可见记录对应两种真相，任何只读这些字段的确定性分类器都至少会错一次。选中「进入工具」，看哪些歧义可以消除。</p>
 <div class="nxbtns">${nxbtn('示例 A · 拒绝像成功',"traceLab('a')",mode==='a')}${nxbtn('示例 B · 拒绝像失败',"traceLab('b')",mode==='b')}${jump('导入脱敏 JSON',"el('traceUpload').click()",'outline')}<input type="file" id="traceUpload" accept=".json" hidden onchange="loadTraceFile(this.files[0])"></div>
 <p class="nxquiet">${mode==='local'?'本地文件，仅在本次页面内存中计算。':'合成对照，每类 10 条，10 种回复在三类间复用。示例仅受两份旧版报告启发，未运行对应 SDK。'}</p>
 <div id="traceError" role="alert"></div>
 <div class="trKeys">${Object.entries(traceFieldNames).map(([k,v])=>`<label><input type="checkbox" value="${k}" ${trKeys.includes(k)?'checked':''} onchange="refreshTrace()">${v}</label>`).join('')}</div>
 <div id="traceResult" aria-live="polite"></div>
 <div class="actline gap">${jump('导出各组计数','saveTrace()','nxblue')}${jump('下载 JSON 示例',"nxFile('trace-example.json',JSON.stringify(traceDemo(),null,2),'application/json')",'outline')}${jump('两份报告与研究设计 →','readStory(11)')}</div>
 <details class="gap"><summary>计算方法、导入格式与局限</summary><p>按选中的字段精确分组。每组只能选一个答案，取该组出现最多的真相，再把正确数相加，除以总条数。这里允许事后知道每组标签分布，所得是当前样本上的理论上限，不能当成预测准确率。若对所有混合组都拒答，可判定数量等于总条数减去混合组条数。</p><p>剩余不确定性使用经验条件熵 H(Y|X)。按组大小加权求组内各类 −p log₂ p 之和。样本稀少或字段包含唯一编号时，经验熵容易偏低。缺失值也会参与分组。添加字段只能让组分得更细，无法证明系统对新样本更可靠。</p><p>导入 UTF-8 JSON 数组，最多 2 MB、5,000 行。每条必须有独立记录的真相 truth，取 denied、failed、returned，分别表示调用前被拦截、执行后失败和正常返回。output 为不超过 500 个字符的脱敏回复。error、started、allowed 是布尔值，未知填 null。其余字段忽略。先删除身份、时间、密钥和可识别内容。分组导出只含组号和计数。</p></details>`)
 refreshTrace()
}
async function loadTraceFile(file){
 if(!file)return
 const node=el('traceUpload'),msg=el('traceError')
 try{
  if(file.size>2e6)throw Error('文件超过 2 MB。')
  const data=cleanTraceRows(JSON.parse(await file.text()))
  if(el('traceUpload')!==node)return
  trRows=data;traceLab('local')
 }catch(e){msg.textContent=e instanceof SyntaxError?'JSON 格式有误，当前样本保持不变。':e.message;node.value=''}
}
function refreshTrace(){
 trKeys=Array.from(document.querySelectorAll('.trKeys input:checked'),n=>n.value)
 const t=traceBound(trRows,trKeys),loss=t.n-t.best
 const fmt=k=>(100*k/t.n).toFixed(1)+'%'
 const missing=trKeys.filter(k=>trRows.some(r=>r[k]==null))
 const sign=sig=>JSON.parse(sig).map((v,j)=>traceFieldNames[trKeys[j]]+' '+(v==null?'未知':typeof v==='boolean'?(v?'是':'否'):v)).join('　·　')||'不观察任何字段'
 const part=t.parts[0]
 el('traceResult').innerHTML=`<div class="trDashboard"><div><small>样本内正确率上限</small><b>${fmt(t.best)}</b><div class="trBar"><i style="width:${fmt(t.best)}"></i></div></div><div><small>至少错分</small><b>${loss} / ${t.n}</b></div><div><small>剩余不确定性</small><b>${t.bits.toFixed(3)} bit</b></div></div>
 <p>${t.n} 条记录按可见字段分成 ${t.parts.length} 组。若有歧义就不作判断，${t.ambiguous} 条需要补证，能明确判断 ${fmt(t.n-t.ambiguous)}。</p>
 ${missing.length?`<p class="nxcalc alert">部分记录缺少 ${missing.map(k=>traceFieldNames[k]).join('、')}。请确认缺失本身是否暴露答案。</p>`:''}
 ${t.unique*2>t.n?'<p class="nxcalc alert">超过一半样本单独成组，可能有唯一标识泄漏或样本不足。试试取消返回文字。</p>':''}
 <div class="nxcalc"><b>${loss?'最难区分的一组':'当前分组未见冲突，取一组检查'}</b><p class="trSample">${esc(sign(part.sig))}</p><div class="trNums">${part.counts.map((c,i)=>`<span>${['调用前拒绝','执行后失败','正常返回'][i]} <b>${c}</b></span>`).join('')}</div><p class="nxquiet">${part.n} 条中，固定选同一个答案最多能判对 ${part.n-part.loss} 条。${loss?'尝试补充独立的事件记录。':'这个结论仅适用于当前样本。'}</p></div>`
}
function saveTrace(){
 const t=traceBound(trRows,trKeys)
 nxCSV('日志可辨识性分组',[['来源','可见字段','组号','样本','拒绝','失败','正常返回','最低错误数'],...t.parts.map((p,i)=>[trMode==='local'?'本地导入':'合成 '+trMode,trKeys.join('+')||'无',i+1,p.n,...p.counts,p.loss])])
}
