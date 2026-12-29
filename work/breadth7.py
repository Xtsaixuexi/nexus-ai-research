from pathlib import Path
src=Path('work/v7/radar')
def edit(file,*pairs):
 p=src/file;s=p.read_text(encoding='utf-8-sig')
 for a,b in pairs:
  assert s.count(a)==1,a
  s=s.replace(a,b)
 p.write_text(s,encoding='utf8')
edit('paper_lab.py',("""    return files""","""    counts=Counter((x['code'],int(x['date'][:4]),k) for x in d['papers'] for k in x['tags'])
    files[BASE.parent/'技术方向逐刊分布.csv']=csvout([['主方向','年份','期刊代码','期刊','题名命中','纳入数','刊内命中率 %','至少一篇','至少两篇']]+[
        [t,a['year'],a['code'],names[a['code']],n,a['kept'],round(100*n/a['kept'],6),int(n>0),int(n>=2)] for k,t in d['topics'].items() for a in d['audit'] if a['code'] not in ('Nature','Science','NatMeth') for n in [counts[a['code'],a['year'],k]]])
    return files"""))
edit('papers.js',('function directionView(){',"""function breadth(matches){
 const rows=d.catalog.filter(s=>special(s[0])).map(([c,name])=>{
  const arr=years.map(y=>{const m=matches.filter(p=>p.code===c&&p.date.startsWith(y)).length,total=d.audit.find(a=>a.year===y&&a.code===c).kept;return {m,total,y}});
  return {c,name,arr,n:arr.reduce((t,q)=>t+q.m,0)};
 }).sort((a,b)=>b.n-a.n);
 const coverage=threshold=>years.map((y,i)=>rows.filter(r=>r.arr[i].m>=threshold).length);
 const wide=coverage(1),repeat=coverage(2);
 return `<section class="card"><div class="row"><h2>有多少期刊在发相关论文？</h2><a href="技术方向逐刊分布.csv" download class="push">下载 8 个方向的逐刊数据 ↓</a></div>
 <p>${E(d.topics[topic])}　·　每刊至少 1 篇时，覆盖从 2022 年的 ${wide[0]} 刊变为 2026 年截至采集日的 ${wide[4]} 刊。门槛提高到 2 篇，对应为 ${repeat[0]} 刊和 ${repeat[4]} 刊。</p>
 <div class="scroll"><table class="matrix"><thead><tr><th>门槛 / 共 10 刊</th>${years.map(y=>`<th>${y}${y===2026?' *':''}</th>`).join('')}</tr></thead><tbody>
 <tr><td>至少 1 篇</td>${wide.map(v=>`<td><b>${v} 刊</b></td>`).join('')}</tr><tr><td>至少 2 篇</td>${repeat.map(v=>`<td>${v} 刊</td>`).join('')}</tr></tbody></table></div>
 <details><summary>逐刊核查命中数、分母与题名</summary><p class="dim">格内为命中篇数 / 该刊当年候选数。点击可筛选题录。颜色深浅表示刊内比例，超过 8% 使用同一色阶。</p><div class="scroll"><table class="matrix"><thead><tr><th>期刊</th>${years.map(y=>`<th>${y}${y===2026?' *':''}</th>`).join('')}</tr></thead><tbody>${rows.map(r=>`<tr><td title="${E(r.name)}">${r.c}</td>${r.arr.map(a=>`<td><button class="cell" style="--bg:rgba(38,153,108,${Math.min(.46,a.m/a.total*5.75)})" title="${pct(100*a.m/a.total)}" data-spread="${r.c}|${a.y}">${a.m} / ${a.total}</button></td>`).join('')}</tr>`).join('')}</tbody></table></div></details>
 <small>一篇论文就可能改变覆盖数。题名的分布可以反映用词和研究范围，无法区分独立发现与思想传递。</small></section>`;
}
function directionView(){"""),('同一方向内并排呈现不表示发生过交流。</small></div>', '同一方向内并排呈现不表示发生过交流。</small></div>${breadth(matches)}'),(' if(v.cell){',""" if(v.spread){const [ven,yr]=v.spread.split('|');history.pushState(null,'','#papers');toResults({ven,yr,tag:topic})}
 if(v.cell){"""),('访谈${gap','访谈${gap') if False else ('期刊日期精度不足，未计算日差','期刊只给出年月，未计算日差'),("'访谈'+gap(c.pubGap,'期刊')","'访谈'+gap(c.pubGap,'论文上线')"),('const gap=(n,l)=>', 'const gap=(n,l)=>'),('访谈排序有 ${complete.filter(x=>x.interview>x.prior).length} 次超过沿用当年论文排序。','访谈排序超过论文延续基线的次数为 ${complete.filter(x=>x.interview>x.prior).length}。'),('访谈晚于项目材料','访谈晚于项目材料') if False else ("gap(c.earlyGap,'项目材料')","gap(c.earlyGap,'早期材料')"))
edit('test_papers.py',('    def test_cases(self):',"""    def test_breadth(self):
        import csv, io
        buf=pl.exports(self.d)[pl.BASE.parent/'技术方向逐刊分布.csv']
        rows=list(csv.reader(io.StringIO(buf.decode('utf-8-sig'))))[1:]
        self.assertEqual(len(rows),400)
        for t in self.d['tests']:
            for k,_,a,b in t['points']:
                for y,val in ((t['year'],a),(t['year']+1,b)):
                    rs=[r for r in rows if r[0]==self.d['topics'][k] and int(r[1])==y]
                    self.assertEqual(len(rs),10)
                    self.assertAlmostEqual(sum(int(r[4])/int(r[5])*10 for r in rs),val,places=5)
    def test_cases(self):"""))

