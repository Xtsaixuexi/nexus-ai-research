"""Local patch for the unmodified R15 templates. Accept only an explicit staging directory."""
import sys
from pathlib import Path
stage=Path(sys.argv[1])
if not stage.is_absolute():raise SystemExit('Pass the absolute staging path.')
h=stage.resolve()/'radar'
if stage.name.lower()=='outputs':raise SystemExit('Apply in staging first.')
mods={}
def read(path):return (h/path).read_text(encoding='utf-8-sig')
def rep(s,a,b):
    if b in s:return s
    if s.count(a)!=1:raise ValueError(f'Unexpected occurrences {s.count(a)} of {a[:85]}')
    return s.replace(a,b)
def sect(s,a,z,b):
    if b in s:return s
    i=s.index(a);j=s.index(z,i)
    return s[:i]+b+s[j:]

p=read('front_pulse.py')
p=rep(p,"def _attempt(r):","""def _utc(stamp):
    value=datetime.fromisoformat(stamp.replace('Z','+00:00'))
    return value.astimezone(UTC) if value.tzinfo else value.replace(tzinfo=UTC)

def _attempt(r):""")
p=rep(p,"    value=datetime.fromisoformat(stamp.replace('Z','+00:00'))\n    return value if value.tzinfo else value.replace(tzinfo=UTC)","    return _utc(stamp)")
p=rep(p,"now-datetime.fromisoformat(cur['at'])","now-_utc(cur['at'])")
p=rep(p,"stats=[];found={};added=ok=0","stats=[];found={};addedIds=[];readIds=[];failedIds=[]")
p=rep(p,"            added+=1","            addedIds.append(k)")
p=rep(p,"            if not c:continue\n            ok+=1","            if not c:\n                failedIds.append(r['id']);continue\n            readIds.append(r['id'])")
p=rep(p,"added=added,ok=ok,attempted=len(new)+len(follow)","added=len(addedIds),ok=len(readIds),attempted=len(new)+len(follow),\n                addedIds=addedIds,readIds=readIds,failedIds=failedIds")
mods['front_pulse.py']=p

p=read('front.py')
p=rep(p,"def brief(d):","""def current_x(p,field,x):
    # R15 lacks per-scan IDs. Only use timestamps as fallback for those older snapshots.
    if not p.get('stamp') or p.get('warning'):return False
    if field in p and x['id'] not in p[field]:return False
    value=(x.get('cur') or {}).get('at') if field=='readIds' else x.get('lastTry')
    if field=='readIds' and x.get('error'):return False
    return value==p['stamp']
def brief(d):""")
p=rep(p,"变更 {sum(i['change']=='变更' for i in a['items'])} 条。","变更 {sum(i['change'] in ('变更','补充来源') for i in a['items'])} 条（含补充来源）。")
p=rep(p,'排除仅有转述时间的 X 线索。','仅有日期时按北京时间零点计算，排除仅有转述时间的 X 线索。')
p=rep(p,"    for s in p.get('stats',[]):\n","    if p.get('warning'):rows=[]\n    for s in ([] if p.get('warning') else p.get('stats',[])):\n")
p=rep(p,"        if not x.get('prev') or x['cur']['at']!=p['stamp'] or any(z.get('views') is None for z in (x['cur'],x['prev'])):continue","""        if x.get('error') and current_x(p,'failedIds',x):
            lines.append('- '+link('@'+x['handle'],x['url'])+'　计数读取失败，'+x['error'])
        if not x.get('prev') or not current_x(p,'readIds',x) or any(z.get('views') is None for z in (x['cur'],x['prev'])):continue""")
p=rep(p,'只展示两次快照的差值，采样间隔不同。','只展示本轮复读成功且两次浏览计数均可用的差值，采样间隔不同。')
mods['front.py']=p

p=read('front.js')
p=rep(p,r"safe=u=>/^https:\/\/[^\s\\]+$/i.test(u)&&!u.includes('@')",r"""safe=u=>{
if(typeof u!=='string'||!/^https:\/\/[^/@?#\s\\]+(?:[/?#]|$)/i.test(u)||/[\u0000-\u0020\s\\<>"]/.test(u))return false
try{let a=new URL(u);return a.protocol==='https:'&&!!a.hostname&&!a.username&&!a.password}catch{return false}
}""")
p=rep(p,"xold=X.filter(x=>x.prev&&x.cur&&x.cur.at===P.stamp),xnotes=k=>byid(L.extra,k),","""xnotes=k=>byid(L.extra,k),
xarchived=L.extra.filter(r=>!byid(X,r.id)).map(r=>({...r,url:r.post,title:'',cur:null,archive:true})),
xselected=X.filter(x=>xnotes(x.id)).concat(xarchived).sort((a,b)=>b.date.localeCompare(a.date)),
xCurrent=(r,k,at)=>!!P.stamp&&!P.warning&&P.stamp===at&&(!Array.isArray(P[k])||P[k].includes(r.id)),
xold=X.filter(x=>x.prev&&!x.error&&xCurrent(x,'readIds',x.cur?.at)),
xfailed=X.filter(x=>x.error&&xCurrent(x,'failedIds',x.lastTry)),
xstat=P.warning?[]:P.stats||[],
xWarnCount=Number(!!P.warning)+xstat.filter(s=>s.error).length+xfailed.length,
""")
p=rep(p,"?byid(X,k.slice(2)):k.startsWith('r:')","?(byid(X,k.slice(2))||byid(xarchived,k.slice(2))):k.startsWith('r:')")
p=rep(p,"miss=(P.stats||[]).filter(i=>i.error).length","miss=xWarnCount+D.pstats.filter(r=>r[2]).length")
p=rep(p,"先看这三条　/　本轮","优先阅读　/　本轮 ${D.picks.length} 条")
p=rep(p,"访谈、论文、发布各取最新新增一条，缺项用当轮旧记录补位。","访谈、论文、发布各优先展示最新新增一条，缺少新增时用当轮旧记录补位。")
p=rep(p,"changed:i.change==='变更'","changed:['变更','补充来源'].includes(i.change)")
p=rep(p,"${tag(i.kind)}<span class=\"meta\">","${tag(i.kind)}${['变更','补充来源'].includes(i.change)?tag(i.change,'tag'):''}<span class=\"meta\">")
p=rep(p,"“近 72h”以快照时刻为准，排除 X 转述","“近 72h”以快照时刻为准，只有日期时按北京零点计算，排除 X 转述")
p=rep(p,"i.kind==='X 线索'?'转述':'来源'","i.kind==='X 线索'?'转述':i.date.length===10?'来源日期':'来源'")
p=rep(p,"${tag(r?'本期核对':x.title?", "${tag(x.archive?'编辑存档':r?'本期核对':x.title?")
p=rep(p,"<a class=\"title\" href=\"${e(x.url)}\" target=\"_blank\" rel=\"noopener noreferrer\">${e(info)} ↗</a>","${link(x.url,info,'title')}")
p=rep(p,"x.error?'重读失败，保留旧值':p?'两次读数之差':'单次快照'","x.error?'重读失败，保留旧值':p?xold.includes(x)?'本轮与前次读数之差':'历史读数之差':xCurrent(x,'readIds',c.at)?'本轮首次取数':'历史快照'")
p=rep(p,"'<span class=\"meta\">暂缺互动计数</span>'","'<span class=\"meta\">'+(x.archive?'已超出线索保留期，保留编辑笔记和原帖':x.error?'读取失败，互动计数缺失':'暂缺互动计数')+'</span>'")
p=rep(p,"${dt(P.stamp)} UTC　·　最近三个 UTC 日期的两个公开选编索引。","${P.warning?'已保留的快照　':'采集时刻　'}${dt(P.stamp)} UTC　·　三个 UTC 日期的两个公开选编索引。")
p=rep(p,"stats([[P.discovered||0,'本轮索引去重'],[P.added||0,'首次发现'],[(P.ok||0)+' / '+(P.attempted||0),'计数成功 / 尝试'],[xold.length,'本轮有前后两次读数']])","stats([[P.warning?'—':P.discovered??'—','本轮索引去重'],[P.warning?'—':P.added??'—','首次发现'],[P.warning?'—':(P.ok??'—')+' / '+(P.attempted??'—'),'计数成功 / 尝试'],[P.warning?'—':xold.length,'本轮有前后两次读数']])")
p=sect(p,"let a=X.filter(x=>({checks","function refcard(r)",r"""let needle=xs.trim().toLowerCase().replace(/^@/,'')
let a=(xfilter==='checks'?xselected:X).filter(x=>({checks:true,moves:xold.includes(x),added:xCurrent(x,'addedIds',x.first),deep:x.title,all:true})[xfilter]&&[x.handle,x.id,x.title,xnotes(x.id)?.title,xnotes(x.id)?.summary].join(' ').toLowerCase().includes(needle))
$('#xp').innerHTML=Object.entries(labels).map(([k,v])=>btn('xfilter',k,v,k===xfilter?'on':'')).join('')
let hint=P.warning&&['moves','added'].includes(xfilter)?'本轮 X 更新未完成。可在全部留存查看最近有效记录。':'未匹配这组帖子，可以切换到全部留存。'
$('#view').innerHTML=`<div class="meta pad">${a.length} 条${xfilter==='checks'?'核对笔记':'留存'} · 依原帖时间排序</div>`+a.slice(0,xtake).map(x=>xitem(x)).join('')+(a.length>xtake?btn('xm','','再看 20 条','full'):a.length?'':`<div class="tip">${hint}</div>`)}
""")
p=rep(p,"...D.stats,...(P.stats||[]).map(v=>","...D.stats,...xstat.map(v=>")
p=rep(p,"...D.pstats.map(([source,count,error])=>","...xfailed.map(x=>({source:'@'+x.handle+' · '+x.id,url:x.url,error:x.error,count:null,group:'X 计数'})),...D.pstats.map(([source,count,error])=>")
p=rep(p,"${P.stats?.length||0} 个 X 索引页 · ${D.pstats.length} 份节目目录","${xstat.length} 个 X 索引页 · ${D.pstats.length} 份节目目录${xfailed.length?' · '+xfailed.length+' 条计数失败':''}")
p=rep(p,"||'<p class=\"tip\">未记录来源异常。</p>'","||(P.warning?'':'<p class=\"tip\">未记录来源异常。</p>')")
p=rep(p,"<th>变更</th><th>异常</th>","<th>变更含补充来源</th><th>异常</th>")
mods['front.js']=p

for name,s in mods.items():(h/name).write_text(s,encoding='utf8')
for name in ('test_front_refresh.py',):
    src=Path(__file__).with_name(name)
    if src.exists():(h/name).write_text(src.read_text(encoding='utf-8-sig'),encoding='utf8')
print('Applied X, feed and source fixes in',h)

