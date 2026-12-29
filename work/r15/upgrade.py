from pathlib import Path
w=Path(__file__).resolve().parent
s=w/'stage';h=s/'radar'
def fix(p,old,new):
 f=p.read_text(encoding='utf-8-sig')
 if new in f:return
 if old not in f:raise ValueError(old[:70])
 p.write_text(f.replace(old,new,1),encoding='utf8')
def js(a,b):fix(h/'front.js',a,b)
fix(h/'front.py','def data(d):',"""def suggestions(d):
    path=HERE/'front_topics.json'
    if not path.exists():return []
    o=load(path.name)
    if o.get('stamp')!=d['stamp'] or o.get('n')!=len(d['items']):return []
    index={(i['url'],i['title'],i['kind']) for i in d['items']}
    for t in o['rows']:
        for x in t['hits']:
            if (x['url'],x['title'],x['kind'])not in index:raise ValueError('专题候选与本地快照不一致')
    return o['rows']
def data(d):""")
fix(h/'front.py',"return dict(stamp=d['stamp'],previous=", "return dict(matches=suggestions(d),stamp=d['stamp'],previous=")
fix(h/'front.py',"    return '\\n'.join(lines)+'\\n'", """    return '\\n'.join(lines)+'\\n'

if __name__=='__main__':
    import refresh,sys,os
    snap=refresh.prior(refresh.OUT)
    if '--topics' in sys.argv and not suggestions(snap):raise SystemExit('未找到本轮的专题结果。请先运行 front_topics.py。')
    refresh.publish(snap,snap)
    print('前沿页面和简报已同步。')
    if '--open' in sys.argv:os.startfile(str(FILE))""")
js('一条热帖，把现金流少写了多少？','热帖里的负 240 亿，准吗？')
js('翻到甲骨文公告的最后一张现金流表，差了','对照甲骨文公告的自由现金流附表，四舍五入相差')
js('首次收录 / 其中近 72 小时 ','新收录 · 近 72h 有 ')
js('新 X 线索 / 本轮可对比 ','新增 X · 可对比 ')
js('核验材料 / ','材料 · ')
js('新收录 · 近 72h','新增 · 近 72h')
js('本季占比','2026 Q3 占比')
js('公司和时间均有重叠，样本小。这是事后回放，不计入个人预测。','<b>${sum(cards,r=>r.actual)>Math.max(hits(cards,"momentum"),hits(cards,"season"))?"总猜上升在这段样本里反而更准。":""}</b>同一家公司有多季记录，样本小。这是事后回放，不计入个人预测。')
js('语种数无法','语种数无法') if False else None
js('function topic(k){',"""function related(t){const z=byid(D.matches,t.id)
if(!z)return '<div class="tip">更新快照后，可双击 <b>重算专题匹配.cmd</b>，按当前情报重新计算七个专题。未使用旧的匹配结果。</div>'
const card=(v,i)=>`<div class="entry"><span class="score">#${i+1}　${v.score.toFixed(4)}</span>　${tag(v.kind,'tag')} <small>${e(v.source)} · ${e(v.date.slice(0,10))}</small>${link(v.url,v.title,'title')}</div>`
return `<div class="card" id="matches"><div class="eyebrow">机器推荐　/　待人工确认</div><h3>这轮快照里，哪些线索与本题相近？</h3><p class="meta">BGE 对 ${D.items.length} 条存档全部打分，包含历史留存。数值是语义相似度，不能证明材料相关或相互引用。X 线索沿用转述日期。</p><p class="tip">${e(z.query)}</p>${z.hits.slice(0,3).map(card).join('')}<details><summary>展开第 4 至 ${z.hits.length} 条</summary>${z.hits.slice(3).map((v,i)=>card(v,i+3)).join('')}</details></div>`}
function topic(k){""")
js('<a class="btn small" href="#topic/${t.id}/draft">写观点 ↓</a>','${D.matches.length?`<a class="btn small" href="#topic/${t.id}/matches">新线索 ↓</a>`:""}<a class="btn small" href="#topic/${t.id}/draft">写观点 ↓</a>')
js('<div class="card" id="draft">','${related(t)}<div class="card" id="draft">')
js("['BGE 固定题组','2026-12-23'", """['专题语义匹配',D.matches.length?dt(D.stamp):'未计算','重算专题匹配.cmd · 对存档逐条打分，快照变化时隐藏旧结果。'],
['BGE 固定题组','2026-12-23'""")
js('以截至复核日的首次可比披露为准','以截至复核日的首次可比披露为准') if False else None
js('!/^https', '!/^https') if False else None
js('!safe(v.url)||typeof v.title', 'typeof v.url!=="string"||!safe(v.url)||typeof v.title')
js('typeof v.reason!', 'typeof v.reason!') if False else None
js("if(r.v!==1)throw Error();let temp", "if(r.v!==1)throw Error();let temp") if False else None
js("if(!safe(url)||!reason", "if(!safe(url)||!reason") if False else None
js('开放本页与检索接口。','提供本页与检索。')
fix(h/'front.css','nav{gap:8px}','nav{gap:8px} .hero h1{text-wrap:balance}.hero p{max-width:650px}')
fix(h/'front.css','.stats div{padding:10px 12px}', '.stats div{padding:10px 12px}.stats .meta{font-size:12px}.stats strong{margin-bottom:3px}')
(s/'重算专题匹配.cmd').write_text("""@echo off
setlocal
pushd "%~dp0"
chcp 65001 >nul
set "exe=python"
where python >nul 2>&1
if errorlevel 1 set "exe=py -3"
%exe% -B -X utf8 radar\\front_topics.py
if errorlevel 1 goto failed
%exe% -B -X utf8 radar\\front.py --topics --open
if errorlevel 1 goto failed
popd
exit /b 0
:failed
popd
pause
exit /b 1
""",encoding='utf8')
orig=(s/'更新情报.cmd').read_text(encoding='utf-8-sig')
orig=orig.replace('if /I "%~1"=="--check" (\n  popd\n  "%~dp0离线自检.cmd" --check\n)','set "app=refresh.py"\nif /I "%~1"=="--check" (\n  set "app=verify.py"\n  set "launch="\n)').replace('radar\\refresh.py %launch%','radar\\%app% %launch%')
(s/'更新情报.cmd').write_text(orig,encoding='utf8')

