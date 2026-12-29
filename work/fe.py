from pathlib import Path
p=Path('work/panel.html')
s=p.read_text(encoding='utf-8-sig')
for name in ['part','query','topic','src','sort']:
 s=s.replace(name+'=this.value;filter()', 'applyFilter(\u005c\x27'+name+'\u005c\x27,this.value)')
s=s.replace('function filter(){', '''function applyFilter(k,v){
 if(k==='part')part=v
 if(k==='src')src=v
 if(k==='topic')topic=v
 if(k==='sort')sort=v
 if(k==='query')query=v
 filter()
}
function filter(){''')
s=s.replace('function statusPage(){',"""function showSource(i){
 let m=D.stats[i]
 go(0,0,m.count?'':'archive','',m.source)
}
function statusPage(){""")
s=s.replace('onclick="go(0,0,\\\'\\\',\\\'\\\',D.stats[\'+i+\'].source)"','onclick="showSource(\'+i+\')"')
s=s.replace('if(!src','if(!src')
p.write_text(s,encoding='utf-8')
