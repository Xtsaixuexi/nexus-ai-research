from pathlib import Path
base=Path('work/v3/radar')
def load(name):return (base/name).read_text(encoding='utf-8-sig')
def write(n,s):(base/n).write_text(s,encoding='utf-8')
p='researchfeed.py'
s=load(p).replace('QUESTIONS = {','QUESTIONS = {\n    "视觉表征":"核对同一场景下的输入视角数、是否能看到未来帧，以及相机位姿误差与显存。",')
s=s.replace('def topic(title):',r'''def is_vector_coding(title):
    return bool(re.search(r'\bvector[ -]quanti[sz]\w*|向量量化',title,re.I) and not re.search(r'weights?|on.device|inference|low.bit|低比特|权重量化',title,re.I))

def topic(title):
    if re.search(r'\b3d reconstruction\b|camera pose|三维重建',title,re.I):
        return '视觉表征' ''').replace(r"if re.search(r'\bvector quantiz\w*',title,re.I) and not re.search(r'weights?|on.device|inference|low.bit',title,re.I):","if is_vector_coding(title):")
write(p,s)
p='weave.py'
s=load(p).replace('from evidence import publisher','from evidence import publisher\nfrom researchfeed import is_vector_coding')
s=s.replace("for j,(_,pattern,_,_) in enumerate(() if administrative else VOCAB):","for j,(subject,pattern,_,_) in enumerate(() if administrative else VOCAB):\n                if subject=='低比特推理' and is_vector_coding(x['title']):continue")
write(p,s)
p='evidence.py'
s=load(p).replace('from weave import ADMIN','from weave import ADMIN\n    from researchfeed import is_vector_coding')
s=s.replace("            field=' '.join([x['title'],x['source']])","            if short=='EDGE' and is_vector_coding(x['title']):continue\n            field=' '.join([x['title'],x['source']])")
write(p,s)
p='../../build3.py'
s=load(p).replace("d['themes']=",'''for x in d['items']:
    if x['kind']=='论文':
        t=r.researchfeed.topic(x['title'])
        if t and x['topic']!=t:
            question=r.researchfeed.QUESTIONS[t]
            x['note']=x['note'].replace(r.researchfeed.QUESTIONS.get(x['topic'],'***'),question)
            x['topic']=t
d['themes']=''')
write(p,s)
p='desk.js'
s=load(p).replace(';orgIndex=-1;mapView()', ';orgIndex=-1;nxTo(1)')
write(p,s)
p='curation.py'
s=load(p).replace("edge('pt','jepa','代码依赖'","edge('jepa','pt','代码依赖'").replace("edge('pt','dino','代码依赖'","edge('dino','pt','代码依赖'")
write(p,s)
p='studio.js'
s=load(p).replace("const hasText=i=>!!noteShelf[i]?.body","const isWritten=s=>!!s&&(!!s.body||!!s.stage&&s.stage!=='需要补证')\nconst hasText=i=>isWritten(noteShelf[i])").replace("Object.values(noteShelf).filter(v=>v.body).length","queueStories.filter(hasText).length").replace("if(!out[s.id]?.body)","if(!isWritten(out[s.id]))").replace("只有你写下的内容会进入个人笔记。保存在本机当前浏览器。","填写笔记或选择非默认判断后自动保存到当前浏览器。")
s=s.replace("  el('saved3').textContent='已保存　'+ndate(val.at,true)","  el('saved3').textContent=hasText(i)?'已保存　'+ndate(val.at,true):'已清空'\n  const countBtn=NX.querySelector('.sub3 button:nth-child(2)');if(countBtn)countBtn.textContent='我的笔记 · '+queueStories.filter(hasText).length")
s=s.replace('const echo=W.echo.find(e=>e.pool.includes(i))','const echoes3=W.echo.filter(e=>e.pool.includes(i))')
s=s.replace("${echo?`<p>同一篇文章中有 ${echo.pool.length} 条帖子线索。${jump('查看同文引用','showCitations('+W.echo.indexOf(echo)+')')}</p>`:''}", "${echoes3.map(t=>`<p>${jump('同文引用 · '+t.pool.length+' 条　'+citationTitle(t),'showCitations('+W.echo.indexOf(t)+')')}</p>`).join('')}")
s=s.replace("D.items[t.pool[0]].title.replace(/^.+? · /,'')","citationTitle(t)")
s=s.replace("function showCitations(i){",'''function citationTitle(t){
 const article=D.items.find(v=>v.url===t.url)
 const match=t.pool.map(j=>D.items[j]).find(v=>v.ref===t.url)
 return article?.title||match?.title.replace(/^.+? · /,'')||t.url.replace(/^https:\\/\\//,'')
}
function showCitations(i){''').replace("link(r.url,'打开引用文章')","link(r.url,citationTitle(r))")
s=s.replace("if(!out[s.id]?.body)","if(!isWritten(out[s.id]))")
s=s.replace("每轮模型费少四成，整通电话却更贵？","每轮模型费降了四成，整通电话却更贵？")
s=s.replace('两条公开路径','两条两步路径').replace('两条两步路径','两条最短路径')
s=s.replace('按原文链接、频道和托管仓库关联。','按原文链接、频道和托管仓库关联。')
s=s.replace("每次解决成本'+(y.resolved>=x.resolved?'上升':'下降')","每次解决成本'+(y.resolved===x.resolved?'变化为':y.resolved>x.resolved?'上升':'下降')")
write(p,s)
p='studio.css'
s=load(p).replace('min-width:86px}', 'min-width:0}')
s+='\n@media(max-width:420px){.cb3{padding:0 5px;gap:1px}.cb3 b{font-size:12px}.cbA{font-size:11px}}'
write(p,s)

