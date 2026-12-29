"""Offline editorial network. Edges store the claim and its own source, not inferred social ties."""
from pathlib import Path
from urllib.parse import urlsplit
import csv
ROOT=Path(__file__).resolve().parent.parent

NODES={
 'mu':('李沐','人物','Mu Li 李沐 mli'), 'aston':('Aston Zhang','人物','Aston Zhang 张阿斯顿'),
 'smola':('Alex Smola','人物','Alex Smola'), 'lipton':('Zach Lipton','人物','Zachary Lipton'),
 'boson':('Boson AI','团队','Boson AI boson-ai'), 'higgs':('Higgs Audio','项目','Higgs Audio higgs-audio'),
 'tts':('Higgs TTS 3','项目','Higgs TTS 3'), 'meta':('Meta','团队','AI at Meta facebookresearch Meta AI'),
 'book':('动手学深度学习','作品','D2L Dive into Deep Learning 动手学深度学习'),
 'llama':('Llama 3','作品','Llama 3.1 Llama 3'),
 'dino':('DINOv3','项目','DINOv3'), 'max':('M. Seitzer','人物','Maximilian Seitzer'),
 'jepa':('V-JEPA 2','项目','V-JEPA VJEPA2 V-JEPA 2'), 'yann':('Yann LeCun','人物','Yann LeCun'),
 'lex':('Lex Fridman','访谈','Lex Fridman'), 'dwark':('Dwarkesh','访谈','Dwarkesh Patel'),
 'mark':('Zuckerberg','人物','Mark Zuckerberg'), 'pt':('PyTorch','团队','PyTorch'),
 'trans':('Transformers','项目','Transformers Hugging Face'),
 'kp':('Karpathy','人物','Andrej Karpathy'), 'ar':('autoresearch','项目','autoresearch'),
 'np':('No Priors','访谈','No Priors'), 'sarah':('Sarah Guo','人物','Sarah Guo'),
 'matej':('Matej Balog','人物','Matej Balog'), 'push':('Pushmeet Kohli','人物','Pushmeet Kohli'),
 'dm':('DeepMind','团队','Google DeepMind'), 'alpha':('AlphaEvolve','项目','AlphaEvolve'),
 'oai':('OpenAI','团队','OpenAI'), 'ant':('Anthropic','团队','Anthropic'),
 'osdk':('Agents SDK','项目','OpenAI Agents SDK openai-agents-python'),
 'asdk':('Claude SDK','项目','Claude Agent SDK claude-agent-sdk-python'),
 'same':('MattyIceMatrix','账号','MattyIceMatrix'), 'qwen':('Qwen4','项目','Qwen4'),
 'hbench':('Avatar Bench','作品','Realtime Avatar Bench'), 'oce':('OpenEvolve','项目','OpenEvolve'),
 'op':('xuexiaowengh','账号','xuexiaowengh'), 'robot':('Robotcell','账号','Robotcell'),
 'cuda':('Mini-Frontier-Lab','项目','Mini-Frontier-Lab'),
 'g':('Graphiti','项目','Graphiti'), 'gm':('CodeWithMoin','账号','CodeWithMoin'),
 'papers':('论文精读','作品','paper-reading 论文精读'),
}
# These names and questions are the stable editorial keys. Row numbers in a
# user's sorted CSV file are never evidence. Preserve the original talk IDs
# for existing bookmarks, with new topics appended after the keyed entries.
FOLLOW={
    'mu':'李沐 · Mu Li', 'boson':'Boson AI', 'meta':'AI at Meta',
    'np':'No Priors', 'kp':'Andrej Karpathy', 'dm':'Google DeepMind',
    'pt':'PyTorch Foundation', 'aston':'Aston Zhang', 'dwark':'Dwarkesh Patel',
    'sarah':'Sarah Guo', 'matej':'Matej Balog', 'push':'Pushmeet Kohli',
    'yann':'Yann LeCun', 'lex':'Lex Fridman', 'oai':'OpenAI', 'ant':'Anthropic',
}
QUESTIONS=(
    '工程团队在版本问答中关注什么？','版本升级后，哪些指标还能比较？',
    '把语音演示和技术文档放在一起','如何区分文献搜索与原创研究？',
    '怎样让智能体连续做实验？','能相信模型对自身的解释吗？',
    '同一模型如何从发布走向应用？','为什么读到拟声词时偶尔会多出音效？',
    '评估器如何决定 AI 能发现什么？','哪些发现可以由程序判分？',
    '读博、工作和创业怎么取舍？','李沐如何拆解 Llama 3.1 论文？',
    '从合著者走到 Meta 论文','当时为什么讨论开源和算力？',
    '世界模型要学会预测什么？','一本书里的研究者网络','从书籍合著到共同创业',
)
def table(name):
    try:
        with (ROOT/name).open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
    except FileNotFoundError as ex:
        raise FileNotFoundError(f'找不到 {name}，请将完整资料解压至同一目录。') from ex

def indexed(name,column,required):
    rows={}
    for row in table(name):
        key=(row.get(column) or '').strip()
        if not key or key in rows:
            raise ValueError(f'{name} 的「{column}」为空或重复，请核对「{key}」。')
        rows[key]=row
    for key in required:
        if key not in rows:raise ValueError(f'{name} 缺少「{column}」为「{key}」的记录。')
    return rows

def valid_url(url):
    page=urlsplit(url)
    return (page.scheme=='https' and bool(page.hostname) and page.username is None
            and not any(c.isspace() for c in url))

def build():
    contacts=indexed('AI关注清单.csv','名称',FOLLOW.values())
    by_question=indexed('公开交流记录.csv','问题',QUESTIONS)
    talks=[by_question[q] for q in QUESTIONS]
    talks.extend(t for q,t in by_question.items() if q not in QUESTIONS)
    for t in talks:
        refs={}
        for part in (t.get('资料及链接') or '').split('|'):
            label,_,url=part.strip().rpartition(' ')
            label=label.strip()
            if not label or label in refs or not valid_url(url):
                raise ValueError(f'「{t["问题"]}」的资料标题或链接异常，请核对「{part}」。')
            refs[label]=url
        t['refs']=[[label,url] for label,url in refs.items()]
    nodes=[dict(id=k,name=n,kind=g,alias=key,contact=contacts[FOLLOW[k]] if k in FOLLOW else None)
           for k,(n,g,key) in NODES.items()]
    edges=[]
    def edge(a,b,verb,claim,t=None,ref='',date='',url='',label='',direct=False):
        if t is not None:
            if not url:
                label=ref
                url=dict(talks[t]['refs']).get(ref,'')
                if not url:raise ValueError(f'「{talks[t]["问题"]}」缺少依据「{ref}」。')
            if not date:date=talks[t]['日期']
        host=urlsplit(url).hostname or ''
        if (a not in NODES or b not in NODES or a==b or not valid_url(url)
                or host in ('x.com','twitter.com') or host.endswith(('.x.com','.twitter.com'))):
            raise ValueError(f'「{verb}」的关系节点或原始依据无效。')
        edges.append(dict(a=a,b=b,verb=verb,claim=claim,talk=t,when=date,url=url,label=label or '原始资料',direct=direct))
    edge('mu','llama','公开精读','李沐把这篇论文分成五期讲解。解读行为只能证明他讨论过这项工作。',11,'五期目录')
    edge('meta','llama','发布模型','Meta 发布 Llama 3.1 并介绍模型与评测。这里将技术报告与同系列模型归入 Llama 3。',11,date='2024.07.23',url='https://ai.meta.com/blog/meta-llama-3-1/',label='Meta 发布页')
    edge('mu','aston','合著教材','《动手学深度学习》初版同时列出 Mu Li 和 Aston Zhang。',15,'初版署名',direct=True)
    edge('aston','llama','论文署名','Aston Zhang 个人主页列出该论文，并注明核心贡献者身份。',12,'个人主页')
    edge('aston','meta','研究贡献','Aston 将自己列为 AI@Meta 的 Llama 团队核心贡献者。此处不推断当前雇佣关系。',12,'个人主页')
    for key in ('mu','aston','smola','lipton'):
        edge(key,'book','初版作者',NODES[key][0]+' 名列该书初版的作者名单。',15,'初版署名')
    edge('mu','smola','共同创办','公司介绍列出两位共同创办人。教材合著另有作者名单可查。',16,'公司介绍',direct=True)
    for k in ('mu','smola'):edge(k,'boson','共同创办',NODES[k][0]+' 是 Boson AI 的联合创始人之一。',16,'公司介绍',direct=True)
    edge('mu','tts','发布演示','李沐频道展示 Higgs TTS 3，配套发布稿列出 Mu Li。',2,'YouTube · 演示')
    edge('boson','tts','团队发布','Boson 的技术文章介绍了这代语音合成模型。',2,'团队原文')
    edge('boson','higgs','维护仓库','Higgs Audio 代码在 boson-ai 组织下发布。',url='https://github.com/boson-ai/higgs-audio')
    edge('mu','higgs','回应问题','账号 mli 参与了关于拟声词意外生成音效的公开讨论。单次报告不足以推断复现概率。',7,'GitHub · 完整讨论')
    edge('boson','hbench','发布评测','Boson 发布实时虚拟人评测，需留意发布方也有参测产品。',date='2026.12',url='https://www.boson.ai/blog/realtime-avatar-bench')
    edge('mu','papers','整理目录','李沐的 GitHub 目录按论文列出各期公开讲解。',11,'五期目录')
    edge('papers','llama','收录讲解','目录收录 Llama 3.1 论文精读。',11,'五期目录')
    edge('meta','dino','发布代码','官方实现托管于 facebookresearch 组织，仓库记录了后续支持。',6,'应用及版本')
    edge('max','dino','论文署名','Maximilian Seitzer 是 DINOv3 的论文作者之一。',6,'论文')
    edge('dino','trans','框架接入','DINOv3 仓库记录当天由 Transformers 开发版支持，8 月 29 日才进入正式版 4.56.0。',6,'应用及版本')
    edge('meta','jepa','发布代码','facebookresearch 提供 V-JEPA 2 训练及评测实现。',14,'开源代码',date='2025.06')
    edge('yann','jepa','论文署名','Yann LeCun 参与 V-JEPA 2 论文。2024 年访谈早于这篇论文。',14,'V-JEPA 2 论文',date='2025.06')
    edge('lex','yann','公开访谈','两人在 38 分 51 秒左右讨论早期 V-JEPA。',14,'YouTube · 38:51',direct=True)
    edge('dwark','mark','公开访谈','访谈涉及开放模型、推理基础设施和能源约束。',13,'节目文字稿',direct=True)
    edge('mark','llama','访谈讨论','这次访谈讨论 Llama 3，早于当年 7 月的 3.1 发布。',13,'节目文字稿')
    edge('meta','pt','同场答疑','PyTorch 2.16 问答嘉宾名单列出来自 Meta 的工程师。仅证明活动中有该团队成员。',0,'活动名单')
    edge('jepa','pt','代码依赖','V-JEPA 2 公开实现以 PyTorch 为基础。',14,'开源代码',date='2025.06')
    edge('dino','pt','代码依赖','DINOv3 提供 PyTorch 参考实现。',6,'应用及版本')
    edge('kp','ar','项目仓库','Karpathy 的公开仓库展示自动化修改与定时训练评测。',4,'项目仓库',date='2026.03')
    edge('kp','sarah','公开访谈','No Priors 节目围绕自动实验、编程与未来技能展开问答。',4,'YouTube · 15:51',direct=True)
    edge('kp','np','访谈嘉宾','15 分 51 秒左右进入自动实验议题。',4,'YouTube · 15:51')
    edge('sarah','np','主持访谈','Sarah 采访了两位研究自动算法搜索的嘉宾。',8,'YouTube · 19:42')
    for k in ('matej','push'):
        edge('sarah',k,'公开访谈','Sarah 与 '+NODES[k][0]+' 在同一期节目探讨自动科研的边界。',8,'YouTube · 19:42',direct=True)
        edge(k,'np','访谈嘉宾',NODES[k][0]+' 参加自动科研这期节目。',8,'YouTube · 19:42')
        edge(k,'dm','嘉宾身份','节目将嘉宾介绍为 Google DeepMind 研究者。身份限于访谈当时。',8,'YouTube · 19:42')
    edge('dm','alpha','团队发布','Google DeepMind 介绍了用自动评估器筛选候选程序的系统。',9,'DeepMind 原文')
    edge('matej','alpha','参与发布','发布文章列出 Matej Balog。',9,'DeepMind 原文')
    edge('meta','cuda','项目仓库','Mini-Frontier-Lab 将研究工作拆成可评估的训练任务。',url='https://github.com/facebookresearch/Mini-Frontier-Lab')
    edge('oai','osdk','项目仓库','openai 组织下的 Python Agents SDK。',url='https://github.com/openai/openai-agents-python')
    edge('ant','asdk','项目仓库','anthropics 组织下的 Claude Agent SDK。',url='https://github.com/anthropics/claude-agent-sdk-python')
    for k,slug in [('osdk','openai/openai-agents-python/issues/6875'),('asdk','anthropics/claude-agent-sdk-python/issues/1700')]:
        edge('same',k,'提交议题','同一公开账号报告了工具被拒绝后日志可能丢失的信息。证据来自该作者的旧版单次测试。',date='2026.12.21',url='https://github.com/'+slug)
    edge('trans','qwen','合并支持','Transformers 通过提案 #51678 增加 Qwen4 支持。',date='2026.12.03',url='https://github.com/huggingface/transformers/pull/51678')
    for k,z,slug,claim in [
        ('op','oce','algorithmicsuperintelligence/openevolve/issues/688','报告候选程序之间的可变输入复用问题。'),
        ('robot','ar','karpathy/autoresearch/pull/668','提案建议对固定预算实验重复测试。'),
        ('robot','trans','huggingface/transformers/pull/52293','在另一个项目提交文档链接改动。账号相同无法证明两个项目有技术依赖。'),
        ('gm','g','getzep/graphiti/issues/2366','报告截止日期与事实失效时间混淆的情况。')]:
        edge(k,z,'公开贡献',claim,date='2026.12',url='https://github.com/'+slug)
    return dict(nodes=nodes,edges=edges,talks=talks)

