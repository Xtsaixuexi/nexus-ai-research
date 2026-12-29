"""Public, unauthenticated, on-demand research news and YouTube feeds.

Only inspect public HTML, RSS, or Atom. The caller supplies a bounded HTTP
fetcher. No cookies, private APIs, login or relative-time guesses.
"""
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
import gzip
from html import unescape
import io
import re
from urllib.parse import urljoin, urlsplit
from xml.etree import ElementTree as ET

def _bytes(fetch, url):
    data = fetch(url)
    if data.startswith(b'\x1f\x8b'):
        with gzip.GzipFile(fileobj=io.BytesIO(data)) as gz:
            data = gz.read(6_000_001)
    if len(data) > 6_000_000:
        raise ValueError('正文过长')
    return data

def _plain(s):
    return ' '.join(unescape(re.sub('<[^>]+>', ' ', s)).split())

def _day(s):
    m = re.fullmatch(r'([A-Za-z]+) (\d+), (\d{4})', s)
    if m:
        month = 'JanFebMarAprMayJunJulAugSepOctNovDec'.find(m[1][:3])
        if month >= 0:
            return f'{m[3]}-{month // 3 + 1:02}-{int(m[2]):02}'
    return s

def _xml(raw, channel):
    if b'<!DOCTYPE' in raw or b'<!ENTITY' in raw:
        raise ValueError('非预期 XML 声明')
    root = ET.fromstring(raw)
    if channel:
        for node in root.findall('{*}entry'):
            vid = node.findtext('{*}videoId', '')
            if node.findtext('{*}channelId') != channel or not re.fullmatch('[a-zA-Z0-9_-]{11}',vid):
                continue
            title = ' '.join(node.findtext('{*}title', '').split())
            date = node.findtext('{*}published', '')
            link=node.find('{*}link')
            fmt='YouTube 短片' if link is not None and '/shorts/' in link.get('href','') else 'YouTube'
            yield title, 'https://www.youtube.com/watch?v='+vid, date, fmt
    else:
        for node in root.findall('./channel/item'):
            title = node.findtext('title', '')
            date = node.findtext('pubDate', '')
            if not title or not date:
                continue
            try:
                d = parsedate_to_datetime(date)
            except (ValueError, OverflowError, TypeError):
                continue
            yield _plain(title), node.findtext('link', '').strip(), d.isoformat(), 'RSS'

def _site(raw, fmt):
    s=raw.decode('utf-8','replace')
    if fmt=='boson':
        for slug, date, title in re.findall(r'<time id="d-([a-z\d-]+)" dateTime="(\d{4}-\d\d-\d\d)"[^>]*>[^<]+</time></p>(?:<h3>)?<(?:span|a)\b[^>]*>([^<]+)<',s):
            yield _plain(title), '/blog/'+slug, date, '官网日期'
    elif fmt=='anthropic':
        for part in re.split('<time(?: [^>]+)?>',s)[1:]:
            date=part.split('</time>',1)[0]
            a=re.search('<a [^>]*href="([^"]+)"[^>]*>(.*?)</a>',part[:24000],re.S)
            if a and len(date)<=23:
                yield _plain(a[2]), a[1], _day(date), '官网日期'
    elif fmt=='meta':
        for path,title,date in re.findall(r'<a [^>]*href="(https://ai.meta.com/blog/[^"]+)"[^>]*>([^<]+)</a></div><div[^>]*>([A-Za-z]+ \d+, \d{4})</div>',s):
            yield _plain(title), path, _day(date), '官网日期'

def _videos(c,fetch,workers):
    # An unavailable Atom feed should not convert a relative date into "today".
    # Only use the publishDate in the actual public video page, and verify author.
    html=_bytes(fetch,c['url']).decode('utf8','replace')
    ids = list(dict.fromkeys(re.findall(r'"(?:contentId|videoId)":"([0-9a-zA-Z_-]{11})"',html)))
    def read(vid):
        url='https://www.youtube.com/watch?v='+vid
        try:
            raw = _bytes(fetch,url).decode('utf8','replace')
            title = re.search(r'<title>(.*?) - YouTube</title>',raw,re.S)
            stamp = re.search(r'"publishDate":"([^"]+)"',raw)
            # Related videos can be on the same page. Only the primary
            # microformat or an explicitly matched videoDetails owns this title.
            owner=re.search(r'"externalChannelId":"([A-Za-z0-9_-]+)"',raw)
            if not owner:
                details=re.search(r'"videoDetails":\{"videoId":"'+re.escape(vid)+r'"(.*?)"channelId":"([A-Za-z0-9_-]+)"',raw,re.S)
                if details and len(details[1])<12000:
                    owner=details[2]
            else:
                owner=owner[1]
            if title and stamp and owner==c['channel']:
                return _plain(title[1]), url, stamp[1], 'YouTube · 频道页回退'
        except Exception:
            return None
    tasks=[workers.submit(read,v) for v in ids[:3]]
    for task in tasks:
        row=task.result()
        if row:
            yield row

def _source(c,fetch,workers):
    src,root=c['source'],c['url']
    channel=c.get('channel')
    data={}
    def add(rows):
        for title,href,stamp,fmt in rows:
            link=urljoin(root, href)
            if not title or not href or not link.startswith('https://') or not urlsplit(link).hostname:
                continue
            if channel:
                name=src.split(' · ')[0].casefold()
                if title.strip(' |｜-–—').casefold() in ('',name):
                    continue
            if re.search(r'cryptograph|cryptanal|ECDSA|cyber|malware|biorisk',title,re.I):
                continue
            try:
                dt=datetime.fromisoformat(stamp.replace('Z','+00:00'))
            except (TypeError,ValueError,AttributeError):
                continue
            if dt.tzinfo:
                dt=dt.astimezone(timezone.utc)
                if dt>datetime.now(timezone.utc):
                    continue
                date=dt.isoformat(timespec='seconds')
            else:
                date=dt.date().isoformat()
                if date>datetime.now().date().isoformat():
                    continue
            data[link]=dict(source=src, kind='视频' if channel else '博客', topic=c['topic'], title=title, url=link, date=date, note=c['why'], extra=fmt)
            if len(data)>=18:
                break
    error=''
    try:
        if channel:
            try:
                add(_xml(_bytes(fetch,c['feed']),channel))
            except Exception:
                pass
            if not data:
                add(_videos(c,fetch,workers))
        elif 'feed' in c:
            add(_xml(_bytes(fetch,c['feed']),None))
        else:
            add(_site(_bytes(fetch,root),c['format']))
        if not data:
            error='未解析到带发布日期的更新，可点原站核查'
    except Exception as ex:
        error=(type(ex).__name__+' '+str(ex))[:86]
    items=sorted(data.values(),key=lambda i:i['date'],reverse=True)[:5]
    return items,dict(source=src,url=root,count=len(items),error=error)

def collect(config, fetch):
    """Collect a recent sample per source; isolate network and parsing failures."""
    items,statuses=[],[]
    with ThreadPoolExecutor(max_workers=6) as videos, ThreadPoolExecutor(max_workers=7) as pool:
        jobs=[pool.submit(_source,c,fetch,videos) for c in config]
        for job in jobs:
            rows,s=job.result()
            items.extend(rows)
            statuses.append(s)
    return items,statuses
