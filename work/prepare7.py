from pathlib import Path
import json,shutil
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
root=Path('work/v7/radar')
cases={}
for x in read('work/chains7.json')+read('work/world7.json'):
 cases[x['doi']]=x
cases['palm']={'episode':'dw50','doi':'','title':'PaLM: Scaling Language Modeling with Pathways','journal':'Journal of Machine Learning Research','date':'2023','link':'https://www.jmlr.org/papers/v24/22-1144.html','prior':'2022-04-05','prior_url':'https://arxiv.org/abs/2204.02311v1','relation':'本人署名','why':'Jeff Dean 与 Noam Shazeer 共同署名 PaLM，后来同场回顾硬件与语言模型的发展。','limit':'JMLR 目录只给年份。该项能说明共同研究与同场对谈，不能归因到某一位作者或对谈本身。','next':'记录一次计算实验公开披露的设备数、批量、吞吐和成功率。缺少任何一项时先列可能的成本区间。'}
for x in cases.values():
 if x['episode']=='y22clune':x['prior_note']='同项目首代预印本，研究版本有变化'
 elif x['episode']=='y22mark':x['prior_note']='同系列早期工作，标题与期刊版有差异'
 elif 'deepmind' in x['prior_url']:x['prior_note']='团队公布竞赛结果'
 elif 'ssrn.com' in x['prior_url']:x['prior_note']='工作论文记录'
 elif x['prior']:x['prior_note']='预印本 v1 提交'
 else:x['prior_note']='更早公开日期待核'
(root/'journal_cases.json').write_text(json.dumps(list(cases.values()),ensure_ascii=False,indent=1),encoding='utf8')
shutil.copyfile('work/jmlr7.py',root/'jmlr_index.py')
shutil.copyfile('work/jmlr7.json','work/cr7/JMLR.json')

