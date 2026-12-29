"""Public tech sources and indirect X references. No account needed."""
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import urlsplit
from email.utils import parsedate_to_datetime
from datetime import datetime,timezone,timedelta
from xml.etree import ElementTree as ET
from html.parser import HTMLParser
from collections import Counter
import re,html

sources=[
 ('Latent Space','https://www.latent.space/feed','产业应用','行业访谈与新闻汇编，需回查原始发布。'),
 ('Sebastian Raschka','https://magazine.sebastianraschka.com/feed','低算力','从模型拆解找可在小机器上做的对照实验。'),
 ('雷峰网','https://www.leiphone.com/feed','产业应用','商业应用线索，核对客户侧证据及收费情况。'),
 ('开源中国','https://www.oschina.net/news/rss','工程落地','关注中文开源项目和实际使用限制。'),
 ('Simon Willison','https://simonwillison.net/atom/everything/','智能体','关注工具调用、数据工程和实际试用体验。'),
 ('Interconnects','https://www.interconnects.ai/feed','开源模型','研究评论的 X 引用。')]
names=set("aimeta aiatmeta meta pytorch karpathy mli65 boson_ai saranormous nopriorspod ylecun pushmeet matejbalog huggingface lewtun simonw GoogleDeepMind deepmind openai gdb sama anthropicai darioamodei claudeai rasbt artificialanlys EpochAIResearch natolambert vllm_project qwenlm alibaba_qwen deepseek_ai mistralai tinkerapi databricks nvidia _philschmid sundarpichai NVIDIAAIDev perplexity_ai github dwarkesh_sp".lower().split())
priority={'aiatmeta','mli65','boson_ai','karpathy','ylecun','matejbalog','pushmeet','pytorch'}

class XLinks(HTMLParser):
    """Collect actual links, not a quoted URL in a script or a redirect parameter."""
    def __init__(self):
        super().__init__()
        self.links=[]

    def handle_starttag(self,tag,attrs):
        if tag!='a':
            return
        addr=dict(attrs).get('href') or ''
        try:
            link=urlsplit(addr)
        except ValueError:
            return
        if link.scheme not in ('https','http') or link.netloc.lower() not in ('x.com','twitter.com','www.x.com','www.twitter.com'):
            return
        m=re.fullmatch(r'/([a-zA-Z0-9_]{1,20})/status/(\d{16,22})(?:/(?:photo|video)/\d+)?/?',link.path)
        if m and m[1].lower() in names:
            self.links.append((m[1],m[2]))

def choose_links(rows):
    """Round-robin by account, favour focus accounts, keeping multiple distinct posts."""
    by_account=Counter()
    links=[]
    seen=set()
    for d,href,title,content in sorted(rows,key=lambda row:row[0],reverse=True):
        parser=XLinks()
        parser.feed(content)
        parser.close()
        for handle,post in parser.links:
            who=handle.lower()
            if post in seen:
                continue
            seen.add(post)
            # A single busy account cannot dominate the sample. Prioritise
            # first and second posts from explicitly tracked accounts.
            tier=by_account[who] if who in priority else by_account[who]+1
            if tier>=4:
                continue
            by_account[who]+=1
            links.append((tier,d,href,title,handle,post))
    return sorted(links,key=lambda x:x[0])[:28]

def one(spec,fetch):
    source,url,topic,note=spec
    items=[]; status=[];err=''
    try:
        raw=fetch(url)
        if b'<!ENTITY' in raw.upper():raise ValueError('XML')
        root=ET.fromstring(raw)
        rows=root.findall('channel/item') or root.findall('{*}entry')
        if not rows:raise ValueError('格式有变')
        citations=[]
        for row in rows[:16]:
            title=' '.join((row.findtext('{*}title') or '').split())
            if not title or re.search('恶意|漏洞|攻击|药物|临床|malware|exploit|破解|phishing',title,re.I):continue
            link=row.find('{*}link')
            if link is None:continue
            href=(link.text or link.get('href') or '').strip()
            if not href.startswith('https://'):continue
            dt=row.findtext('{*}pubDate')
            try:
                d=parsedate_to_datetime(dt) if dt else datetime.fromisoformat((row.findtext('{*}published') or '').replace('Z','+00:00'))
            except (ValueError,TypeError,OverflowError):
                continue
            if not d.tzinfo or d>datetime.now(timezone.utc):continue
            if source in ('雷峰网','开源中国','Simon Willison') and not re.search(r'AI|智能体|大模型|算力|开源模型|推理|机器人|语音|LLM|Claude|agent|gemini|gpt|model|数据中心|开发者|端侧',title,re.I):continue
            if source!='Interconnects' and sum(r['kind']=='社区' for r in items)<5:
                items.append(dict(source=source,kind='社区',topic=topic,title=title,url=href,date=d.isoformat(),note=note))
            if source not in ('Latent Space','Sebastian Raschka','Interconnects') or datetime.now(timezone.utc)-d>timedelta(days=14):continue
            citations.append((d,href,title,row.findtext('{*}encoded') or ''))
        for _,d,href,title,handle,post in choose_links(citations):
            items.append(dict(source=source+' · X 引用',kind='X 线索',topic=topic,title='@'+handle+' · '+title,
                url='https://x.com/'+handle+'/status/'+post,date=d.isoformat(),ref=href,
                extra='引用文章日期 · 帖号末六位 '+post[-6:],
                note='账号名来自原帖链接路径，标题与时间来自引用文章。未核对原帖作者、内容、回复和发布时间。请回原帖查证。'))
    except Exception as e:err=str(e)[:90] or type(e).__name__
    for k in ['社区','X 线索']:
        if k=='社区' and source=='Interconnects':continue
        if k=='X 线索' and source not in ('Latent Space','Sebastian Raschka','Interconnects'):continue
        status.append(dict(source=source+(' · X 引用' if k=='X 线索' else ''),url=url,count=sum(x['kind']==k for x in items),error=err))
    return items,status
def collect(cfg,fetch):
    items,status=[],[]
    with ThreadPoolExecutor(4) as pool:
        for a,b in pool.map(lambda c:one(c,fetch),sources):
            items.extend(a);status.extend(b)
    return items,status
