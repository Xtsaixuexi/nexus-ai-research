from pathlib import Path
import sys
radar=Path('work/v5/radar')
sys.path.insert(0,str(radar))
def edit(name,pairs):
    f=radar/name
    s=f.read_text(encoding='utf-8-sig')
    for a,b in pairs:
        assert a in s,a
        s=s.replace(a,b,1)
    f.write_text(s,encoding='utf8')
edit('refresh.py',[('import ghfeed,webfeed,researchfeed,extra,evidence','import ghfeed,webfeed,researchfeed,extra,evidence,podcasts'),('for c in web+research:',"casts=load('podcasts.json')\n    for c in web+research+casts:"),('    rows,stats=[],[]',"    todo.append(('播客',podcasts,casts))\n    rows,stats=[],[]"),('ThreadPoolExecutor(4)','ThreadPoolExecutor(5)'),("    if safeurl(x.get('ref','')):",'''    ext=x.get('extract') or {}
    if row['kind']=='播客' and safeurl(ext.get('url','')) and ext.get('summary'):
        row['extract']=dict(url=ext['url'],summary=str(ext['summary'])[:360],via=str(ext.get('via','播客简介'))[:100],authors=[],code=[])
    if safeurl(x.get('ref','')):'''),("r['source'].startswith('arXiv'),r['date']","r['source'].startswith('arXiv'),r['kind']=='播客',r['date']"),("if last.get('extract') and","if not row.get('extract') and last.get('extract') and"),("    snap['outcomes']=outcomes(base,snap['life'])","    snap['outcomes']=outcomes(base,snap['life'])\n    import deltas\n    snap['deltas']=deltas.update(snap,base)")])
edit('panel.html',[("['社区',['社区']]]","['社区',['社区']],['播客',['播客']]]")])
edit('studio.js',[('const cues3={',"""const cues3={'播客':['单集简介与时间标记用于检索，未自动收听。','打开原始节目核对主持人、嘉宾和完整表述，再纳入交流榜。'],"""),("x.kind==='视频'?'视频':isgh","x.kind==='视频'?'视频':x.kind==='播客'?'播客':isgh"),("'跨仓','论文','视频','GitHub'","'跨仓','论文','视频','播客','GitHub'"),(' <section class="feature3" id="lead3">',''' <a href="AI交流Benchmark.html" style="display:flex;align-items:center;gap:16px;flex-wrap:wrap;background:#073e36;color:#fcfaef;padding:14px 22px;border-radius:14px;margin:0 0 16px;text-decoration:none"><b>AI 交流 Benchmark</b><span style="font-size:13px;color:#ceecdd">人物 · 单期对话 · 技术观点</span><b style="margin-left:auto;font-size:14px">查看跟踪优先级　↗</b></a>
 <section class="feature3" id="lead3">''')])
import refresh as r,deltas
d=r.prior(r.OUT)
d['deltas']=deltas.update(d,r.prior(Path('outputs/AI情报工作台.html')))
print(len(d['deltas']['events']))
r.OUT.write_text(r.render(d),encoding='utf-8')
Path('work/pre-pod5.html').write_text(r.render(d),encoding='utf-8')

