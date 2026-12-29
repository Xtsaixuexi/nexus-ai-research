"""Build a bounded local material index. Co-occurrence never writes a factual edge."""
from collections import defaultdict
from datetime import datetime
from urllib.parse import urlsplit,parse_qs,parse_qsl,urlencode
import re
from evidence import publisher
from researchfeed import is_vector_coding

# Title- or project-specific phrases, explanatory prompt, anchor chapters.
VOCAB=[
 ('语音打断','全双工|duplex|barge.in|(?:voice|speech|audio).{0,40}interrupt|interrupt.{0,40}(?:voice|speech|audio)|打断|realtime (?:avatar|voice|audio)|higgs realtime|gemini live|gpt.live','如果只测开口延迟，会漏掉用户打断后仍在说话的时间。哪条证据实际测了停止和恢复？',[6,12]),
 ('语音合成','\\btts\\b|speech synthesis|text.to.speech|语音合成|higgs.audio|音色|voice clon','对照相同的句子、说话人和提示词后，哪些差异仍然存在？',[9,6]),
 ('对话状态','voicebot|voice agents?|voice conversation|dual.audiobench|decision evaluation in calls|语音助手|realtime.avatar|speaker.attributed','听清一句话之后，系统如何确认中断前的操作已经成功？',[12,6]),
 ('自动实验','autoresearch|openevolve|alphaevolve|mini.frontier.lab|自动科研|自动实验|self.evolving.{0,60}(?:research|discovery|experiment)|automate.*research|alpharesearch','修改搜索预算、输入状态或基准分数，候选排名会变吗？',[0,3,8,4]),
 ('智能体诊断','agent failure|agent.s explanation|retest stability|refusals|trace[s]?\\b|observability|agent.sdk|agents.python|可观察性','同一个工具没有如期执行，日志能区分拒绝、失败和正常返回吗？',[11,13]),
 ('长期记忆','long.term memory|memretain|memory construction|versioned memory|conversational memory|temporal normalization|graphiti|mem0ai|silent forgetting|长期记忆|记忆冲突','新事实写入后，旧事实是应该保留、作废，还是带上查询时间？',[14,5,2]),
 ('模型评估','benchmark|评测|evaluation|failure attribution|reasoning.*counting','先跑只使用来源信息的基线，再问指标是否真的反映能力。',[7,3,13]),
 ('世界模型','world.action|world model|world context|v.?jepa|embodied|action dit|具身智能|世界模型|机器人','指标是视频预测误差、动作成功率还是内存消耗？先按任务分层。',[1,16]),
 ('视觉表征','dino.?v3|v.?jepa|3d reconstruction|visual representation|视频理解|视觉表征','同样需要视觉表征，静态几何和时间预测能使用同一组评价条件吗？',[1,16]),
 ('混合专家','\\bmoe\\b|mixture.of.experts|expert (?:upload|offload|routing)|混合专家','每个专家拿到的样本量和传输频次都相同吗？先分开统计。',[15]),
 ('低比特推理','gguf|quantiz|quantis|\\bgptq\\b|量化|low.bit','固定上下文、硬件和任务以后，看峰值内存和错误率是否一起下降。',[15,1]),
 ('Qwen','\\bqwen|千问','分开查模型卡、框架实现和发版记录。谁先提供可运行版本？',[10]),
 ('开放模型',r'open.weight|open.source (?:model|llm)|\bllama[ -]?[0-9]|deepseek|开源模型|开放权重','模型公布、权重下载、许可和框架接入在哪些时间发生？',[10]),
 ('工具调用','tool[ .-]?(?:dispatch|call|use)|\\bmcp\\b|工具调用|computer.use|sandbox','调用请求、实际执行和最终返回分别留下了什么证据？',[11,13]),
 ('推理资源','vram|kv.cache|内存|显存|offload|memory.efficien|flash.attention|inference (?:performance|cost)|推理加速','区分分配量、峰值和吞吐，能用小输入排除哪些解释？',[1,15]),
]
# Exclude administrative events from research comparisons, while retaining
# the original items in the source reader.
ADMIN=re.compile(
    r'\b(?:signed|signing) (?:the )?(?:cla\b|contributor license agreement)|'
    r'\b(?:access|license)\b.{0,65}\b(?:request|rejected|denied|pending|reconsider|approval|humanitarian)\b|'
    r'\b(?:request|rejected|denied|pending|reconsider|approve)\b.{0,65}\baccess\b|'
    r'^(?:merge pull request|dependabot\b|renovate\b|typo\b|bump\b|update dependencies|dependency sweep|chore\b)',
    re.I)
def compact(u):
    p=urlsplit(u);site=p.hostname or ''
    if site in ('arxiv.org','huggingface.co','www.arxiv.org'):
        match=re.fullmatch(r'/(abs|pdf|papers)/(\d{4}\.\d{4,5})(?:v\d+)?(?:\.pdf)?/?',p.path)
        if match:return 'arxiv/'+match[2]
    if site in ('youtube.com','www.youtube.com','m.youtube.com') and p.path=='/watch':
        video=(parse_qs(p.query).get('v') or [''])[0]
        if video:return 'yt/'+video
    if site=='youtu.be' and re.fullmatch(r'/[\w-]+/?',p.path):return 'yt/'+p.path.strip('/')
    query=urlencode([(k,v) for k,v in parse_qsl(p.query,keep_blank_values=True)
                     if not k.lower().startswith('utm_')])
    path=p.path.rstrip('/')
    if site=='github.com':
        fields=path.split('/')
        fields[1:3]=[s.casefold() for s in fields[1:3]]
        path='/'.join(fields)
    return site.removeprefix('www.')+path+('?'+query if query else '')
def age(item,d):return (d-datetime.fromisoformat(item['date'][:10]).date()).days
def build(data,network,cases):
    items=data.get('items',[])
    if not items:return dict(rows=[],groups=[],bridges=[],echo=[])
    today=datetime.fromisoformat(data['stamp'].replace('Z','+00:00')).date()
    exact=defaultdict(list);talks=defaultdict(list)
    for i,c in enumerate(cases):
        for _,u in c['links']:exact[compact(u)].append(i)
    for i,t in enumerate(network['talks']):
        for _,u in t['refs']:talks[compact(u)].append(i)
    edges=defaultdict(set);owners=defaultdict(set)
    for e in network['edges']:
        key=compact(e['url']);edges[key].update([e['a'],e['b']])
    for a,b in [('facebookresearch','meta'),('boson-ai','boson'),('mli','mu'),('karpathy','kp'),('pytorch','pt'),('openai','oai'),('anthropics','ant'),('google-deepmind','dm')]:
        owners[a].add(b)
    projects={'facebookresearch/dinov3':'dino','facebookresearch/vjepa2':'jepa','facebookresearch/mini-frontier-lab':'cuda','huggingface/transformers':'trans','algorithmicsuperintelligence/openevolve':'oce','getzep/graphiti':'g','boson-ai/higgs-audio':'higgs','mli/paper-reading':'papers','karpathy/autoresearch':'ar','openai/openai-agents-python':'osdk','anthropics/claude-agent-sdk-python':'asdk'}
    pub={'Meta':'meta','OpenAI':'oai','Google':'dm','Anthropic':'ant','Karpathy':'kp','PyTorch':'pt','Dwarkesh':'dwark','No Priors':'np'}
    groups=[dict(name=k,question=q,chapters=[i for i in ids if 0<=i<len(cases)],pool=[])
            for k,p,q,ids in VOCAB]
    rows=[];ref=defaultdict(list)
    for i,x in enumerate(items):
        key=compact(x['url']);network_ids=set(edges[key])
        root=urlsplit(x['url']);host=root.hostname or ''
        article=(x['kind']=='X 线索' or host in ('x.com','twitter.com')
                 or host.endswith(('.x.com','.twitter.com')))
        where=publisher(x);members=[];basis='来源网站或频道'
        administrative=False
        if article:
            basis='引文出处，原帖待核'
            for z in [x,*x.get('citations',[])]:
                if z.get('ref') and i not in ref[z['ref']]:ref[z['ref']].append(i)
            network_ids.clear()
        else:
            repo=''
            if host=='github.com':
                fields=root.path.strip('/').split('/')
                slug='/'.join(fields[:2])
                if len(fields)>=2 and x['kind']!='新仓':repo=slug
                network_ids.update(owners[fields[0].casefold()])
                project=projects.get(slug.casefold())
                if project:network_ids.add(project)
                basis='托管仓库，发言人身份待核'
            elif x['kind']=='论文':basis='论文索引，作者以原文为准'
            elif where=='Boson / 李沐':network_ids.add('mu' if x['source'].startswith('李沐') else 'boson')
            elif where in pub and (where!='Google' or 'deepmind' in x['source'].lower()):network_ids.add(pub[where])
            # Detail views draw their neighbours from the group pool too.
            administrative=host=='github.com' and ADMIN.search(x['title'])
            for j,(subject,pattern,_,_) in enumerate(() if administrative else VOCAB):
                if subject=='低比特推理' and is_vector_coding(x['title']):continue
                source='';match=re.search(pattern,x['title'],re.I)
                if not match and repo:
                    match=re.search(pattern,repo,re.I);source='仓库'
                if match:
                    members.append([j,source or '标题',match[0]])
                    if 0<=age(x,today)<30:groups[j]['pool'].append(i)
        rows.append(dict(org=where,admin=bool(administrative),basis=basis,topics=members,nodes=sorted(network_ids),
            chapters=[] if article else sorted(set(exact[key])),
            talks=[] if article else sorted(set(talks[key]))))
    bridges=[]
    for j,g in enumerate(groups):
        vs=g['pool']
        g['orgs']=len({rows[v]['org'] for v in vs})
        g['new']=sum(bool(items[v].get('change')) and items[v].get('seen')==data['stamp'] for v in vs)
        g['kinds']=sorted(set(items[v]['kind'] for v in vs))
        # Find recent cross-format pairs. At least one trigger must come from the title.
        allowed=[v for v in vs if rows[v]['chapters'] or not re.search(r'^docs?\b',items[v]['title'],re.I)]
        title={v for v in allowed if any(k==j and field=='标题' for k,field,_ in rows[v]['topics'])}
        # A repository alone rarely justifies comparison. Require an editorial
        # citation to the record in a related chapter if its title did not match.
        allowed=[v for v in allowed if v in title or set(g['chapters']).intersection(rows[v]['chapters'])]
        def importance(v):
            x=items[v]
            return (bool(rows[v]['chapters']), x['kind']=='论文',x.get('seen')==data['stamp'],
                    bool(x.get('change')),-v)
        if not title or len({items[v]['kind'] for v in allowed})<2 or len({rows[v]['org'] for v in allowed})<2:continue
        used={frozenset((e['a'],e['b'])) for e in bridges}
        # Try anchors cited in multiple chapters first, then try alternatives
        # instead of dropping the topic when the strongest one has no partner.
        for a in sorted(title,key=lambda v:(len(rows[v]['chapters']),importance(v)),reverse=True):
            other=[v for v in allowed if rows[v]['org']!=rows[a]['org']
                   and items[v]['kind']!=items[a]['kind'] and frozenset((a,v)) not in used]
            if not other:continue
            b=max(other,key=lambda v:(bool(set(rows[a]['chapters']).intersection(rows[v]['chapters'])),
                                      v in title,items[v]['kind'] in ['议题','PR','视频'],importance(v)))
            bridges.append(dict(topic=j,a=a,b=b))
            break
    return dict(rows=rows,groups=groups,bridges=bridges,echo=[dict(url=u,pool=vs) for u,vs in sorted(ref.items(),key=lambda z:-len(z[1]))])

