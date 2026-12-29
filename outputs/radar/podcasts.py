"""Manual RSS/Atom ingestion. Fetch only configured feeds, never audio or links.

Episode URLs identify updates across refreshes. Guest credits must have a
podcast:person guest role. Chapter cues come only from episode descriptions.
"""
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime
from html import unescape
import re
from urllib.parse import urlsplit, urljoin, parse_qsl, urlencode
from xml.etree import ElementTree as ET

UTC = timezone.utc
SKIP = re.compile(r'\b(?:trailer|teaser|highlights?|shorts?|clips?|sneak peek|best of)\b|预告|剪辑|片段|精华', re.I)


def plain(s):
    return ' '.join(unescape(re.sub(r'<[^>]*>', ' ', s)).split())


def link(s):
    try:
        u = urlsplit(s.strip())
        if (u.scheme != 'https' or not u.hostname or u.username is not None
                or re.search(r'[\x00-\x20\\<>"]', s)):
            return ''
        if 'utm_' in u.query.lower():
            params = [(k, v) for k, v in parse_qsl(u.query, keep_blank_values=True)
                      if not k.lower().startswith('utm_')]
            u = u._replace(query=urlencode(params))
        return u.geturl()
    except ValueError:
        return ''


def published(stamp):
    try:
        t = datetime.fromisoformat(stamp.replace('Z', '+00:00'))
    except ValueError:
        t = parsedate_to_datetime(stamp)
    if t.tzinfo is None:
        # RFC 2822 -0000 represents UTC with unknown originating timezone.
        if not stamp.endswith('-0000'):
            raise ValueError('节目发布时间缺少时区')
        t = t.replace(tzinfo=UTC)
    return t.astimezone(UTC)


def duration(s):
    if not s:
        return None
    if not re.fullmatch(r'\d{1,8}(?::[0-5]\d){0,2}', s):
        raise ValueError('时长格式无法确认')
    seconds = 0
    for part in s.split(':'):
        seconds = seconds * 60 + int(part)
    return seconds


def read_feed(raw):
    if len(raw) > 8_000_000 or b'\0' in raw or b'<!ENTITY' in raw or b'<!DOCTYPE' in raw:
        raise ValueError('无效或过大的订阅数据')
    root = ET.fromstring(raw)
    atom = root.tag.split('}')[-1] == 'feed'
    channel = root if atom else root.find('{*}channel')
    if channel is None:
        raise ValueError('无 RSS/Atom 频道')
    items = channel.findall('{*}entry' if atom else '{*}item')
    return channel, items, atom


def episode_url(entry, root, homepage, atom):
    if atom:
        primary = next((x.get('href', '') for x in entry.findall('{*}link')
                        if x.get('rel', 'alternate') == 'alternate'), '')
    else:
        primary = entry.findtext('link', '') or entry.findtext('{*}link', '')
    if primary:
        page = link(urljoin(root, primary.strip()))
        if page and page.rstrip('/') not in (homepage.rstrip('/'), root.rstrip('/')):
            return page, False
    # Some publishers only give a show homepage. Enclosures are direct
    # publisher-provided links. Never request the MP3 during collection.
    for x in entry.findall('{*}enclosure') + entry.findall('{*}link'):
        if x.tag.endswith('link') and x.get('rel') != 'enclosure':
            continue
        if x.get('type', '').startswith('audio/'):
            audio = link(x.get('url') or x.get('href', ''))
            if audio:
                return audio, True
    return '', False


def excerpt(entry):
    for key in ('description', 'summary', 'content', 'encoded'):
        el = entry.find('{*}' + key)
        if el is not None:
            s = ' '.join(el.itertext())[:32000]
            s = re.sub(r'https?://[^\s<]+', ' ', plain(s))
            s = re.sub(r'(?i)\b(?:watch the annotated episode on youtube|read the essay here)\s*:?', ' ', s)
            s = re.split(r'(?i)\b(?:check out our sponsors|sponsors?:|learn more about your ad choices)', s)[0]
            s = ' '.join(s.split()).strip(' 📺:–-')
            if s:
                return s
    return ''


def episode(entry, spec, homepage, atom, now):
    title = plain(entry.findtext('{*}title', ''))
    if not title or SKIP.search(title) or entry.findtext('{*}episodeType', '').strip().lower() == 'trailer':
        return
    if spec.get('mixed') and not re.search(
            r'\b(?:AI|AGI|LLMs?|OpenAI|Anthropic|DeepMind|NVIDIA|Meta|Claude|GPT|Gemini|GPU|compute|robotics?)\b'
            r'|intelligence|machine learning|deep learning|data centers?|Zuckerberg|Altman|LeCun|Hassabis|智能体|大模型|具身|推理|机器人|人工智能|算力|注意力|英伟达|深度学习|语言模型|世界模型|神经网络',
            title, re.I):
        return
    seconds = duration(entry.findtext('{*}duration', '').strip())
    if seconds is not None and seconds < 600:
        return
    date = published(entry.findtext('{*}published' if atom else '{*}pubDate', '').strip())
    if not timedelta() <= now - date < timedelta(days=90):
        return
    url, audio = episode_url(entry, spec['url'], homepage, atom)
    if not url:
        return
    via = ('Atom' if atom else 'RSS') + ' 节目简介'
    desc = excerpt(entry)
    hints = [via, '直接音频链接' if audio else '节目页']
    if seconds:
        hints.append(str(seconds // 60) + ' 分钟')
    guests = [plain(p.text) for p in entry.findall('{*}person')
              if p.get('role', '').casefold() == 'guest' and p.text]
    if guests:
        hints.append('标注嘉宾 ' + '、'.join(guests)[:110])
    stamps = re.findall(r'(?<![\d:])(?:\d{1,2}:[0-5]\d|\d{1,2}):[0-5]\d(?![\d:])', desc)
    # Only retain an increasing sequence beginning at the opening cue.
    cues, last = [], -1
    for s in stamps:
        position = duration(s)
        if not cues and position != 0:
            continue
        if position > last and (seconds is None or position < seconds):
            cues.append(s)
            last = position
        if len(cues) >= 6:
            break
    if len(cues) >= 2:
        hints.append('简介时间标记 ' + '、'.join(cues))
    row = dict(source=spec['source'], topic=spec.get('topic', '前沿访谈'), kind='播客',
               title=title[:420], date=date.isoformat(timespec='seconds'), url=url,
               note='日期取自单集发布字段。未试听音频，节目简介和时间标记仅供定位。', extra=' · '.join(hints))
    if desc:
        row['extract'] = dict(summary=desc[:350] + ('…' if len(desc)>350 else ''), authors=[],
                              url=spec['feed'], via=via, code=[])
    return row


def _source(spec, fetch, now):
    status = dict(source=spec['source'], url=spec['url'], count=0, error='')
    rows = {}
    try:
        channel, entries, atom = read_feed(fetch(spec['feed']))
        if not channel.findtext('{*}title', '').strip().casefold().startswith(spec.get('match', '').casefold()):
            raise ValueError('订阅频道名称不匹配')
        home = channel.findtext('link', '').strip()
        for entry in entries:
            try:
                r = episode(entry, spec, home, atom, now)
            except (ValueError, TypeError, OverflowError, IndexError):
                continue
            if r and r['date'] > rows.get(r['url'], {}).get('date', ''):
                rows[r['url']] = r
        if not rows:
            status['error'] = '近 90 天没有可核对的长节目，请查看节目页'
    except Exception as ex:
        status['error'] = (type(ex).__name__ + ' ' + str(ex))[:100]
    items = sorted(rows.values(), key=lambda r: r['date'], reverse=True)[:5]
    status['count'] = len(items)
    return items, status


def collect(specs, fetch):
    """Collect at most five recent episodes per feed in source order."""
    now = datetime.now(UTC)
    items, stats = [], []
    with ThreadPoolExecutor(max_workers=5) as pool:
        jobs = [pool.submit(_source, spec, fetch, now) for spec in specs]
        for job in jobs:
            rows, status = job.result()
            items.extend(rows)
            stats.append(status)
    return items, stats
