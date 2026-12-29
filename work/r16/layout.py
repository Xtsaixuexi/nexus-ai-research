from pathlib import Path
w=Path(__file__).parent;s=w/'stage';h=s/'radar'
p=h/'insights.js'
t=p.read_text(encoding='utf-8-sig').replace("43+i*686/(qs.length-1)","80+i*638/(qs.length-1)").replace("M43 ${y(i)}","M65 ${y(i)}").replace('text x="33"','text x="56"').replace("if(i%4===0||i===vs.length-1)","if(i%4===0&&i<vs.length-3||i===vs.length-1)").replace('哪几路来源最先带来新材料？','哪些来源带来的近期材料最多？').replace('按本轮贡献排序','按本轮近期材料数排序')
p.write_text(t,encoding='utf8')
p=h/'front.js'
t=p.read_text(encoding='utf8').replace('四舍五入相差','按十亿美元取整，相差')
t=t.replace('<a class="more" href="#analysis/finance">看财报数据 →</a>', '<a class="more" href="#analysis/finance">看财报数据 →</a>${local("热点选题/热点选题台.html","热点选题台","more")}')
t=t.replace('let [t,k,pos]=route();if(!Object.hasOwn(tabs,t))','let [t,k,pos]=route();if(t!=="search"&&pending)abortLookup();if(!Object.hasOwn(tabs,t))')
p.write_text(t,encoding='utf8')
p=h/'insights.py'
t=p.read_text(encoding='utf-8-sig')
p.write_text(t,encoding='utf8')
cmd=(s/'重算专题匹配.cmd').read_text('utf8').replace('front_topics.py','bge_analysis.py').replace('front.py --topics --open','front.py --open')
(s/'重算扩库评测.cmd').write_text(cmd,encoding='utf8')

