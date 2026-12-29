from pathlib import Path
base=Path('work/v3/radar')
def load(name):return (base/name).read_text(encoding='utf-8-sig')
def write(n,s):(base/n).write_text(s,encoding='utf-8')
p='studio.js'
s=load(p).replace('spotlight=0,','spotlight=3,')
s=s.replace("'运行实验','sortLab()']\n]","""'运行实验','sortLab()'],
 ['智能体日志','同一条日志，工具到底运行了吗？','同一位测试者在两个 SDK 仓库报告了日志歧义。用 30 条合成记录，算出只看返回文字和错误标记，至少会判错几次。',11,'运行实验','traceLab()']
]
const leadOrder=[3,0,1,2]""")
s=s.replace('function heroPlot(i){','function heroPlot(i){')
s=s.replace(' if(j!==0){',''' if(j===3){
  const a=traceDemo(),before=traceBound(a,['output','error']),after=traceBound(a,['output','error','started'])
  const cell=(row,t)=>`<span class="hBar"><span>${t}</span><b>${row.best} <small>/ ${row.n}</small></b></span><span class="hCells">${Array.from({length:row.n},(_,i)=>`<i class="${i<row.best?'':'missed'}"></i>`).join('')}</span>`
  return `<button class="costgraphic demoTrace" aria-label="运行日志实验" onclick="traceLab()"><span class="nxline">${label('实验 01　/　最多能判对几条')}<span class="base3">合成样本</span></span>
  ${cell(before,'仅返回文字和错误标记')}${cell(after,'增加「是否进入工具」')}<span class="nxline caption3"><span><i></i> 可判对　<i class="missed"></i> 至少判错　·　每格一条</span>${mark3(0)}</span></button>`
 }
 if(j!==0){''')
s=s.replace("${i===1?jump(cta+'　→',fn,'inkbtn solid')","${i===3?jump('运行实验　→',fn,'inkbtn solid'):i===1?jump(cta+'　→',fn,'inkbtn solid')")
s=s.replace("${i===1?jump('看精读目录'", "${i===3?cButton(11,'看两份报告','inkbtn'):i===1?jump('看精读目录'")
s=s.replace("${leads.map((v,n)=>`<button title=\"${esc(v[1])}\" aria-label=\"精读 ${n+1}\"","${leadOrder.map((n,k)=>`<button title=\"${esc(leads[n][1])}\" aria-label=\"精读 ${k+1}\"").replace("0${i+1} / 03","0${leadOrder.indexOf(i)+1} / 04")
s=s.replace("if(seen.has(x.source)||", "if(seen.has(x.source)||W.rows[D.items.indexOf(x)]?.admin||")
s=s.replace("el('atSide').innerHTML=heading('逐段核实'", "el('atSide').innerHTML=(p.nodes.includes('same')?`<div class=\"actline\">${cButton(11,'对照两份报告 →','outline')}${jump('运行日志实验','traceLab()','nxblue')}</div><br>`:'')+heading('逐段核实'")
s=s.replace("按中英文标题和指定 GitHub 仓库匹配","按中英文标题和指定 GitHub 仓库匹配")
write(p,s)
p='weave.py'
write(p,load(p).replace("        if article:\n            basis=","        administrative=False\n        if article:\n            basis=").replace('rows.append(dict(org=where,basis=basis','rows.append(dict(org=where,admin=bool(administrative),basis=basis'))
p='../..//new-ui3.cjs'
write(p,load(p).replace("await c('.costgraphic');","await c('.demoTrace');assert.match(await txt('#traceResult'),/66.7%/);await close();await c('[onclick=\"changeLead(0)\"]');await c('.costgraphic');"))

