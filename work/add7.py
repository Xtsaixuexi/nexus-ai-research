from pathlib import Path
src=Path('work/v7/radar')
def edit(file,olds):
    p=src/file
    s=p.read_text(encoding='utf-8-sig')
    for x,y in olds:
        assert s.count(x)==1,(x,s.count(x))
        s=s.replace(x,y)
    p.write_text(s,encoding='utf8')
edit('journal_fetch.py',[("    for code,_,issn,_ in SOURCES:", """    if (not args.venues or 'JMLR' in args.venues) and not (root/'JMLR.json').exists():
        import jmlr_index
        write(root/'JMLR.json',jmlr_index.collect())
    for code,_,issn,_ in SOURCES:""")])
edit('paper_lab.py',[
('    return list(papers.values()),audit', '''    # Position within the filtered journal-year group. Midrank ties; never impute missing data.
    for row in audit:
        if row['unique']!=row['total']:raise ValueError(f"请核对返回总数与独立标识 {row['code']} {row['year']}")
    groups=defaultdict(list)
    for x in papers.values():
        x['pct']=None
        if x['cites'] is not None:groups[x['code'],x['date'][:4]].append(x)
    for g in groups.values():
        counts=Counter(x['cites'] for x in g)
        rank={};n=0
        for k in sorted(counts):
            rank[k]=round(100*(n+counts[k]/2)/len(g),2)
            n+=counts[k]
        for x in g:x['pct']=rank[x['cites']]
    return list(papers.values()),audit'''),
('rows.append(dict(year=y,points=points,interview=rankcorr(a,c),prior=rankcorr(b,c)))','''rows.append(dict(year=y,points=points,interview=rankcorr(a,c),prior=rankcorr(b,c),
                         growth=rankcorr(a,[round(j-i,6) for i,j in zip(b,c)])))'''),
("    for i,r in enumerate(rows):\n        variants=[replay(papers,talks,s[0])[i] for s in SOURCES if s[0] not in ('Nature','Science','NatMeth')]", """    checks=[replay(papers,talks,s[0]) for s in SOURCES if s[0] not in ('Nature','Science','NatMeth')]
    for i,r in enumerate(rows):
        variants=[s[i] for s in checks]"""),
("'注册参考数','题名命中方向'", "'注册参考数','同刊同年样本被引百分位','题名命中方向'"),
("x['cites'],x['refs'],'、'.join", "x['cites'],x['refs'],x['pct'],'、'.join"),
("    return files", """    files[BASE.parent/'论文直接引用.csv']=csvout([['被引文献','早期 DOI','早期日期','施引文献','后期 DOI','后期日期','原文入口','位置','内容','边界']]+[
        [e[k] for k in ('from_title','from_doi','from_date','to_title','to_doi','to_date','url','cue','why','limit')] for e in d['edges']])
    files[BASE.parent/'技术方向预测回放.csv']=csvout([['起始年','目标年','方向','年内主话题访谈数','当年等权占比 %','次年等权占比 %','增量百分点','访谈与次年排序相关','当年与次年排序相关','访谈与增量排序相关','访谈去一刊最低','访谈去一刊最高','延续去一刊最低','延续去一刊最高']]+[
        [r['year'],r['year']+1,d['topics'][k],n,a,b,round(b-a,6),r['interview'],r['prior'],r['growth'],*[r['sensitivity'][i] for i in (0,2,1,3)]] for r in d['tests'] for k,n,a,b in r['points']])
    return files"""),
("payload=dict(asof=asof,catalog=", """cut=json.loads((root/'NMI2026.json').read_text(encoding='utf-8-sig'))['end']
    payload=dict(asof=asof,cut=cut,catalog=""")
])
edit('valueboard.html',[('class="row actions">','class="row actions"><a href="AI论文与思想追踪.html">论文库 ↗</a>')])
edit('valueboard.py',[("return dict(**v,history=","return dict(**v,paperCases=sorted(set(c['episode'] for c in load('journal_cases.json'))),history=")])
edit('value_main.js',[('let topic=mode===', 'let topic=mode==='),('h2>`;\n if(single){','''h2>`;
 if(single||topic){
 const linked=single&&D.paperCases?.includes(t.id);
 h+=`<a href="AI论文与思想追踪.html#${linked?'talk='+encodeURIComponent(t.id):'topic='+encodeURIComponent(j)}">${linked?'核对论文、访谈和早期材料':'追踪这个方向的论文与访谈'} ↗</a>`;
 }
 if(single){''')])
p=src/'studio.js'
s=p.read_text(encoding='utf-8-sig')
l=next(l for l in s.splitlines() if '<a href="AI交流Benchmark.html"' in l)
s=s.replace(l,l+'\n'+l.replace('AI交流Benchmark','AI论文与思想追踪').replace('AI 交流 Benchmark','AI 论文与思想追踪').replace('跨年比较 · 视频库 · 技术观点','13 本期刊 · 引用关系 · 预测回放').replace('查看跟踪优先级','浏览论文与证据').replace('background:#073e36','background:#23534c'))
p.write_text(s,encoding='utf8')

