from pathlib import Path
d=Path('work/v3/radar')
p=d/'studio.js'
s=p.read_text(encoding='utf-8-sig').replace("+'　'+D.items[j].title,'nxCard('+j+')')}</div>`).join('')}:''}","+'　'+D.items[j].title,'nxCard('+j+')')}</div>`).join('')}`:''}")
s=s.replace("esc(when3(x))}　·　${esc(x.source)}","esc(when3(x))}　·　${esc(x.source)}　·　${esc(r.basis||'')}")
s=s.replace("'审查'","'审查'").replace("return `<div class=\"badgebar\">${r.chapters", "return `<div class=\"badgebar\">${r.chapters")
p.write_text(s,encoding='utf-8')
p=d/'enrich.py'
s=p.read_text(encoding='utf-8-sig').replace("        for key, extract in found.items():","""        for (u,t),item in wanted.items():
            if u in conflicts and kind=='论文':
                item.pop('repo',None)
                item['repoConflict']=True
                item['extra']=re.sub(r'GitHub [&\\w./-]+','代码索引有冲突',item.get('extra',''))
        for key, extract in found.items():""")
p.write_text(s,encoding='utf-8')
p=d/'refresh.py'
s=p.read_text(encoding='utf-8-sig').replace("        row.update(first=", """        if last.get('repoConflict') and row.get('extract') and not row['extract'].get('code'):
            row.pop('repo',None)
            row['repoConflict']=True
            row['extra']=re.sub(r'GitHub [&\\w./-]+','代码索引有冲突',row.get('extra',''))
        row.update(first=""")
p.write_text(s,encoding='utf-8')

