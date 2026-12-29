"""Curated public paper, model, dataset and discussion feeds. No API keys required."""
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone, timedelta
from email.utils import parsedate_to_datetime
import html
import json
import re
from urllib.parse import urlsplit
from xml.etree import ElementTree as ET


# Titles are signals, not inferences about the authors' results.
TOPICS = [
    ("自动科研", r"auto(?:mated|nomous)?[ -]?(?:research|scien(?:tist|ce)|discover)|scientific (?:discover|agent|reason|research)|research (?:agent|automation)|self[ -]?(?:evol|improv)|自动科研|自进化|科学发现|科研智能体|AI4S"),
    ("长期记忆", r"memor(?:y|ies|iz)|long.term (?:context|dialog)|lifelong|continual learning|长期记忆|长时记忆|记忆更新"),
    ("世界模型", r"world[- ]?(?:action|model)|robotic|embodied|v.jepa|simready|physicalai|具身|世界模型|机器人"),
    ("语音", r"speech|speaker|transcri|(?<![a-z])asr(?![a-z])|audio|voice|duplex|tts|语音|声音|对话模型"),
    ("低算力", r"on.device|small language|small llm|distill|quantiz|low.rank|low.cost|gguf|lora\b|local (?:ai|llm)|sparse attention|token sav|inference optim|小模型|蒸馏|端侧|算子|量化|推理加速"),
    ("智能体", r"agent(?:s|ic)?\b|tool[ -](?:use|call)|function[ -]calling|computer.use|osworld|harness|智能体|工具调用"),
    ("研究方法", r"evaluat|bench|last.exam|interpretability|explainability|causal|hallucinat|replicat|reasoning|评测|基准|推理|研究成果|因果|幻觉|可解释"),
    ("开源模型", r"deepseek|qwen|kimi|higgs|meta.models|nemotron|instruct|mistral|gemma|llama|huggingface|开源|模型|大语言"),
]
TOPICS = [(t, re.compile(p, re.I)) for t, p in TOPICS]
QUESTIONS = {
    "视觉表征":"核对同一场景下的输入视角数、是否能看到未来帧，以及相机位姿误差与显存。",
    "自动科研":"看自动打分规则，再查作者有没有留出未参与优化的测试任务。",
    "长期记忆":"对比无记忆、旧记录与新证据冲突三种条件下的回答。",
    "智能体":"先核对允许的工具、调用预算和失败样本，再比较方案。",
    "世界模型":"检查模型在没见过的物体、环境或动作组合上是否仍有效。",
    "语音":"检查评测有没有覆盖背景噪声、停顿和语言切换。",
    "低算力":"先查设备要求、峰值内存与延迟，再选可在本机重做的部分。",
    "研究方法":"先看对照组与数据泄漏排查，再判断结论能否复现。",
    "开源模型":"查模型卡、授权和推理要求，再判断是否值得试用。",
}
SKIP = re.compile(r"exploit|hacking|cyber|jailbreak|malware|credential|uncensored|abliterat|nsfw|casino|cryptanalysis|bioweapon|phishing|unbound|cve-\d+|pentest|oblitera|heretic|色情|破解|入侵", re.I)


def text(s):
    return " ".join(html.unescape(s or "").split())


def is_vector_coding(title):
    return bool(re.search(r'\bvector[ -]quanti[sz]\w*|向量量化',title,re.I) and not re.search(r'weights?|on.device|inference|low.bit|低比特|权重量化',title,re.I))

def topic(title):
    if re.search(r'\b3d reconstruction\b|camera pose|三维重建',title,re.I):
        return '视觉表征' 
    # VQ for time series or vision is a representation method, not necessarily
    # weight quantization. Device memory usage is unrelated to conversational memory.
    if is_vector_coding(title):
        return '研究方法'
    if re.search(r'(?:GPU|CPU|system|peak|HBM|device|CUDA) memory\b|\bmemory (?:usage|footprint|consumption|efficient|bandwidth)\b',title,re.I):
        return '低算力'
    return next((t for t, p in TOPICS if p.search(title)), None)


def date_of(raw):
    try:
        dt = datetime.fromisoformat(raw.replace('Z','+00:00'))
    except ValueError:
        dt = parsedate_to_datetime(raw)
    if dt.tzinfo is None:
        return dt.date().isoformat() if len(raw)==10 else ""
    if dt > datetime.now(timezone.utc) + timedelta(minutes=10):
        return ""
    return dt.astimezone(timezone.utc).isoformat(timespec="seconds")


def records(spec, data):
    typ = spec['type']
    if typ in ('arxiv', 'rss'):
        root = ET.fromstring(data)
        if root.find('channel') is None:
            raise ValueError("未返回 RSS 内容")
        for item in root.findall('channel/item'):
            if typ == 'arxiv' and item.findtext('{*}announce_type') != 'new':
                continue
            title, url = text(item.findtext('title')), text(item.findtext('link'))
            title_topic = topic(title)
            authority = urlsplit(url).hostname
            if typ == 'arxiv':
                if not title_topic or authority != 'arxiv.org':
                    continue
                dt=item.findtext('pubDate')
                author=text(item.findtext('{*}creator')).split(',')[0][:48]
                yield title,url,dt,title_topic,'日期取 arXiv 分类公告，不代表论文首次提交。'+QUESTIONS[title_topic],author+' · 预印本公告'
            elif authority in ('www.qbitai.com','qbitai.com'):
                yield title,url,item.findtext('pubDate'),title_topic or spec['topic'],'中文媒体线索。回查发布团队或开源仓库，核实报道所述的效果与测试条件。',text(item.findtext('{*}creator'))[:48]
        return
    data = json.loads(data)
    if typ == "hn":
        data = data['hits']
    if not isinstance(data,list):
        raise ValueError("未返回预期的列表")
    if typ == 'hn':
        # Focus on prototypes and user feedback. Avoid headlines that merely share a keyword.
        def priority(row):
            title = row.get('title') or ''
            personal = title.lower().startswith(('show hn','ask hn'))
            github = 'github.com/' in (row.get('url') or '')
            prototype = bool(re.search(r'\b(?:memory|local|harness|benchmark|evaluation|low.cost|self.hosted)\b', title, re.I))
            return (prototype, personal or github, bool(row.get('num_comments')), row.get('created_at') or '')
        data = [r for r in data if isinstance(r,dict) and any(priority(r)[:2])]
        data.sort(key=priority,reverse=True)
    owners = set()
    for r in data:
        if not isinstance(r,dict):
            continue
        if typ=='papers':
            p=r.get('paper') or {}
            pid=p.get('id') or ''
            title=text(p.get('title') or r.get('title'))
            t=topic(title)
            if not t or not re.fullmatch(r'\d{4}\.\d{4,5}(?:v\d+)?',pid):
                continue
            stamp=p.get('publishedAt')
            if not stamp:
                continue
            # Many daily_papers records use midnight as a date-only placeholder.
            # The outer feed field may be offset by several hours; it describes a
            # different event, so never substitute it for paper.publishedAt.
            if re.fullmatch(r'\d{4}-\d\d-\d\dT00:00:00(?:\.0+)?(?:Z|\+00:00)',stamp):
                stamp=stamp[:10]
            extra = 'arXiv '+pid+' · HF 论文日期'
            repo = re.fullmatch(r'https?://github\.com/([\w.-]+/[\w.-]+)/?',p.get('githubRepo') or '')
            if repo:
                extra+=' · GitHub '+repo[1]
            yield title,'https://huggingface.co/papers/'+pid,stamp,t,'按 HF 论文日期，不是入榜时间。'+QUESTIONS[t],extra
        elif typ in ('models','datasets'):
            slug=r.get('id','')
            if not re.fullmatch(r'[\w.-]+/[\w.-]+',slug) or SKIP.search(slug) or r.get('private') or r.get('disabled'):
                continue
            owner = slug.split('/')[0].lower()
            if owner in owners:
                continue
            if typ=='models':
                t = topic(slug+' '+(r.get('pipeline_tag') or ''))
                if not t and owner not in ('google','apple','mistralai','facebook','deepseek-ai','meta-models','nvidia','moonshotai','qwen','bosonai','thinkingmachines'):
                    continue
                t = t or '开源模型'
                note='仓库创建日与正式发布日可能不同。'+QUESTIONS[t]
                yield slug, 'https://huggingface.co/'+slug, r.get('createdAt'),t,note, ('建库 · '+(r.get('pipeline_tag') or '查看模型卡'))
            else:
                t=topic(slug.split('/')[1])
                if not t or t == '开源模型':
                    continue
                gate=' · 需申请访问' if r.get('gated') else ''
                yield slug,'https://huggingface.co/datasets/'+slug, r.get('lastModified'), t,'查看数据卡和使用许可，抽样记录困难案例，避免把近期更新误作首次发布。','仓库更新'+gate
            owners.add(owner)
        elif typ=='hn':
            title=text(r.get('title'))
            ident=str(r.get('objectID') or '')
            t=topic(title)
            if not t or not ident.isdigit() or not re.search(r'\bagent(?:s|ic)?\b',title,re.I):
                continue
            extra='发帖时点 · '+str(r.get('num_comments') or 0)+' 条评论（采集时）'
            repo=re.fullmatch(r'https://github\.com/([a-zA-Z0-9_.-]+/[a-zA-Z0-9_.-]+)/?(?:[?#].*)?',r.get('url') or '')
            if repo and not set(repo[1].split('/')) & {'.','..'}:
                extra+=' · GitHub '+repo[1]
            yield title,'https://news.ycombinator.com/item?id='+ident,r.get('created_at'),t,'社区线索。先查原型和评论中的失败反馈，发帖热度不能证明用户愿意付费。',extra
        else:
            raise ValueError("未知来源类型")


def one(spec, fetch):
    src=spec['source']
    status=dict(source=src,url=spec['url'],count=0,error='')
    try:
        data=fetch(spec['endpoint'])
        candidates=[]
        seen=set()
        counts=Counter()
        for title,url,dt,t,note,extra in records(spec,data):
            if not title or not dt or not url.startswith('https://') or url in seen or SKIP.search(title):
                continue
            try:
                when=date_of(dt)
            except (ValueError,TypeError,OverflowError):
                continue
            if not when:
                continue
            if spec['type'] in ('models','datasets','papers') and when[:10] < (datetime.now(timezone.utc)-timedelta(days=45)).date().isoformat():
                continue
            seen.add(url)
            entry=dict(source=src,kind=spec['kind'],topic=t,title=title,url=url,date=when,note=note,extra=extra)
            candidates.append((counts[t],entry))
            counts[t]+=1
        # Round-robin by topic without losing the source's order within each topic.
        if spec['type'] in ('arxiv','papers','models','datasets'):
            candidates.sort(key=lambda pair:pair[0])
        out=[x for _,x in candidates[:int(spec.get('limit',8))]]
        status['count']=len(out)
        return out,status
    except Exception as exc:
        status['error']=text(str(exc))[:110] or type(exc).__name__
        return [],status


def collect(config,fetch):
    """Each source fails independently. A valid feed without topic matches is not an error."""
    items,statuses=[],[]
    with ThreadPoolExecutor(max_workers=4) as pool:
        for batch,status in pool.map(lambda spec:one(spec,fetch),config):
            items.extend(batch)
            statuses.append(status)
    return items,statuses

