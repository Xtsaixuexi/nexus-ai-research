// Pair-specific reading prompts remain attached to arXiv IDs if ranking changes.
function overlapTitle(t){return [t.a,t.b].map(i=>D.items[i].title.split(':')[0]).join(' × ')}
function overlapBlock(n=2){
 const hits=W.overlaps
 if(!hits.length)return ''
 return pane(heading('论文署名交集',badge(hits.length+' 组','green'))+'<p class="nxquiet">跨主题找线索。两篇论文至少有两个完整署名相同，身份仍待核实。</p>'+
 hits.slice(0,n).map((t,k)=>`<button class="inter3" onclick="overlapDetail(${k})"><b>${t.names.length}</b><span>${esc(overlapTitle(t))}<small>查看署名与原文　↗</small></span></button>`).join('')+
 (hits.length>n?jump('其余 '+(hits.length-n)+' 组 →',"nxSearch();findScope='署名';nxResults()"):''))
}
function overlapDetail(k){
 const t=W.overlaps[k]
 const note={
 '2612.30758/2612.31363':['同一场景，允许看到的帧不同','Delta3R 逐帧更新固定大小的状态。WorldMirror 3 可以同时利用多个视角，在不同网络层分配注意力。离线方法能看到未来帧，直接比较最终精度会混入这部分优势。','先做一张对照表。取相同帧数，记录能否看未来帧、首帧等待、峰值显存和相机位姿误差。缺项留空。若产品必须边走边建图，先筛掉无法流式输出的设置。'],
 '2612.28220/2612.30884':['同一批样本带来了两种收益吗？','一篇区分答对更多题和节约推理词元，另一篇同时报告客服旧信息误用率和满意度。两项总体数字一起改善，无法说明同一批用户同时受益。','用本地表格做一次交叉检查。把回答按是否提到过期账号分组，再按是否满意分列，统计两者交集。没有逐条标注时，无法从边际比例还原联合分布。']
 }[t.papers.join('/')]
 showDialog('共同署名线索 · '+t.names.length+' 个名字',`<div class="badgebar">${t.names.map(n=>jump(n,"nxSearch("+JSON.stringify(n)+")",'outline')).join('')}</div>
 <p class="nxquiet">按各篇前 12 位署名中的多词姓名匹配。点击姓名可查其他论文。这里没有做身份消歧，不能推断作者所属团队、项目合作或技术沿用。</p>
 ${note?`<div class="nxcalc success"><small>编辑思考</small><h3>${note[0]}</h3><p>${note[1]}</p><p><b>可做的小实验</b>　${note[2]}</p></div>`:''}
 ${[t.a,t.b].map((i,j)=>`<div class="thin">${itemRow(i)}<div class="links">${link('https://arxiv.org/abs/'+t.papers[j],'核对 arXiv 原文 · '+t.papers[j])}</div></div>`).join('')}
 <details><summary>匹配口径</summary><p>覆盖本地保留的论文。按 arXiv 编号去重，统一字符宽度、大小写和空格，至少有两个不同姓名相同才入选。跳过在 40 篇以上重复的名字，最多展示 30 组。单词姓名、拼写变体或未收录作者都可能遗漏。</p></details>`)
}

