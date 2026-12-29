"""Public GitHub source adapter. Reads only feeds and public HTML, never executes remote code."""
import concurrent.futures as futures
import datetime as dt
import html
import json
import re
import xml.etree.ElementTree as ET
from urllib.parse import urlencode, urlsplit

ROOT = 'https://github.com/'
VALID = re.compile(r'[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+')
STREAMS = {'提交':'commits.atom', '发布':'releases', '议题':'issues', 'PR':'pulls'}
NOTES = {
    '提交': '默认分支提交。核对改动文件与测试，合入代码不代表已发布。',
    '发布': '版本页记录，可能包括预发布版。升级前核对版本说明及兼容条件。',
    '议题': '公开议题，按创建时间展示。先找复现步骤和维护者回应，再判断是否普遍。',
    'PR': '公开变更提案，按创建时间展示。合并情况和测试结果以原始页面为准。'
}

def clean(value):
    return ' '.join(html.unescape(re.sub(r'<[^>]*>', '', str(value or ''))).split())[:250]

def embedded(raw):
    m = re.search(r'<script[^>]+data-target="react-app.embeddedData"[^>]*>(.*?)</script>',raw,re.S)
    if not m:
        raise ValueError('未找到公开列表')
    return json.loads(m[1])['payload']

def parse(content, repo, kind):
    if kind == '提交':
        root = ET.fromstring(content)
        if not root.tag.endswith('feed'):
            raise ValueError('订阅源无效')
        for e in root.findall('{*}entry'):
            yield (e.find('{*}link').get('href'), e.findtext('{*}updated'), e.findtext('{*}title'), e.findtext('{*}author/{*}name'))
        return
    raw = content.decode('utf-8', 'replace')
    if kind == '发布':
        pattern = r'<a[^>]*href="(/[^"/]+/[^"/]+/releases/tag/[^"]+)"[^>]*>(.*?)</a>.*?<relative-time[^>]*datetime="([^"]+)"'
        hits = re.findall(pattern, raw, flags=re.S)
        if not hits and not re.search(r"(?:aren.t any releases|no releases|hasn.t published|Create a new release)", raw, re.I):
            raise ValueError('版本页结构变化')
        for path,title,date in hits:
            if clean(title).lower() in ('read more','full changelog') or not date.endswith('Z'):
                continue
            yield (ROOT.rstrip('/')+html.unescape(path),date,title,'')
        return
    payload=embedded(raw)
    key='issuesIndexContentRoute' if kind=='议题' else 'repoPullsDashboardContentRoute'
    route=payload[key]
    # GitHub omits the results field when a repository has no open rows.
    if 'results' not in route and (route.get('openCount')==0 or ('pageInfo' in route and 'issueSearchType' in route)):
        return
    results=route['results']
    for obj in results:
        x = obj.get('issue',obj)
        if not x.get('permalink') or not x.get('createdAt'):
            continue
        author = x.get('author') or {}
        label = author.get('login') or author.get('displayLogin') or ''
        yield (x['permalink'],x['createdAt'],x['title'], label)

def short_error(e):
    if hasattr(e,'code'):
        return 'HTTP '+str(e.code)
    if isinstance(e,(KeyError,IndexError,ValueError,ET.ParseError)):
        return '无可读列表或格式有变'
    return '请求失败或超时'

def stream(r,kind,fetch):
    repo=r['repo']
    data=fetch(ROOT+repo+'/'+STREAMS[kind])
    out={}
    for url,date,title,actor in parse(data,repo,kind):
        title=clean(title)
        if not title or not date or not url or not url.lower().startswith((ROOT+repo+'/').lower()):
            continue
        if urlsplit(url).netloc!='github.com' or not re.match(r'^\d{4}-\d\d-\d\d',date):
            continue
        if url in out or re.match(r'^(?:chore\(deps|Bump .* from .* to |\[bot\]|\[CI\]|\[lint\])', title, re.I):
            continue
        if actor and ('[bot]' in actor or 'dependabot' in actor):
            continue
        out[url]=dict(source='GitHub · '+repo, kind=kind, topic=r['topic'], title=title, url=url,
                      date=date, note=NOTES[kind],extra=clean(actor))
        if len(out)>=(2 if kind in ('PR','议题') else 1):
            break
    return list(out.values())

def discover(fetch,topic,tag):
    start=(dt.datetime.now(dt.timezone.utc).date()-dt.timedelta(days=14)).isoformat()
    query=f'topic:{tag} created:>{start} stars:>10'
    url=ROOT+'search?'+urlencode(dict(q=query,type='repositories',s='stars',o='desc'))
    name='GitHub · 新仓发现 · '+tag
    items=[]
    err=''
    try:
        payload=embedded(fetch(url).decode('utf-8','replace'))
        data=payload.get('blackbirdSearchRoute',payload)
        for item in data['results']:
            x=item['repo']['repository']
            repo=x['owner_login']+'/'+x['name']
            if not VALID.fullmatch(repo) or item.get('archived') or item.get('mirror') or not x.get('updated_at'):
                continue
            title=clean(item.get('hl_trunc_description'))
            if re.search(r'uncensored|jailbreak|exploit|malware|破解|绕过|phishing', title, re.I):
                continue
            items.append(dict(source=name,kind='新仓',topic=topic,title=repo+(' · '+title[:115] if title else ''),
                url=ROOT+repo,date=x['updated_at'],extra='按仓库更新时间展示',
                note=f'GitHub 按 {tag} 标签、近 14 天创建、星标超过 10 检索。仅供发现，未核验能力与维护质量。'))
            if len(items)>=5:
                break
    except Exception as e:
        err=short_error(e)
    return items,dict(source=name,url=url,count=len(items),error=err)

def collect(repos,fetch):
    """Return JSON-ready (records, source results). fetch(url) returns bytes."""
    repos=[r for r in repos if VALID.fullmatch(r.get('repo','')) and not set(r['repo'].split('/')) & {'.','..'}]
    statuses=[]
    items={}
    with futures.ThreadPoolExecutor(max_workers=6) as pool:
        new=[pool.submit(discover,fetch,t,q) for t,q in [('开源模型','llm'),('智能体','ai-agents')]]
        jobs=[(r,{k:pool.submit(stream,r,k,fetch) for k in STREAMS}) for r in repos]
        for r,sub in jobs:
            errors=[]
            n=len(items)
            for kind,f in sub.items():
                try:
                    for x in f.result():
                        items[x['url']]=x
                except Exception as e:
                    errors.append(kind+' '+short_error(e))
            statuses.append(dict(source='GitHub · '+r['repo'],url=ROOT+r['repo'],count=len(items)-n,error='、'.join(errors)))
        for f in new:
            batch,status=f.result()
            n=len(items)
            for x in batch:
                items.setdefault(x['url'],x)
            status['count']=len(items)-n
            statuses.append(status)
    return sorted(items.values(),key=lambda x:x['date'][:19],reverse=True),statuses
