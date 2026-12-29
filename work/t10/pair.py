from prepare import *
pairs=[
 ('G02','W02','科学目标与竞赛','如果通用智能的目标是理解世界，先造出来的团队就一定贡献最大吗？'),
 ('P01','W05','善意可以优化吗','当产品用留存率来衡量陪伴时，它会奖励哪些行为，又会错过哪些善意？'),
 ('G01','P02','工作消失以后','如果收入有了保障，什么能接替工作带来的尊严、归属与目标？'),
 ('G06','P03','谁来判断技术有用','评价一个以人为本的系统，谁最有资格定义它带来的改变？'),
 ('G07','W06','学习中的捷径','AI 节省了求解时间，怎么知道学生是否仍然掌握了独立探索的方法？'),
 ('G03','F02','普及与价值分配','AI 更容易使用时，创造出来的收益会留在模型、应用还是使用者手中？'),
 ('G04','W07','难以预测的未来','即使预测很难，哪些减少损失的行动依然值得现在就做？'),
 ('G05','X02','模型映照了什么','人类知识的记录足以让模型学会哪些东西，又会漏掉哪些主观体验？'),
 ('E07','E01','昨天还做不到的事','如果允许两个人用一个月探索，你会重启哪个曾因资源不足而放下的项目？'),
 ('W04','F05','长期判断与现金流','就算长期判断正确，企业的现金还能支撑多久，等得到客户付费吗？'),
 ('E06','F03','变化与可靠性','一个模型怎样才能对新情况灵活应变，对同一笔账始终算出相同的数？'),
 ('E08','W01','保留不同的思路','如果团队成员走过不同的研究道路，开会时如何让这些差异真正显现？'),
 ('E02','E03','卡住之后','下一次实验能分清是代码出了问题，还是你坚持的假设有误吗？'),
 ('W03','X01','黄仁勋两次谈品格','对比两次发言，他把哪些能力与智力区分开来？怎样观察到这些能力？'),
 ('E04','F01','多试几次的代价','试过一千种办法后，如何证明最后留下的那一种没有碰巧适配测试集？'),
 ('E05','F04','转向与取舍','新机会越来越多，怎样分清哪些值得亲自做，哪些应该交给伙伴？'),
 ('F06','F07','建设与验证的时间差','算力投入和产品验证都有提前量。估算 AI 收入时，如何避免把它们算在同一季度？')]
rd=read(w/'deck.json'); by={r['key']:r for r in rd}
pt={}
with (v/'访谈对读.csv').open('w',encoding='utf-8-sig',newline='')as f:
 wr=csv.writer(f);wr.writerow(['主题（编辑配对）','发言人 A','长图 A','视频 A','发言人 B','长图 B','视频 B','延伸问题（编者）'])
 for a,b,h,q in pairs:
  assert a not in pt and b not in pt
  pt[a]=[b,h,q];pt[b]=[a,h,q]
  x,y=by[a],by[b]
  wr.writerow([h,x['person'],a,x['link'],y['person'],b,y['link'],q])
assert set(pt)==set(by)
p=v/'访谈原话长图.html'
s=loadstr(p)
s=s.replace('let topic=',"const paired="+json.dumps(pt,ensure_ascii=False)+";\nlet topic=",1)
s=s.replace('</article>','''<details class="related"><summary id="related-text"></summary><p id="contrast"></p><a id="sibling"></a></details>
 </article>''',1)
s=s.replace('</style>','''.related{border-top:1px solid var(--line);padding:13px 0 3px;margin-top:15px;font-size:14px;color:var(--teal)}.related summary{cursor:pointer;font-weight:600}.related p{margin:9px 0;line-height:1.7;color:var(--ink)}.related a{display:inline-flex;line-height:1.55;text-decoration:underline;text-underline-offset:4px}
@media(min-width:1021px){article{max-height:calc(var(--frame) + 48px);overflow:auto;scrollbar-width:thin;padding-right:7px}}
</style>''')
s=s.replace("$('details').scrollTop=0;", """const [k,h,q]=paired[r.key],sibling=rows.find(i=>i.key===k);
 $('related-text').textContent='对读 · '+h+'　/　'+sibling.person;
 $('contrast').textContent=q;$('sibling').href='#'+k;$('sibling').textContent=sibling.headline+' →';
 document.querySelector('.related').open=false;
 $('details').scrollTop=0;""")
s=s.replace("if(filtered.includes(target))go(target);","if(filtered.includes(target))go(target);")
s=s.replace('图外标题和延伸问题由编辑撰写。','图外标题和问题由编辑撰写。<a href="访谈对读.csv" download style="text-decoration:underline">17 组对读</a>按主题选配，不代表嘉宾互相引用。')
s=s.replace("addEventListener('hashchange',jump);jump();","addEventListener('hashchange',()=>{jump();if(matchMedia('(max-width:1020px)').matches)$('image').scrollIntoView({block:'start'})});jump();")
put(p,s)
q=w/'test.cjs'
s=loadstr(q)
if 'related-text' not in s:
 s=s.replace("await p.locator('#q').fill('黄仁勋')","""await p.locator('[data-id="W04"]').click();await p.locator('#related-text').click();await p.locator('#sibling').click();
 await p.waitForFunction(()=>document.querySelector('#person').textContent==='Dario Amodei');
 await p.locator('#q').fill('黄仁勋')""")
 put(q,s)
print('17 related pairs')
