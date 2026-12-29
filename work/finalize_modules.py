from pathlib import Path
base=Path('work/v3/radar')
def load(name):return (base/name).read_text(encoding='utf-8-sig')
def write(n,s):(base/n).write_text(s,encoding='utf-8')
p='refresh.py'
write(p,load(p).replace("read('traces.js')+'\\n'+read('studio.js')","read('traces.js')+'\\n'+read('footprints.js')+'\\n'+read('studio.js')"))
p='studio.js'
s=load(p).replace("${overlapBlock(6)}","${overlapBlock(6)}${footprintBlock()}").replace("${W.overlaps.map((t,k)=>t.a", "${footprintLink(i)}${W.overlaps.map((t,k)=>t.a").replace("${jump('设为起点'", "${footprintNode(id)}${jump('设为起点'")
s=s.replace("function nxSearch(value=''){",'''footprintData().forEach((t,k)=>addDoc('跨仓','@'+t.name,t.count+' 个仓库 · '+t.rows.length+' 条记录','footprintDetail('+k+')',t.rows.map(r=>r.repo).join(' '),2))
function nxSearch(value=''){''').replace("'署名','论文','视频'","'署名','跨仓','论文','视频'")
write(p,s)
p='verify.py'
write(p,load(p).replace("'test_bias.cjs','test_metrics.cjs'","'test_bias.cjs','test_metrics.cjs','test_paths.cjs','test_footprints.cjs','test_traces.cjs'").replace('跳过两项','跳过五项').replace('可在首页运行两个实验','可在浏览器打开实验室'))

