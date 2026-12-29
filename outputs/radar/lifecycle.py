"""Evidence from public GitHub conversations and release notes, with bounded polling.

API: collect(items, cases, fetch, previous) -> JSON-compatible dict.
Only an explicitly linked PR is evidence of a reference. A reference by itself
does not imply a merge, shipment, or successful adoption. All timestamps are UTC.
"""
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from html.parser import HTMLParser
import json
import re
from urllib.parse import urljoin

HOST = 'https://github.com/'
PAGE = re.compile(r'https://github[.]com/([A-Za-z0-9_-]+/[A-Za-z0-9._-]+)/(pull|issues)/([1-9]\d{0,9})')
RELEASE = re.compile(r'https://github[.]com/([A-Za-z0-9_-]+/[A-Za-z0-9._-]+)/releases/tag/[A-Za-z0-9_+.-]+')
JSON_BLOCK = re.compile(r'<script\b[^>]*data-target="react-app.embeddedData"[^>]*>(.*?)</script>',re.S)
MAX_CHECKS = 24
TRACK_SIZE = 8
TRACK_DAYS = 31
PROBE_SIZE = 2  # First looks do not imply a 31-day tracking commitment.
UTC = timezone.utc

def _stamp(d):
    return d.astimezone(UTC).isoformat(timespec='seconds').replace('+00:00','Z')

def _iso(s):
    if not isinstance(s,str) or 'T' not in s:
        return ''
    try:
        d=datetime.fromisoformat(s.replace('Z','+00:00'))
        if d.tzinfo is not None:
            return _stamp(d)
    except (ValueError,OverflowError):
        pass
    return ''

def _allowed(pattern,url):
    m=pattern.fullmatch(url) if isinstance(url,str) else None
    return m if m and not set(url.split('/')) & {'.','..'} else None

class _Evidence(HTMLParser):
    """Collect links strictly in opening-comment or release-body markup."""
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.refs=[]
        self.level=0
        self.done=False
        self.page=''
        self.date=''
        self.release=False
    def handle_starttag(self, tag, attrs):
        v=dict(attrs)
        if tag=='meta' and v.get('property')=='og:url':
            self.page=urljoin(HOST,v.get('content',''))
        if tag=='relative-time' and self.release and not self.date and not self.level:
            self.date=_iso(v.get('datetime'))
        if self.done:return
        if self.level:
            if tag=='div':self.level+=1
            if tag=='a':
                u=urljoin(HOST,v.get('href') or '').split('#')[0]
                if _allowed(PAGE,u) and u not in self.refs:self.refs.append(u)
        elif tag=='div':
            css=set((v.get('class') or '').split())
            if ('markdown-body' in css and
                ((self.release and v.get('data-test-selector')=='body-content') or
                 (not self.release and 'js-comment-body' in css))):
                self.level=1
    def handle_endtag(self,tag):
        if tag=='div' and self.level:
            self.level-=1
            if not self.level:self.done=True

def parse_release(url, raw):
    """A release is a candidate only if its actual notes link the pull request."""
    p=_Evidence()
    p.release=True
    p.feed(raw.decode('utf-8','replace'))
    if not _allowed(RELEASE,url) or p.page.lower()!=url.lower() or not p.date or not p.done:
        raise ValueError('发布页未核实')
    return {'url':url,'date':p.date,'pulls':[u for u in p.refs if '/pull/' in u]}

def _rel(row,url,kind):
    if url not in row['refs']:
        row['refs'].append(url)
        row['relations'].append({'url':url,'type':kind})

def parse(url, raw):
    m=_allowed(PAGE,url)
    if not m:raise ValueError('非预期链接')
    repo,kind,num=m.groups()
    s=raw.decode('utf-8','replace')
    block=JSON_BLOCK.search(s)
    if not block:raise ValueError('无可读记录')
    payload=json.loads(block[1])['payload']
    if kind=='pull':
        route=payload['pullRequestsLayoutRoute']
        subject=route['pullRequest']
        origin=route['repository']
        if (origin['ownerLogin']+'/'+origin['name']).lower()!=repo.lower():
            raise ValueError('仓库不符')
    else:
        subject=payload['issueViewerRoute']['data']['repository']['issue']
        if subject['url'].lower()!=url.lower():
            raise ValueError('议题不符')
    if str(subject['number'])!=num:raise ValueError('编号不符')
    state=subject['state'].lower()
    draft=kind=='pull' and state=='draft'
    if draft:state='open'
    if state not in ('open','merged','closed') or (state=='merged' and kind!='pull'):
        raise ValueError('未知状态')
    row=dict(url=url,repo=repo,number=int(num),kind='PR' if kind=='pull' else '议题',
             author=(subject.get('author') or {}).get('login') or '',
             state=state,draft=draft,title=' '.join(subject['title'].split())[:400],
             created=_iso(subject.get('createdTime') or subject.get('createdAt')),
             updated=_iso(subject.get('updatedTime') or subject.get('updatedAt')),
             closed=_iso(subject.get('closedTime') or subject.get('closedAt')),
             merged=_iso(subject.get('mergedTime')),commit='',refs=[],relations=[])
    if not row['created'] or not row['title'] or (state=='merged' and not row['merged']):
        raise ValueError('缺少时间或标题')
    if kind=='pull':
        sha=subject.get('mergeCommitSha')
        if state=='merged' and sha and re.fullmatch(r'[a-f0-9]{40,64}',sha):
            row['commit']=HOST+repo+'/commit/'+sha
            _rel(row,row['commit'],'merge_commit')
        p=_Evidence()
        p.feed(s)
        for u in p.refs:
            if u.lower()!=url.lower() and len(row['refs'])<12:_rel(row,u,'mentions')
    else:
        for k in ('linkedPullRequests','closedByPullRequestsReferences'):
            for child in (subject.get(k) or {}).get('nodes') or []:
                if child and _allowed(PAGE,child.get('url')) and '/pull/' in child['url']:
                    _rel(row,child['url'],'linked')
    return row

def _message(exc):
    if isinstance(getattr(exc,'code',None),int):return 'HTTP '+str(exc.code)
    if isinstance(exc,(TimeoutError,ConnectionError,OSError)):return '网络暂不可用'
    return '页面状态或日期无法核实'

def _read(url, old, fetch):
    prior=old.get(url,{})
    try:
        rec=parse(url,fetch(url))
        now=_stamp(datetime.now(UTC))
        before=prior.get('state','unknown')
        changed=before!='unknown' and before!=rec['state']
        hist=list(prior.get('history',[]))
        if changed or not hist:
            hist.append(dict(at=now,state=rec['state']))
        rec.update(attempted=now,checked=now,error='',fresh=True,
                   change=(before+'→'+rec['state']) if changed else '',
                   first=prior.get('first') or now,history=hist[-32:])
        if rec['state']=='merged' and _allowed(RELEASE,prior.get('release')):
            rec.update(release=prior['release'],released=prior['released'])
            _rel(rec,rec['release'],'release_note')
        return rec
    except Exception as exc:
        m=PAGE.fullmatch(url)
        rec=prior or dict(url=url,repo=m[1],number=int(m[3]),kind='PR' if m[2]=='pull' else '议题',
                          state='unknown',title='',created='',checked='',refs=[],relations=[],history=[])
        return dict(rec,attempted=_stamp(datetime.now(UTC)),error=_message(exc),fresh=False,change='')

def _unique(links):
    return list(dict.fromkeys(links))

def _select(rows, kind, old, slots, ignore):
    """Rotate different repositories, prioritising unseen proposals over PR churn."""
    order=[]
    for r in rows:
        u=r.get('url','')
        m=_allowed(PAGE,u)
        if m and m[2]==kind and u not in ignore and u not in order and not old.get(u,{}).get('trackUntil'):
            order.append(u)
    order.sort(key=lambda u:old.get(u,{}).get('attempted',''))
    pref,other,seen=[],[],set()
    for u in order:
        repo=PAGE.fullmatch(u)[1]
        (other if repo in seen else pref).append(u)
        seen.add(repo)
    return (pref+other)[:max(0,slots)]

def collect(items, cases, fetch, previous=None):
    """At most 24 URL selections per run and 4 workers. Keep previous successes."""
    old={r['url']:r for r in (previous or {}).get('records',[]) if _allowed(PAGE,r.get('url'))}
    links=_unique(u for c in cases for _,u in c.get('links',[]))
    fixed=[u for u in links if _allowed(PAGE,u)]
    tags=[u for u in links if _allowed(RELEASE,u)][:1]
    # Keep an active PR through the first check at or past its deadline,
    # even if it no longer appears in the open-PR listing.
    # Leave space for independent PR checks, an issue and an explicit link.
    # The existing 11 case links and all 8 active watches still fit with a tag.
    pinned=fixed[:MAX_CHECKS-TRACK_SIZE-len(tags)-PROBE_SIZE-2]
    retained=[u for u,r in old.items() if r.get('tracked') and r['state'] in ('open','closed') and '/pull/' in u and u not in pinned]
    retained=retained[:TRACK_SIZE]
    fresh=_select(items,'pull',old,TRACK_SIZE-len(retained),set(pinned+retained))
    selected=pinned+retained+fresh
    room=MAX_CHECKS-len(selected)-len(tags)
    probes=_select(items,'pull',old,min(PROBE_SIZE,max(0,room-1)),set(selected))
    selected+=probes
    issue_slots=min(2,max(0,MAX_CHECKS-len(selected)-len(tags)-1))
    selected+=_select(items,'issues',old,issue_slots,set(selected))
    records={}
    with ThreadPoolExecutor(max_workers=4) as pool:
        def batch(urls):
            for row in pool.map(lambda u:_read(u,old,fetch),urls):
                records[row['url']]=row
        batch(selected)
        # Prefer a new target of a changed issue to a repeatedly checked old
        # link. Retain links from rotated-out issues until the next recheck.
        priority={}
        for r in {**old,**records}.values():
            if r.get('kind')!='议题':continue
            for edge in r.get('relations',[]):
                u=edge.get('url')
                if edge.get('type')!='linked' or not _allowed(PAGE,u) or u in records:continue
                added=r.get('fresh') and r['url'] in records and u not in old.get(r['url'],{}).get('refs',[])
                rank=(not (added and r.get('change')), bool(old.get(u,{}).get('checked')),
                      not added, old.get(u,{}).get('attempted',''))
                priority[u]=min(rank,priority.get(u,rank))
        linked=sorted(priority,key=priority.get)
        room=MAX_CHECKS-len(records)-len(tags)
        if room>int(bool(linked)):
            tags+=_unique(r['url'] for r in items if _allowed(RELEASE,r.get('url')) and r['url'] not in tags
                         and any(p['state']=='merged' and r['url'].startswith(HOST+p['repo']+'/') for p in records.values()))[:1]
        batch(linked[:max(0,MAX_CHECKS-len(tags)-len(records))])
        reports=[]
        for tag in tags:
            try:
                release=parse_release(tag,fetch(tag))
                count=0
                for u in release['pulls']:
                    p=records.get(u)
                    if not p or not p['fresh'] or p['state']!='merged' or release['date']<p['merged']:continue
                    if not tag.startswith(HOST+p['repo']+'/'):continue
                    count+=1
                    _rel(p,tag,'release_note')
                    if not p.get('released') or p['released']>release['date']:
                        p.update(release=tag,released=release['date'])
                reports.append(dict(url=tag,date=release['date'],matches=count,error=''))
            except Exception as e:
                reports.append(dict(url=tag,date='',matches=0,error=_message(e)))
    for url,r in records.items():
        r.update(pinned=url in pinned,tracked=False)
        r['probe']=url in probes
        # Closed but unmerged requests can reopen during the prediction window.
        if (url in retained and r['state'] in ('open','closed')) or (url in fresh and r['fresh'] and r['state']=='open'):
            deadline=old[url]['trackUntil'] if url in retained else _stamp(datetime.fromisoformat(r['checked'].replace('Z','+00:00'))+timedelta(days=TRACK_DAYS))
            r.update(trackUntil=deadline,tracked=(not r['fresh'] or r['checked']<deadline))
        elif old.get(url,{}).get('trackUntil'):
            r.update(trackUntil=old[url]['trackUntil'])
    cache=list(records.values())
    for u,r in sorted(old.items(),key=lambda p:p[1].get('attempted',''),reverse=True):
        if u not in records and r.get('checked') and len(cache)<192:
            cache.append(dict(r,change='',fresh=False,tracked=False,pinned=False,probe=False))
    return dict(records=cache,releases=reports,stamp=_stamp(datetime.now(UTC)),
                attempted=len(records)+len(reports),verified=sum(r['fresh'] for r in records.values()),
                errors=sum(bool(x.get('error')) for x in list(records.values())+reports))

