import json,sys
from pathlib import Path
p=Path('work/v7/radar')
def change(name,*rules):
 f=p/name;s=f.read_text(encoding='utf-8-sig')
 for a,b in rules:
  assert s.count(a)==1,a
  s=s.replace(a,b)
 f.write_text(s,encoding='utf8')
f=p/'journal_cases.json'
records=json.loads(f.read_text(encoding='utf-8-sig'))
for x,nick in zip(records,['AlphaProof','Densing Law','AI Scientist','AlphaTensor','AlphaDev','FunSearch','AlphaGeometry','GraphCast','写作生产率实验','Cicero','组合泛化','SeamlessM4T','Dreamer','人机协作操控','PaLM']):
 x['alias']=nick
 if x['episode']=='y23bubec':
  x.update(prior='2023-08-22',prior_url='https://doi.org/10.5281/zenodo.8274609',prior_note='同一研究的材料归档',context=['2023-01-04','原刊收稿','收稿日可证明论文已投稿，不代表当日已对外公开。',x['link']],limit='双方任务与模型不同。Nature 在访谈前已收到这篇论文，不能将后续归档或出版当作访谈影响研究的证据。')
 if x['episode']=='y22clune':
  x['context']=['2019','Clune 发表 AI-GAs 预印本','自动产生学习算法的思路在此已有阐述，项目具体系统是后来的工作。','https://arxiv.org/abs/1905.10985']
 if x['episode']=='y22mark':
  x['context']=['2022-02-23','Meta 公布实时语音互译计划','早于访谈，但不等于后续模型已经可以使用。','https://about.fb.com/news/2022/02/inside-the-lab-building-for-the-metaverse-with-ai/']
 if x['episode']=='dw50':
  x.update(prior='2022-04-04',prior_url='https://research.google/blog/pathways-language-model-palm-scaling-to-540-billion-parameters-for-breakthrough-performance/',prior_note='Google Research 介绍模型',date='2023-08',context=['2023-08','核对 PaLM 原刊首页','论文首页给出刊发月份，未列具体日。','https://www.jmlr.org/papers/volume24/22-1144/22-1144.pdf#page=1'],limit='JMLR 目录只给年份，论文首页可核到月份。两人共同研究且同场对谈，不能据此归因到其中一位作者或对谈本身。')
f.write_text(json.dumps(records,indent=1,ensure_ascii=False),encoding='utf8')
change('paper_lab.py',("if last is None:status='仅有刊年'","if last is None:status='仅有年月' if len(c['date'])==7 else '仅有刊年'"),("else:status='早于所列材料'","else:status='早于项目材料'"),("'局限','可复核问题']","'局限','可复核问题','早期材料说明','背景日期','背景事件','背景说明','背景出处']"),("x['limit'],x['next']])","x['limit'],x['next'],x['prior_note'],*x.get('context',['']*4)])"))
js=(p/'papers.js').read_text(encoding='utf-8-sig')
change('papers.js',(next(l for l in js.splitlines() if l.startswith('const nick=')),''),('nick[i]||c.title','c.alias||c.title'),("c.date.length===4?'刊年':'上线'","c.date.length===4?'刊年':c.date.length===7?'刊发月份':'上线'"),(" if(c.prior)events.push", " if(c.context)events.push(event(c.context[0],'ctx',ext(c.context[3],c.context[1]),E(c.context[2])));\n if(c.prior)events.push"),('早于所列材料，仍需核查更早来源和当时的具体承诺。','早于特定项目材料，但已有研究或计划的记录。'),('访谈${gap(c.pubGap,\'期刊\')}','${c.pubGap===null?\'期刊日期精度不足，未计算日差\':\'访谈\'+gap(c.pubGap,\'期刊\')}'),('，\'+gap(c.earlyGap,\'早期材料\')','，访谈\'+gap(c.earlyGap,\'项目材料\')'))

