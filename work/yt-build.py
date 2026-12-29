import json,re,pathlib
p=pathlib.Path('work')
feeds=[]
for handle,title,topic,why in [
 ('mu_li','李沐','语音与产品','优先找论文讲解与产品实测，核对 Boson 的技术说明。'),
 ('AIatMeta','AI at Meta','视觉与工程','从公开视频追到论文作者和对应版本的项目仓库。'),
 ('NoPriorsPodcast','No Priors','创业与研究','记录嘉宾和争论点，核对项目原文与商业假设。'),
 ('googledeepmind','Google DeepMind','自动科研','优先看研究者如何定义评估方法和实验限制。'),
 ('DwarkeshPatel','Dwarkesh Patel','创业与研究','短片只作入口，判断前回到完整访谈和文字稿。'),
 ('PyTorch','PyTorch','视觉与工程','从发布问答获取技术落地和硬件支持线索。'),
 ('AndrejKarpathy','Andrej Karpathy','自动科研','从可复现实验和公开课程提取低成本验证思路。'),
 ('OpenAI','OpenAI','智能体','用研究员讲解对照系统文档，区分演示与公开功能。'),
 ('anthropic-ai','Anthropic','智能体','记录对智能体和模型行为的可检验问题。')]:
 channel=re.search(rb'www.youtube.com/channel/(UC[A-Za-z0-9-_]{22})',(p/('yt-'+handle+'.html')).read_bytes())[1].decode()
 feeds.append(dict(source=title+' · YouTube',topic=topic,why=why,channel=channel,url='https://www.youtube.com/@'+handle+'/videos',feed='https://www.youtube.com/feeds/videos.xml?channel_id='+channel))
for src,topic,root,fmt,why in [
 ('Boson AI · 研究博客','语音与产品','https://www.boson.ai/blog','boson','对比实时交互、延迟、评测样本和使用成本。'),
 ('Meta · 研究博客','视觉与工程','https://ai.meta.com/blog/','meta','核查具体应用合作与开源模型之间的关系。'),
 ('OpenAI · 官方动态','智能体','https://openai.com/news/','https://openai.com/news/rss.xml','核查研究结果、产品变动与可用范围。'),
 ('DeepMind · 研究博客','自动科研','https://deepmind.google/blog/','https://deepmind.google/blog/rss.xml','留意研究任务、评测指标与实验可复现性。'),
 ('Anthropic · 研究','智能体','https://www.anthropic.com/research','anthropic','从原文确认数据、评测设置和研究局限。'),
 ('Anthropic · 工程','智能体','https://www.anthropic.com/engineering','anthropic','看研究团队工程设计里的成本、延迟和失败模式。'),
 ('Hugging Face · 博客','开源模型','https://huggingface.co/blog','https://huggingface.co/blog/feed.xml','交叉检查模型卡、代码版本和实际资源开销。'),
 ('PyTorch · 技术博客','视觉与工程','https://pytorch.org/blog/','https://pytorch.org/blog/feed/','将新功能和教程与发布记录、硬件条件对照。'),
 ('Google Research · 研究','自动科研','https://research.google/blog/','https://research.google/blog/rss/','将研究原型与已部署案例分开记录。'),
 ('Dwarkesh · 文字稿','创业与研究','https://www.dwarkesh.com/','https://www.dwarkesh.com/feed','核对长访谈上下文、嘉宾身份和预测的时间条件。')]:
 feeds.append(dict(source=src,topic=topic,url=root,why=why,**{('feed' if fmt.startswith('https:') else 'format'):fmt}))
(p/'webfeeds.json').write_text(json.dumps(feeds,indent=2,ensure_ascii=False),encoding='utf8')
