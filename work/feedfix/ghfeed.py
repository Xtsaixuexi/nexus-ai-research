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
    # Only strip actual formatting tags. A plain-text PR title can include e.g. x < y > z.
    return ' '.join(html.unescape(re.sub(r'</?(?:em|span|b|strong|code|mark)\b[^>]*>', '', str(value or ''), flags=re.I)).split())[:250]

def parse_releases(raw, repo):
    """Pair tag, date and pre-release badge only inside the *same* release.

    A body may include another tag, a 'Read more' and the timestamp of a
    signed commit. None of these is the date when the release was published.
    """
    blocks=re.split(r'<section\b[^>]*\b(?:id|data-release-anchor)="release-[^"]+"[^>]*>',raw,flags=re.I)[1:]
    if not blocks:
        if re.search(r"(?:aren.t any releases|no releases|hasn.t published|Create a new release)",raw,re.I):
            return
        raise ValueError('版本页结构变化')
    tag_pattern=r'<a\b[^>]*\bhref="(/'+re.escape(repo)+r'/releases/tag/[^"#?]+)"[^>]*>(.*?)</a>'
    hits=[]
    for b in blocks:
        b=b.split('</section>',1)[0]
        stamp=re.search(r'released this\s*<relative-time\b[^>]*datetime="([^"]+)"',b,re.I)
        if not stamp:
            continue
        heading=b[:stamp.start()]
        tag=re.search(tag_pattern,heading,flags=re.S|re.I)
        if not tag:
            continue
        try:
            when=dt.datetime.fromisoformat(stamp[1].replace('Z','+00:00'))
        except ValueError:
            continue
        if not when.tzinfo:
            continue
        when=when.astimezone(dt.timezone.utc)
        badge='预发布' if re.search(r'>\s*Pre-release\s*<',heading,re.I) else '正式发布'
        hits.append((ROOT.rstrip('/')+html.unescape(tag[1]),when.isoformat(),clean(tag[2]) or tag[1].split('/')[-1],badge))
    if not hits:
        raise ValueError('未找到可定位发布时间的版本卡')
    yield from sorted(hits,key=lambda row:row[1],reverse=True)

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
        yield from parse_releases(raw,repo)
        return
    payload=embedded(raw)
    key='issuesIndexContentRoute' if kind=='议题' else 'repoPullsDashboardContentRoute'
    route=payload[key]
    # GitHub omits the results field when a repository has no open rows.
    if 'results' not in route and (route.get('openCount')==0 or ('pageInfo' in route and 'issueSearchType' in route)):
        return
    results=route['results']
    for obj in sorted(results,key=lambda z:z.get('issue',z).get('createdAt') or '',reverse=True):
        x = obj.get('issue',obj)
        if not x.get('permalink') or not x.get('createdAt'):
            continue
        if x.get('state') and x['state'].upper().split('_')[-1]!='OPEN':
            continue
        target='issues' if kind=='议题' else 'pull'
        if not re.fullmatch('/'+re.escape(repo)+'/'+target+r'/\d+',urlsplit(x['permalink']).path,re.I):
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
        # Use one timezone-aware ISO representation on all supported Python versions.
        try:
            when=dt.datetime.fromisoformat(date.replace('Z','+00:00'))
        except ValueError:
            continue
        if not when.tzinfo:
            continue
        note=NOTES[kind]
        if kind=='发布':
            note='GitHub 版本卡标为预发布，可能继续调整。' if actor=='预发布' else '按 GitHub 版本页的发布时间记录，部署前核对适用条件。'
        out[url]=dict(source='GitHub · '+repo,kind=kind,topic=r['topic'],title=title,url=url,
                      date=when.isoformat(),note=note,extra=clean(actor))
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
