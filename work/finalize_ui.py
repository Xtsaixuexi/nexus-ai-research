import json,sys
from pathlib import Path
d=Path('work/v2/radar')
p=d/'cases.json'
cases=json.loads(p.read_text(encoding='utf-8-sig'))
cases.append(dict(date='12.21',theme='智能体日志',q='agent tracing',title='只看运行日志，能区分工具被拒绝、执行失败和成功返回吗？',
fact='同一账号在 OpenAI 和 Anthropic 的 SDK 仓库先后报告日志问题。按作者对旧版本的单次测试，前者的拒绝可能像正常返回，后者的拒绝可能像运行出错。两个报告都来自同一个测试者，版本与记录格式不同，现版本仍需复测。',
idea='用无副作用的本地模拟工具，分别构造调用前拒绝、执行后失败、成功返回相同文字三种情况。每种做 10 次，先记录真实标签，再让不了解标签的人只按脱敏日志分类。比较混淆矩阵和无法判断的比例。若补充结构化事件字段仍无改善，就要重新检查假设。可把交付物做成给智能体团队的回归测试与可观察性报告，付费意愿待访谈。',
links=[['OpenAI SDK #6875','https://github.com/openai/openai-agents-python/issues/6875'],['Claude SDK #1700','https://github.com/anthropics/claude-agent-sdk-python/issues/1700']]))
p.write_text(json.dumps(cases,ensure_ascii=False,indent=1),encoding='utf-8')
p=d/'evidence.py'
s=p.read_text(encoding='utf-8-sig').replace('import re\n','import re\nimport echoes\n',1).replace("    data['themes']=index(data)","    data['themes']=index(data)\n    data['echoes']=echoes.find(data)")
p.write_text(s,encoding='utf-8')
p=d/'desk.js'
s=p.read_text(encoding='utf-8-sig')
s=s.replace(" <div class=\"nxsplit flowSplit\">"," ${echoStrip()}<div class=\"nxsplit flowSplit\">")
s=s.replace(" <div class=\"nxsplit\"><div class=\"nxstack\"><div class=\"nxpanel\"><div class=\"nxline nxcell\"><h2>专题与提案", " ${echoStrip(true)}<div class=\"nxsplit\"><div class=\"nxstack\"><div class=\"nxpanel\"><div class=\"nxline nxcell\"><h2>专题与提案")
s=s.replace("const representative=r.find(x=>x.kind==='PR')||r[0];return", "const representative=r.find(x=>x.kind==='PR')||r[0];return")
s=s.replace("esc(shortRepo(representative))} · ${r.map(x=>'#'+x.number).join(' / ')}", "r.map((x,j)=>esc(j&&x.repo===representative.repo?'':shortRepo(x)+' ')+'#'+x.number).join(' / ')}")
s=s.replace(" <h3>${esc(c?.title", " <h3>${esc(c?.title")
s=s.replace('\nnxStart()\n',r'''
function echoStrip(mini=false){
 const es=D.echoes||[]
 if(!es.length)return mini?'':'<div class="nxpanel nxpad gap"><b>跨仓相似报告</b><p class="nxquiet">过去 30 天未检出满足条件的同账号跨仓记录。'+jump('查看检测方法','echoModal(-1)')+'</p></div>'
 const top=mini?es.slice(0,1):es.slice(0,4)
 return `<div class="nxpanel echostrip">${top.map((e,j)=>{
 const a=D.items[e.i],b=D.items[e.j],org=x=>x.url.split('/')[3],owner=x=>org(x)==='anthropics'?'Anthropic':org(x)==='openai'?'OpenAI':org(x)
 return `<div class="nxline"><div class="badgebar">${badge('跨仓相似报告','gold')}<b>${esc(owner(a))} 与 ${esc(owner(b))}</b> <span>同一账号 · 相隔 ${humanGap(e.seconds)} · 标题词重合 ${Math.round(100*e.terms.length/e.n)}%</span>${a.seen===D.stamp&&b.seen===D.stamp?'':badge('含历史')}</div>${jump('并排核对 →','echoModal('+j+')')}</div>`}).join('')}${!mini&&es.length>4?jump('查看全部 '+es.length+' 组','echoModal(0)'):''}</div>`
}
function echoModal(index){
 let es=D.echoes||[],e=es[index],x=e?[D.items[e.i],D.items[e.j]]:[],c=e?L.cases.findIndex(v=>x.every(t=>v.links.some(l=>l[1]===t.url))):-1
 const clock=s=>ndate(s,true)+':'+s.slice(17,19)
 showDialog('同一作者，两个仓库',`${e?`<div class="nxline"><b>${esc('@'+x[0].extra)}</b>${badge('相隔 '+humanGap(e.seconds),'gold')}${es.length>1?jump('下一组 '+(index+1)+' / '+es.length,'echoModal('+((index+1)%es.length)+')'):''}</div>
 ${x.map((t,j)=>`<section class="thin"><div class="nxline"><b>${esc(t.source.slice(9))}</b>${jump('查看记录','nxCard('+(j?e.j:e.i)+')')}</div><p>${link(t.url,t.title)}</p><p class="nxquiet">${clock(t.date)} 创建　·　${clock(t.first)} 首次收录</p></section>`).join('')}
 <div class="nxcalc"><b>${e.terms.length} 个共同词 / ${e.n} 个不同词 · ${(100*e.terms.length/e.n).toFixed(1)}%</b><p class="nxmono">${esc(e.terms.join(' · '))}</p>两个链接都保留。来自同一账号的材料不能当作两个独立报告者，标题相近也不能说明两处问题相同。</div>
 ${c>=0?`<h3>${esc(L.cases[c].title)}</h3><p>${esc(L.cases[c].fact)}</p>${jump('查看低算力实验设计','dossier('+c+')','nxblue')}`:''}`:''}
 <p class="nxquiet">按 GitHub 登录名与记录类型分组，筛选 30 天内、跨仓库、相隔不超过 24 小时的记录。标题经过 Unicode 规范化和版本号清理，词集合交集至少 5 项，交并比至少 60%。规则主要适合英文标题，阈值用于筛查，未经统计校准。最多保留最近 100 组。</p>`)
}
nxStart()
''')
s=s.replace("t.source.slice(9)","t.source.replace(/^GitHub · /,'')")
p.write_text(s,encoding='utf-8')
p=d/'desk.css'
p.write_text(p.read_text(encoding='utf-8-sig')+"""
.echostrip{margin-top:16px;padding:10px 20px;border-radius:12px;font-size:13px;border-left:3px solid #d88c35}.echostrip .badgebar{gap:12px}.echostrip .nxline+.nxline{margin-top:10px}.echostrip .badgebar>span:not(.nxtag){color:var(--mut)}
@media(max-width:580px){.echostrip{padding:13px 14px}.echostrip .nxline{gap:4px}.echostrip .badgebar{gap:6px}}
""",encoding='utf-8')
sys.path.insert(0,str(d))
import refresh as r,echoes
snap=r.prior(r.OUT)
snap['echoes']=echoes.find(snap)
r.OUT.write_text(r.render(snap),encoding='utf-8')

