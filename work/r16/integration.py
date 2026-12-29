from pathlib import Path
w=Path(__file__).parent;s=w/'stage';h=s/'radar'
def edit(f,replace):
    p=h/f
    t=p.read_text(encoding='utf-8-sig')
    for a,b in replace:
        if b and b in t:continue
        assert a in t,a
        t=t.replace(a,b,1)
    p.write_text(t,encoding='utf8')
def change(f,start,end,body):
    p=h/f;t=p.read_text(encoding='utf-8-sig')
    if body in t:return
    i=t.index(start);j=t.index(end,i)
    p.write_text(t[:i]+body+t[j:],encoding='utf8')
def read(f):return (w/f).read_text(encoding='utf-8-sig')
(h/'insights.js').write_text(read('a1.txt')+'\n'+read('a2.txt'),encoding='utf8')
edit('insights.py',[("if p.get('warning')or not v","if p.get('warning')or r.get('error')or not v")])
change('front.py','def panel():','def age(','''def panel():
    import finance_analysis
    return finance_analysis.compute(ROOT)['panel']
''')
edit('front.py',[
("    lib=load('front_library.json');b=", "    import insights\n    analytics=insights.compute(d,ROOT)\n    banks=analytics['finance'].pop('panel')\n    lib=load('front_library.json');b="),
("videos=vids,panel=panel(),journals=len(table('AI期刊论文数据.csv'))","videos=vids,panel=banks,analytics=analytics,journals=analytics['journals']['n']"),
("'CSS':read('front.css'),'JS':read('front.js')","'CSS':read('front.css')+'\\n'+read('insights.css'),'JS':read('front.js').replace('/*ANALYSIS*/',read('insights.js'))"),
("    for i in a['picks']:lines.append",'''    from desk_report import digest
    lines[-2:]=digest(a)+['','## 优先打开','']
    for i in a['picks']:lines.append''')
])
edit('front.js',[
("tabs={home:'本轮速览',pulse:", "tabs={home:'本轮速览',analysis:'数据分析',pulse:"),
("({home,pulse,topic,verify,search,sources})","({home,pulse,topic,verify,search,sources,analysis})"),
("window.onhashchange=()=>draw();draw()", "/*ANALYSIS*/\nwindow.onhashchange=()=>draw();draw()"),
("switch(a){\ncase 'filter':","analysisEvent(a,k)\nswitch(a){\ncase 'filter':"),
('>核对原表<','>核对原表<') if False else ("${link(ref('f01').url,'核对原表','more')}", """<a class="more" href="#analysis/finance">看财报数据 →</a>${link(ref('f01').url,'核对原表','more')}"""),
('这次更新了什么</h2>', '''这次更新了什么</h2><p><a href="#analysis/feed">各来源新增贡献 →</a>　<a href="#analysis">四公司财报分析 →</a>　<a href="#analysis/ideas">访谈预测力 →</a>　${local('热点选题/热点选题台.html','30 期选题台')}</p>'''),
('从研究到表达</h3>', '从研究到表达</h3>${local("热点选题/热点选题台.html","30 期选题与口播","btn full dark")}'),
('<h2>下一季，现金购建支出','<a href="#analysis/finance" class="btn small">平衡准确率与样本敏感性 →</a><h2 class="note">下一季，现金购建支出'),
('共 ${cards.length} 次。','共 ${cards.length} 次。'),
('${link(r.url,r.asof)}</td>','${link(r.url,r.asof)} ${r.prevUrl?link(r.prevUrl,"前期"):""}</td>'),
("function search(){const q=", "let lookupTicket=0,requestCtrl=null;function abortLookup(){lookupTicket++;requestCtrl?.abort();requestCtrl=null;pending=false;err=''}\nfunction search(){const q="),
('if(!t||pending)return;pending=true;',"""if(!t||pending)return;const token=++lookupTicket;requestCtrl=new AbortController();pending=true;count=8;resultType='';"""),
("fetch('ask',{method:'POST'","fetch('ask',{signal:requestCtrl.signal,method:'POST'"),
("res=await req.json();if(!req.ok","res=await req.json();if(token!==lookupTicket)return;if(!req.ok"),
("catch(x){err='未完成。","catch(x){if(token!==lookupTicket)return;err='未完成。"),
("finally{pending=false;if(route()", "finally{if(token===lookupTicket){requestCtrl=null;pending=false;if(route()"),
("==='search')search()}}}}","==='search')search()}}}}}"),
("case 'pair':case 'trial':if(a", "case 'pair':case 'trial':abortLookup();if(a"),
('${quality()}<div class="split"',"""<p class="card"><a href="#analysis/bge">查看扩库实验，逐题比较指定目标的名次与新首位 →</a></p>${quality()}<div class="split" """.rstrip()),
('function topic(k){let t=',"""const drafts=Object.create(null)
document.addEventListener('input',ev=>{if(ev.target.id==='note'){let k=ev.target.dataset.topic;drafts[k]=ev.target.value;$('#unsaved').textContent='暂存在本页。刷新或关闭前请保存。'}})
function topic(k){let t="""),
('id="note" rows=','id="note" data-topic="${t.id}" rows='),
('e(mem.notes[t.id]??t.post)','e(drafts[t.id]??mem.notes[t.id]??t.post)'),
('手动保存后再切换。','<span id="unsaved">${Object.hasOwn(drafts,t.id)?"暂存在本页。刷新或关闭前请保存。":"保存后可从我的手记导出。"}</span>'),
("case 'save':mem.notes[k]=$('#note').value;persist();toast", "case 'save':mem.notes[k]=$('#note').value;persist();if(ok){delete drafts[k];$('#unsaved').textContent='已保存。'}toast"),
("const v=JSON.parse(localStorage.getItem(STORE)||'null');if(v&&v.v===1)mem=v", "const v=JSON.parse(localStorage.getItem(STORE)||'null');if(v)mem=validateBook(v)"),
("function persist(){try{localStorage", """function validateBook(r){
 if(!r||r.v!==1||!['stars','notes','log','done'].every(g=>r[g]&&typeof r[g]==='object'&&!Array.isArray(r[g])))throw Error()
 for(const g of ['stars','notes','log','done'])for(const [k,v] of Object.entries(r[g])){
 if(!/^(?:[a-z0-9]{1,32}|[rx]:[0-9a-z]+)$/.test(k)||k in Object.prototype)throw Error()
 if(g==='stars'&&(!safe(v.url)||typeof v.title!=='string'))throw Error()
 if(g==='notes'&&(!byid(L.topics,k)||typeof v!=='string'))throw Error()
 if(g==='done'&&v!==true)throw Error()
 if(g==='log'){const q=byid(L.questions,k);if(!q||!Number.isInteger(v.p)||v.p<0||v.p>100||!validDate(v.at)||v.at.slice(0,10)>='2027-01-10'||v.at>new Date().toISOString())throw Error()
 if(v.y==null){if('url'in v||'reason'in v||'closed'in v)throw Error()}
 else if(![0,1,'?'].includes(v.y)||!validDate(v.closed)||v.closed.slice(0,10)<q.due||v.closed>new Date().toISOString()||!safe(v.url)||typeof v.reason!=='string'||!v.reason.trim())throw Error()}
 }
 return r
}
function persist(){if(!ok){caption();return}try{localStorage"""),
("if(!ok)notes.push('当前浏览器无法保存，请在关闭前导出手记。')","if(!ok)notes.push('本地记录无法读取或保存，已停止写入以保护原数据。请在关闭前导出本次手记。')"),
("if(!mem.stars", "if(!mem.stars") if False else ("const a=Object.entries(mem.stars);", "const a=Object.entries(mem.stars);") if False else ("if(!f||f.size>5000000)throw Error();const r=JSON.parse(await f.text());","if(!f||f.size>5000000)throw Error();const r=validateBook(JSON.parse((await f.text()).replace(/^\\\\uFEFF/,'')));"),
("const lock='2027-01-10'", "const lock='2027-01-10'"),
("if(utc()>=lock||mem.log[k])return;","if(utc()>=lock||mem.log[k]){verify();return toast('已截止或已登记')};")
])
change('front.js',"if(r.v!==1)throw Error();let temp=","mem=temp;persist();book();","""let temp=JSON.parse(JSON.stringify(mem));for(let g of ['stars','notes','log','done'])for(const [k,v]of Object.entries(r[g]))if(!Object.hasOwn(temp[g],k))temp[g][k]=v;
""")
edit('front.js',[("replace(/^\\\\uFEFF/","replace(/^\\uFEFF/")])

