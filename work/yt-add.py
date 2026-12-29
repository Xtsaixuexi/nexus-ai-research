from pathlib import Path
import json,urllib.request,webfeed
work=Path('work')
config=json.loads((work/'webfeeds.json').read_text(encoding='utf8'))
seed=json.loads((work/'web-seed.json').read_text(encoding='utf8'))
sources=[
 ('Meta · 工程','工程落地','https://engineering.fb.com/','feed/','从工程视角核查实际系统、部署经验和适用条件。'),
 ('Meta · 产品动态','产业应用','https://about.fb.com/news/','feed/','观察产品何时落地，分清预告、开放试用和正式发布。'),
 ('NVIDIA · 官方博客','产业应用','https://blogs.nvidia.com/','feed/','核实算力、生态合作与客户案例，商业数字以可查披露为准。'),
 ('Berkeley AI Research','自动科研','https://bair.berkeley.edu/blog/','feed.xml','沿论文、实验室和代码寻找可复现选题与潜在研究方向。'),
 ('Lilian Weng · 研究笔记','智能体','https://lilianweng.github.io/','index.xml','从研究者的综述和引用文献梳理技术路线与尚未解决的问题。'),
 ('Interconnects · 研究评论','开源模型','https://www.interconnects.ai/','feed','跟踪开源模型研究者观点，回到原论文、代码或模型卡复核。')]
extend=[dict(source=s,topic=t,url=u,feed=u+f,why=w) for s,t,u,f,w in sources]
def get(url):
 return urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0'}),timeout=10).read()
rows,statuses=webfeed.collect(extend,get)
print(statuses)
for c in extend:
 if c not in config:config.append(c)
seed['items']=[s for s in seed['items'] if s['source'] not in [c['source'] for c in extend]]+rows
seed['statuses']=[s for s in seed['statuses'] if s['source'] not in [c['source'] for c in extend]]+statuses
assert len(set(i['url'] for i in seed['items']))==len(seed['items'])
print(len(seed['items']))
(work/'webfeeds.json').write_text(json.dumps(config,indent=2,ensure_ascii=False),encoding='utf8')
(work/'web-seed.json').write_text(json.dumps(seed,indent=1,ensure_ascii=False),encoding='utf8')
