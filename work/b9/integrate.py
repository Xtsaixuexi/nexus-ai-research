from pathlib import Path
import sys
v=Path('work/v9');r=v/'radar'
(v/'启动BGE检索.cmd').write_bytes(b'@echo off\r\nsetlocal\r\ncd /d "%~dp0"\r\npython -B -X utf8 "radar\\bge_live.py"\r\nif errorlevel 1 pause\r\n')
def replace(f,pairs):
 path=r/f;s=path.read_text(encoding='utf-8-sig')
 for old,new in pairs:
  assert old in s,old
  s=s.replace(old,new)
 path.write_text(s,encoding='utf8')
replace('financebench.py',[('def encode(self,texts,isquery):','def encode(self,texts,isquery,cacheable=True):'),('if path.is_file():','if cacheable and path.is_file():'),('np.savez_compressed(path,vec=vec,starts=starts)','if cacheable:np.savez_compressed(path,vec=vec,starts=starts)'),('def exact(encoder,question_texts,candidate_texts):','def exact(encoder,question_texts,candidate_texts,cache_queries=True):'),('encoder.encode(question_texts,True)','encoder.encode(question_texts,True,cache_queries)'),("for x in bank])","for x in bank],cache_queries=not bool(query))")])
replace('bge.js',[("const nav={","if(location.protocol==='http:'){const home=document.querySelector('.home');home.href='#home';home.textContent='检索首页';document.querySelector('.brand').href='#home'}\nconst nav={")])
script=(r/'finance.js').read_text(encoding='utf-8-sig')
p1=script.index(' root.innerHTML=',script.index('function lab(){'))
p2=script.index(' <section class="card"><div class="bar"><h2>12 份',p1)
new=""" root.innerHTML=`<div class="hero"><div class="bar"><h1>BGE 全量检索 · 2022 至 2026 年财报</h1><a class="push" href="BGE全量检索.html">打开逐题排名 ↗</a></div><p>对每个问题计算所有候选的向量相似度。每题 356 条财务记录，不按公司、年份或关键词预筛。</p></div>
 <section class="card"><div class="bar"><h2>能不能找齐计算一个季度所需的证据？</h2><a class="push" href="BGE年度评测.csv" download>导出年度结果 ↓</a></div>
 <p>前五名找齐表示所有所需的标注记录都在前五名内。命中任一条只能说明找到部分线索。以下三个题库的候选粒度不同，结果应分别解读。</p>
 <div class="scroll"><table><thead><tr><th>候选内容</th><th>问题 × 候选</th><th>首位命中</th><th>前五任一</th><th>前五找齐</th><th>多份找齐</th></tr></thead><tbody>${b.methods.filter(m=>m.id!=='video').map(m=>`<tr><td>${E(m.name)}</td><td>${m.n} × ${m.bank}</td><td>${m.hit1}</td><td>${m.hit5}</td><td><b>${m.all5} / ${m.n}</b>　${pct(m.all5/m.n)}<div class="scale"><i style="width:${pct(m.all5/m.n)}"></i></div></td><td>${m.multi?m.multi.all5+' / '+m.multi.n:'—'}</td></tr>`).join('')}</tbody></table></div>
 <div class="call"><b>给候选加上自然季度，单份结果改善，双份结果下降。</b><p>单份证据找齐从 96 道增到 193 道。需要两份相减的 108 题，找齐从 11 道降到 5 道。第二版在观察第一版后设计，尚未经过独立测试。</p></div>
 <div class="links"><a href="BGE全量检索.html">查看 BGE 结果</a><a href="BGE全量检索.html#video">按问题找访谈</a><a href="BGE检索说明.md">模型与复算</a><a href="BGE逐题结果.csv" download>逐题明细 ↓</a></div>
 <small>SEC 题依据真实披露构造，使用固定模板。FinanceBench 仅有 168 个标注证据页，FinAgent 为 34 条短摘。评测只统计证据检索，不代表答案正确性或预测能力。</small></section>
"""
script=script[:p1]+new+script[p2:]
script=script.replace('以下为各文作者或机构报告的结果，含预印本。上方的检索实验为本地复算。','以下为作者或机构报告的结果，含预印本。上方为本地检索实验。')
script=script.replace('<h1>从一段访谈，追到一笔账</h1>','<h1>从一段访谈，追到一笔账</h1><a href="BGE全量检索.html">BGE 全量检索 ↗</a>')
(r/'finance.js').write_text(script,encoding='utf8')
src=Path('work/release8.py').read_text(encoding='utf-8-sig').replace('v8','v9')
Path('work/release9.py').write_text(src,encoding='utf8')
sys.path.insert(0,str(r))
import bge_report as b,finance
b.save()
finance.save()

