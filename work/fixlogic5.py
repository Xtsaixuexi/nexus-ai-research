from pathlib import Path
p=Path('work/v5/radar/value_logic.js')
s=p.read_text(encoding='utf-8-sig').replace("let enough=span>=14&&(key==='hosts'||shows>=2);","""let count=new Map;
   for(let ep of xs)for(let g of new Set(ep.guests))count.set(g,(count.get(g)||0)+1);
   let [main,top]=[...count].sort((a,b)=>b[1]-a[1])[0]||['',0];
   let enough=span>=14&&(key==='hosts'||shows>=2)&&(key!=='idea'||top<n);""").replace("tier:key==='idea'?0:enough?0:n>=2?1:2,enough","main,top,tier:enough?0:key==='idea'||n>=2?1:2,enough")
p.write_text(s,encoding='utf8')
p=Path('work/v5/radar/valueboard.py')
p.write_text(p.read_text(encoding='utf-8-sig').replace("read('value_app.js')","read('value_main.js')+'\\n'+read('value_app.js')+'\\n'+read('value_actions.js')"),encoding='utf8')
