from pathlib import Path
base=Path('work/v3/radar')
def load(name):return (base/name).read_text(encoding='utf-8-sig')
def write(n,s):(base/n).write_text(s,encoding='utf-8')
p='refresh.py'
write(p,load(p).replace("read('bylines.js')+'\\n'+read('studio.js')","read('bylines.js')+'\\n'+read('traces.js')+'\\n'+read('studio.js')"))
p='studio.js'
s=load(p).replace("let exp=({0:", "let exp=({11:['测日志可辨识性','traceLab()'],0:").replace("[6,13,14,1].map(storyRow)","[6,11,14,1].map(storyRow)")
s=s.replace("[['评测污染','720 组排列'", "[['日志可辨识性','导入样本','traceLab()'],['评测污染','720 组排列'")
s=s.replace("const labs=[['评测污染'", "const labs=[['日志可辨识性','只看日志，至少会错几次？','用 30 条合成记录观察哪些结果无法区分。也可以导入脱敏样本，计算正确率上限和条件熵。','traceLab()',11],['评测污染'").replace('三个可在浏览器复算','四个可在浏览器复算')
s=s.replace('''<div class="nxgrid">${labs.map''','''<div class="nxgrid labs3">${labs.map''')
s=s.replace("let [k,t,d,id,cta,fn]=leads", "let [k,t,d,id,cta,fn]=leads")
write(p,s)
p='desk.js'
write(p,load(p).replace("${jump('查看低算力实验设计','dossier('+c+')','nxblue')}","${jump('查看低算力实验设计','dossier('+c+')','nxblue')} ${c===11?jump('测日志可辨识性 →','traceLab()','outline'):''}"))
p='studio.css'
write(p,load(p)+'\n@media(min-width:760px){#nx .labs3{grid-template-columns:repeat(2,minmax(0,1fr))}}')

