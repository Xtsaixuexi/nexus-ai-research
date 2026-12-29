from pathlib import Path
p=Path('work/panel.html')
s=p.read_text(encoding='utf-8-sig')
s=s.replace('const focal=gh?L.cases[0]:L.cases[2]',"const focal=L.cases[0]").replace("+(gh?0:2)+","+0+")
s=s.replace("const title=x.kind==='X 线索'?x.title.replace(' · ',' 引用文章 · '):x.title","const title=x.kind==='X 线索'?'文中引用 '+x.title:x.title")
s=s.replace("sort='date';page=0;repoMode=false","sort=i===0&&!g&&!p&&!q&&!s?'focus':'date';page=0;repoMode=false")
s=s.replace("options([['date','最新在前']","options([['focus','重点先读'],['date','最新在前']")
s=s.replace('filter();side()',"""if(section===0)document.querySelector('.split').insertAdjacentHTML('beforebegin',themes())
 filter();side()""")
s=s.replace(' stream()\n}',""" if(sort==='focus'){
  const picks=[],used=new Set()
  for(const tag of ['PR','论文','议题','视频','博客','模型','发布','社区']){
   const recent=result.filter(x=>day(x)<7&&x.kind===tag&&!used.has(x.source)&&!(/^(?:docs[(:]|chore|bump|lint|typo)/i.test(x.title)))
   const choice=recent.find(hit)||recent[0]
   if(choice){picks.push(choice);used.add(choice.source)}
  }
  result=picks.concat(result.filter(x=>!picks.includes(x)))
  el('notice').textContent+=' 重点先读按类型各取一条近 7 天记录，优先匹配关注词，其余按时间排列。'
 }
 stream()
}""")
s=s.replace('function side(){',r'''
const lanes=[
 ['自动科研',/openevolve|autores[e]arch|alphaevolve|automated research|self.evolv|mini-frontier-lab|自动科研|自进化/i,'评分标准是否会让未改进的方案看起来更好？'],
 ['记忆与图谱',/mem0ai|memhub|graphiti|graphrag|agent memory|long.term memory|conversational memory|记忆|知识图谱|versioned memory/i,'它是否能保留旧记录，又按正确时间回答？'],
 ['语音与交互',/duplex|higgs|boson|语音|tts\b|audio|live-1\.2|gemini live|speech/i,'几家团队在测相同任务吗？能否用同一段音频复测？'],
 ['世界模型',/vjepa|v-jepa|world model|world.action|world-model|dinov3|世界模型|具身智能/i,'论文目标有没有对应的代码实现或可重现的任务？'],
 ['低算力',/gguf|quantiz|quantis|llama\.cpp|quantized|低算力|端侧|量化|本地部署|on.device|low.memory/i,'看实际机器、峰值内存和延迟，避开只报吞吐量的结论。'],
 ['模型落地',/qwen|deepseek|llama.4|mistral|千问|falcon|kimi/i,'区分预告、开放权重、框架接入与商业使用。']
]
const related=i=>week.filter(x=>x.kind!=='X 线索'&&lanes[i][1].test([x.title,x.source].join(' ')))
function themes(){
 const list=lanes.map((v,i)=>{const a=related(i),n=new Set(a.map(x=>x.source)).size;return n>1?'<button class="outline" onclick="cross('+i+')">'+v[0]+' · '+n+' 源</button>':''}).join('')
 return list?'<div class="row gap"><b style="font-size:13px">7 天同题线索</b>'+list+'</div>':''
}
function cross(i){
 const g=related(i),sources=[...new Set(g.map(x=>x.source))]
 const sorted=sources.map(s=>g.find(x=>x.source===s))
 const rows=[...sorted,...g.filter(x=>!sorted.includes(x))]
 showDialog(lanes[i][0]+' · '+sources.length+' 路来源','<p class="call gap">'+lanes[i][2]+'</p><p class="minor">按标题与来源中的主题词聚合。每路先列一条，来源可能相互引用，不能视为独立证实。</p>'+rows.map(x=>'<div class="line"><div class="minor">'+esc(x.date.slice(0,10))+'　'+esc(x.kind)+' · '+esc(x.source)+'</div><b>'+link(x.url,x.title)+'</b><p class="minor">'+esc(x.note)+'</p></div>').join(''))
}
function side(){''')
s=s.replace("if(x.paper)links.push(link('https://arxiv.org/abs/'+x.paper,'arXiv'),link('https://huggingface.co/papers/'+x.paper,'HF 检索').replace('HF 检索','HF 论文页'))","if(x.paper)links.push(link('https://arxiv.org/abs/'+x.paper,'arXiv'),link('https://huggingface.co/papers?q='+x.paper,'HF 查找'))")
s=s.replace("if(el", "if(el")
s=s.replace("title:'", "title:'")
s=s.replace("以原站为准","以原站为准")
s=s.replace("if(section===0)document.querySelector('.split')","if(section===0)document.querySelector('.split')")
p.write_text(s,encoding='utf8')
