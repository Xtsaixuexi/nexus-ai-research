from pathlib import Path
d=Path('work/v2/radar')
s=(d/'library.html').read_text(encoding='utf-8-sig')
s=s.replace("querySelector('h1')","querySelector('main h1')").replace("y.also===x.source","(y.also||'').split('、').includes(x.source)").replace("(!src||x.source===src)","(!src||x.source===src||(x.also||'').split('、').includes(src))").replace("pool.map(x=>x.source)","pool.flatMap(x=>[x.source,...(x.also||'').split('、').filter(Boolean)])")
s=s.replace("el('pop').showModal()","if(!el('pop').open)el('pop').showModal();el('pop').scrollTop=0")
s=s.replace("let x=result[i];showDialog('原始记录", "let x=result[i];if(D.items.includes(x))return nxCard(D.items.indexOf(x));showDialog('原始记录")
s=s.replace("const links=[]","const links=[];const ri=ghRows.findIndex(r=>r.url===x.url);if(ri>=0)links.push(jump(ghState(ghRows[ri])+' · 查状态','lifeDetail('+ri+')'))")
s=s.replace("const lanes=[", "const oldLanes=[").replace("const related=i=>week.filter(x=>x.kind!=='X 线索'&&lanes[i][1].test([x.title,x.source].join(' ')))","const lanes=(D.themes||[]).map(t=>[t.name,null,t.ask]);const related=i=>D.themes[i].pool.filter(z=>z.age<7).map(z=>D.items[z.i]).filter(x=>x.seen===D.stamp)")
s=s[:s.index('const oldLanes=')]+s[s.index('const lanes='):]
s=s.replace('专题和人物关系是人工整理的资料，不随更新脚本改写。','专题与人物关系保留人工选编原文，GitHub 状态随更新核验。预测保存在当前浏览器，换设备前请导出。历史回放使用固定样本。')
(d/'panel.html').write_text(s,encoding='utf-8')
p=d/'refresh.py'
p.write_text(p.read_text(encoding='utf-8-sig').replace("read('library.html')","read('panel.html')"),encoding='utf-8')
