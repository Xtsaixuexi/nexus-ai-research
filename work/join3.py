from pathlib import Path
import json
root=Path('work/v3/radar')
def load(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
cases=load('outputs/radar/cases.json')
notes=sum((load('work/notes3'+k+'.json') for k in 'abc'),[])
for n in notes:
    if n['id']>=12:
        cases.append(dict(theme=n.pop('theme'),title=n.pop('title'),q=n.pop('q'),date="12.21",fact=n['evidence'],idea=n['pilot'],links=n['refs']))
assert [n['id'] for n in notes]==list(range(len(cases))) and len(cases)==17
for i,x in enumerate(notes):
    if i==0:x['what']='前一个候选能改写下一个候选的输入。即便后者什么也不做，也可能拿到满分。'
    if i==0:x['evidence']=x['evidence'].replace('，选编时待合并','，实时状态需看核验记录')
    if i==0:x['evidence']=x['evidence'].replace('实时状态需看核验记录','最新状态见核验记录')
    if i==3:x['related'].append(dict(id=13,why='固定实验条件之后，还要排除只靠故障位置就能得到的分数。'))
    if i==6:x['related'].append(dict(id=12,why='交互体验只是部署判断的一部分。把每轮延迟、整通轮次和解决成本放在一起看。'))
    if i==1:x['related'].append(dict(id=16,why='另一条路径是让动作在部分层读取更少的画面区域，代价是可能漏掉关键信息。'))
    if i==5:x['related'].append(dict(id=14,why='把系统昨天答对的问题加入下次更新后的复测，检查写入时是否遗失了历史。'))
(root/'notes.json').write_text(json.dumps(notes,ensure_ascii=False,indent=1),encoding='utf-8')
(root/'cases.json').write_text(json.dumps(cases,ensure_ascii=False,indent=1),encoding='utf-8')
def raw(name):return Path('outputs/radar',name).read_text(encoding='utf-8-sig')
s=raw('refresh.py').replace("        row.update(first=", "        if last.get('extract') and last['title']==row['title'] and last['url']==row['url'] and last.get('source')==row['source']:row['extract']=last['extract']\n        row.update(first=")
s=s.replace("    from window import analyze", "    from window import analyze\n    import curation,weave").replace("    lib['window']=", """    lib['notes']=load('notes.json')
    lib['atlas']=curation.build()
    lib['weave']=weave.build(data,lib['atlas'],lib['cases'])
    lib['window']=""")
s=s.replace("read('desk.css')+", "read('desk.css')+'\\n'+read('studio.css')+").replace("read('desk.js')+", "read('paths.js')+'\\n'+read('desk.js')+'\\n'+read('studio.js')+")
s=s.replace("    page=render(snap)","""    try:
        import enrich
        snap['enrich']=enrich.enrich(snap,fetch)
        print('补充摘要或作者',snap['enrich'].get('added',0),'条',flush=True)
    except Exception as e:
        snap['enrich']={'error':type(e).__name__}
    page=render(snap)""")
s=s.replace("    return template.replace('@@LIBRARY@@',pack(lib)).replace('@@STATE@@',pack(data))", """    values={'@@LIBRARY@@':pack(lib),'@@STATE@@':pack(data)}
    return re.sub(r'@@(?:LIBRARY|STATE)@@',lambda m:values[m[0]],template)""")
(root/'refresh.py').write_text(s,encoding='utf-8')
s=raw('desk.js').replace('\nnxStart()\n','\n')
s=s[:s.index('const nxNav=')]+s[s.index('const ndate='):]
s=s[:s.index('function nxTop(')]+s[s.index('function nxLibrary()'):]
s=s[:s.index("function nxStart()")]+s[s.index("document.addEventListener('keydown'"):]
s=s[:s.index("function nxUpdates()")]+s[s.index('function dossier('):]
s=s.replace("showDialog('专题证据 · '+c.theme,`", "showDialog('专题证据 · '+c.theme,`<div class=\"actline gap\">${jump('阅读拆解与反例 →','readStory('+i+')','nxblue')}</div>")
s=s.replace("showDialog('原始证据',`","showDialog('原始证据',`")
s=s.replace(" <p>${esc(x.note)}"," ${itemDetail(i)}<p>${esc(x.note)}")
s=s.replace('配套代码','索引仓库 · 待核实').replace("el('nxfind')","el('nxfind')")
s=s.replace(" <div class=\"nxpanel nxpad\"><div class=\"nxline nxhead\"><h2>哪些来源在重复引用？"," <div class=\"nxpanel nxpad\"><div class=\"nxline nxhead\"><h2>哪些来源在重复引用？")
s=s.replace(" const xs=current.filter(x=>x.kind==='X 线索'&&x.ref),refs=", " const xs=current.filter(x=>x.kind==='X 线索'&&x.ref),refs=")
s=s.replace(" <div class=\"nxsplit flowSplit\">"," <div class=\"nxsplit flowSplit\">")
s=s.replace("function nxFav(i){const x=D.items[i];","function nxFav(i){const x=D.items[i];")
(root/'desk.js').write_text(s,encoding='utf-8')
s=raw('panel.html')
s=s.replace('核查方法</button>','拆解与关联</button>').replace("link(x.repo,'看代码')","link(x.repo,'候选仓库')")
s=s.replace('function hay(x){return [x.title,x.source,x.topic,x.extra,x.also,x.kind]',"function hay(x){return [x.title,x.source,x.topic,x.extra,x.also,x.kind,x.extract?.summary,...(x.extract?.authors||[])]")
s=s.replace("const title=x.kind==='X 线索'?", "const title=x.kind==='X 线索'?")
s=s.replace("+(info?' · '+esc(info):'')+'</div><div class=\"labels\"", "+(info?' · '+esc(info):'')+'</div>'+itemTeaser(x)+'<div class=\"labels\"")
s=s.replace("看证据和实验方案 →", "看证据和实验方案 →")
s=s.replace("'<article class=\"case box\" id=\"case'+i+'\"><div>", "'<article class=\"case box\" id=\"case'+i+'\"><div>'+jump('阅读拆解','readStory('+i+')','nxblue')+'<div class=\"gap\"></div>")
s=s.replace("保留 radar 目录","保留 radar 目录、AI关注清单.csv 与公开交流记录.csv")
s=s.replace('function showDialog(title,s){', "function showDialog(title,s){")
(root/'panel.html').write_text(s,encoding='utf-8')
p=root/'weave.py'
s=p.read_text(encoding='utf-8-sig').replace("分别看显存","分别看显存").replace("[1,15]),\n ('视觉表征'","[1,16]),\n ('视觉表征'").replace("[1,15]),\n ('混合专家'","[1,16]),\n ('混合专家'")
p.write_text(s,encoding='utf-8')

