"""Deterministic, offline evidence indexing. Never treats overlap as confirmation."""
import re
import echoes
from datetime import datetime,timedelta
from collections import Counter,defaultdict
from urllib.parse import urlsplit

# Human-authored query vocabulary. None of this is statistical evidence of affiliation.
TRACKS=[
 ('自动科研','AUTO','从候选生成到评测','一个候选程序能否改变下一次测试的输入？',r'auto[- ]?research|openevolve|alphaevolve|mini.frontier.lab|self.evolv|self.improv|evolutionary search|research (agent|automation)|scientific (discovery|agent)|agent.mediated|research scientist|自动科研|自进化|ai4s|科学发现'),
 ('记忆与图谱','MEM','知识会过期','新记录会取代旧知识，还是只把它往后排？',r'graphiti|graphrag|mem0|memhub|memory.{0,15}(agent|conflict|construct)|(?:agent|long.term|conversational|versioned|episodic|safety|persistent) memor|memretain|知识图谱|长时记忆|长期记忆|记忆系统|知识库'),
 ('语音交互','VOICE','实时语音的边界','用户中途打断时，系统能否及时停止并正确恢复？',r'duplex|higgs|boson|voice (agent|ai)|speech|\btts\b|audio|live-1\.2|gemini live|语音|全双工'),
 ('世界模型','WORLD','从视频理解到规划','换一个物体或环境后，评价指标是否依然成立？',r'v.?jepa|dinov3|world[ -](?:model|action)|embodied|robotic|physical ai|世界模型|机器人|具身智能|物理智能'),
 ('低算力','EDGE','推理的成本','硬件、上下文和批量一致时，端到端成本真的下降了吗？',r'gguf|llama\.cpp|quantiz|quantis|offload|on.device|low.memory|low.cost|vram|dgx spark|memory.efficien|低算力|端侧|量化|本地部署|显存|推理加速'),
 ('开源模型','OPEN','从模型到采用','是否已有可用权重、复现资料和框架支持？',r'qwen|deepseek|llama[ .\d]|mistral|gemma|kimi|open.weight|open.source (llm|model)|开源模型|千问|开源大模型'),
 ('工具与智能体','AGENT','智能体执行','工具失效后，能否保持中间状态并恢复？',r'agent.sdk|openai.agents|computer.use|tool[ .-]?(dispatch|call|use)|coding agent|long.running|mcp |browser agent|multi.agent|智能体|代码助手|工具调用')]
# A repository owner, a configured video channel and a domain are separate
# namespaces. A substring in a third-party handle is not publisher evidence.
GITHUB_OWNERS = {
    'facebookresearch': 'Meta', 'boson-ai': 'Boson / 李沐', 'mli': 'Boson / 李沐',
    'google-deepmind': 'Google', 'google': 'Google', 'openai': 'OpenAI',
    'anthropics': 'Anthropic', 'pytorch': 'PyTorch', 'karpathy': 'Karpathy',
    'huggingface': 'Hugging Face',
}
VIDEO_CHANNELS = {
    'ai at meta': 'Meta', '李沐': 'Boson / 李沐', 'google deepmind': 'Google',
    'andrej karpathy': 'Karpathy', 'dwarkesh patel': 'Dwarkesh',
    'pytorch': 'PyTorch', 'openai': 'OpenAI', 'anthropic': 'Anthropic',
}
DOMAINS = {
    'meta.com': 'Meta', 'fb.com': 'Meta', 'boson.ai': 'Boson / 李沐',
    'openai.com': 'OpenAI', 'anthropic.com': 'Anthropic', 'pytorch.org': 'PyTorch',
    'deepmind.google': 'Google', 'research.google': 'Google', 'google.com': 'Google',
    'huggingface.co': 'Hugging Face', 'dwarkesh.com': 'Dwarkesh',
    'news.ycombinator.com': 'Hacker News', 'latent.space': 'Latent Space',
}

def publisher(x):
    link = urlsplit(x.get('ref') or x['url'])
    site = (link.hostname or '').rstrip('.').removeprefix('www.')
    if site in ('arxiv.org', 'huggingface.co') and x['kind'] == '论文':
        return '论文索引'
    if site == 'github.com':
        if x['kind'] == '新仓':
            return 'GitHub 新仓'
        owner = link.path.strip('/').split('/', 1)[0]
        label = GITHUB_OWNERS.get(owner.casefold())
        if label:
            return label
        if owner in DOMAINS.values():
            return 'GitHub · ' + owner
        return owner or site
    if site in ('youtube.com', 'm.youtube.com', 'youtu.be'):
        channel = x['source'].split(' · ')[0].strip()
        return VIDEO_CHANNELS.get(channel.casefold(), channel or site)
    for host, label in DOMAINS.items():
        if site == host or site.endswith('.' + host):
            return label
    return site
def family(r):
    k=r['kind']
    if k=='论文':return '论文'
    if k in ('发布','提交','新仓'):return '代码'
    if k in ('议题','PR'):return '提案与反馈'
    if k in ('模型','数据集'):return '模型与数据'
    return k
def index(data):
    from weave import ADMIN
    from researchfeed import is_vector_coding
    stamp=data['stamp'];now=datetime.fromisoformat(stamp);today=now.date()
    items=data['items']
    results=[]
    for name,short,label,ask,pat in TRACKS:
        # X headlines describe the newsletter; they are not evidence of the cited posts' subjects.
        eligible=[]
        for i,x in enumerate(items):
            date=datetime.fromisoformat(x['date']).date()
            if not 0<=(today-date).days<30 or x['kind']=='X 线索':continue
            if urlsplit(x.get('url','')).hostname=='github.com' and ADMIN.search(x['title']):continue
            if short=='EDGE' and is_vector_coding(x['title']):continue
            field=' '.join([x['title'],x['source']])
            found=re.search(pat,field,re.I)
            if found:
                eligible.append(dict(i=i,org=publisher(x),type=family(x),word=found[0],age=(today-date).days))
        if not eligible:continue
        matched=[z for z in eligible if z['age']<7]
        fresh=[z for z in matched if items[z['i']]['seen']==stamp]
        results.append(dict(name=name,code=short,label=label,ask=ask,pool=eligible,
            new=sum(bool(items[z['i']]['change']) for z in fresh),count=len(matched),
            groups=len(set(z['org'] for z in matched)),
            types=len(set(z['type'] for z in matched)),
            days=[sum(z['age']==d for z in matched) for d in range(6,-1,-1)]))
    return results
def report(data,old):
    items=data['items']
    data['themes']=index(data)
    data['echoes']=echoes.find(data)
    active=[x for x in items if x['seen']==data['stamp']]
    data['runs']=(old.get('runs',[]) + [dict(stamp=data['stamp'],count=len(active),added=sum(x['change']=='新增' for x in active),changed=sum(x['change'] in ('变更','补充来源') for x in active),fail=sum(bool(x.get('error')) for x in data['stats']))])[-60:]
    return data
