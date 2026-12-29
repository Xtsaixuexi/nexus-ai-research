"""Offline interview queue. A feed item can suggest a review, never a new edge."""
from collections import defaultdict
from datetime import date
import re
from unicodedata import normalize
from urllib.parse import urlsplit, parse_qsl

SKIP = re.compile(r'\b(?:shorts?|clips?|teaser|trailer|highlights?|sneak peek|best of)\b'
                  r'|短片|剪辑|片段|预告|精华|精彩回顾', re.I)
DISCUSSION = re.compile(r'\b(?:interviews?|podcasts?|conversations?|fireside chat|panel discussion|'
                        r'in dialogue|Q\s*&\s*A|roundtable|debate|with Hannah Fry)\b'
                        r'|对话|专访|访谈|圆桌|问答|播客', re.I)
SHOWS = {'no priors', 'twiml', 'lex fridman', 'dwarkesh', 'cheeky pint',
         'futurology', 'david senra', 'latent space'}
ALIAS = {'dwarkesh patel': 'dwarkesh', 'dwarkesh podcast': 'dwarkesh',
         'inside anthropic': 'anthropic', 'lex fridman podcast': 'lex fridman'}


def show(source):
    name = source.split('·')[0].strip().casefold()
    return ALIAS.get(name, name)


def key(url):
    """Keep the episode identifier. Never identify an entire show as an episode."""
    if not url or re.search(r'[\x00-\x20\\<>"]', url):
        return None
    try:
        p = urlsplit(url)
        host = (p.hostname or '').removeprefix('www.')
        if p.scheme != 'https' or not host or p.username is not None or p.port not in (None, 443):
            return None
    except ValueError:
        return None
    path = p.path.rstrip('/')
    query = parse_qsl(p.query, keep_blank_values=True)
    if host in ('youtube.com', 'm.youtube.com', 'youtu.be'):
        if host == 'youtu.be':
            video = path[1:]
        elif path == '/watch':
            video = dict(query).get('v', '')
        elif path.startswith(('/embed/', '/live/')):
            video = path.split('/')[-1]
        else:
            return None
        return ('youtube', video) if re.fullmatch(r'[\w-]{11}', video) else None
    if host == 'podcasts.apple.com':
        episode = dict(query).get('i', '')
        return ('apple', episode) if episode.isdigit() else None
    if host == 'lexfridman.com':
        path = path.removesuffix('-transcript')
    query = tuple(sorted((k, v) for k, v in query if not k.lower().startswith('utm_')))
    if not query and path in ('', '/podcast', '/podcasts', '/episodes', '/podcast/twimlai', '/feed'):
        return None
    return host, path, query


def heading(s):
    return ' '.join(re.findall(r'[^\W_]+', normalize('NFKC', s).casefold()))


def day(s):
    try:
        return date.fromisoformat(s[:10])
    except (TypeError, ValueError):
        return None


def build(d, archive):
    """Find recent long-form leads relative to the saved snapshot, newest first."""
    now = day(d.get('stamp'))
    if not now:
        return []
    links, dates, archived = defaultdict(set), defaultdict(list), {}
    for e in archive.get('entries', ()):
        for url in (e.get('url'), e.get('alt')):
            ident = key(url)
            if ident:
                links[ident].add(e['id'])
        when = day(e.get('date'))
        archived[e['id']] = when
        if when and e.get('show'):
            dates[show(e['show'])].append(when)

    queue = []
    for x in d.get('items', ()):
        kind = x.get('kind')
        when = day(x.get('date'))
        if kind not in ('播客', '视频') or not when or not 0 <= (now - when).days < 90:
            continue
        title, source, extra = (str(x.get(k) or '').strip() for k in ('title', 'source', 'extra'))
        ident = key(x.get('url'))
        if not ident or not title or SKIP.search(title + ' ' + extra):
            continue
        minutes = re.search(r'(\d+)\s*分钟', extra)
        if minutes and int(minutes[1]) < 10:
            continue
        channel = show(source)
        matches = links.get(ident, set())
        match = next(iter(matches)) if len(matches) == 1 else ''
        if kind == '视频' and not match and channel not in SHOWS and not DISCUSSION.search(title):
            continue
        if kind == '视频' and not match and re.match(r'^(?:how to\b|tutorial\b|教程)', title, re.I):
            continue
        summary = (x.get('extract') or {}).get('summary', '') or ''
        if match and archived[match] and abs((when - archived[match]).days) > 3:
            # A second source can be a year-end retrospective quoting an old
            # interview. A citation is not proof this is the original episode.
            match = ''
            hint = '档案曾引用此链接，但日期相距较远，可能是回顾或重发，请核对原始节目。'
        elif match:
            hint = '单集链接与已有档案一致。'
        elif matches:
            hint = '多个档案共用此入口，单集身份待核。'
        elif channel and any(abs((when - t).days) <= 2 for t in dates[channel]):
            hint = '同栏目相近日期已有档案，可能是另一入口，请核对标题和原文。'
        else:
            hint = '候选节目，待核主持、嘉宾和是否有直接交流。'
        row = dict(title=title, source=source, date=when.isoformat(), url=x['url'], extra=extra,
                   summary=summary, kind=kind, match=match, hint=hint, alt='')
        queue.append((row, ident, channel, when))

    # Prefer an exact archival link, then an episode page over a raw enclosure.
    # Close titles alone cannot create a match. Collapse only substantial exact
    # titles across formats in the same show within two calendar days.
    queue.sort(key=lambda p: (not p[0]['match'], '直接音频' in p[0]['extra'],
                              not p[0]['summary'], -p[3].toordinal(), p[0]['url']))
    seen, grouped, by_title = set(), {}, defaultdict(list)
    result = []
    for row, ident, channel, when in queue:
        if ident in seen:
            continue
        seen.add(ident)
        prior = grouped.get(row['match']) if row['match'] else None
        title = heading(row['title'])
        long_title = len(title.split()) >= 6 or len(re.findall(r'[\u4e00-\u9fff]', title)) >= 12
        if prior is None and not row['match'] and channel and long_title:
            possible = [r for r, dt in by_title[channel, title]
                        if r['kind'] != row['kind'] and abs((dt - when).days) <= 2 and not r['alt']]
            if len(possible) == 1:
                prior = possible[0]
                prior['hint'] += ' 同栏目同题跨平台发布，第二入口待核。'
        if prior is not None:
            if not prior['alt']:
                prior['alt'] = row['url']
                if not prior['summary'] and row['summary']:
                    prior['summary'] = '第二入口简介摘录　' + row['summary']
            continue
        if row['match']:
            grouped[row['match']] = row
        by_title[channel, title].append((row, when))
        result.append(row)
    return sorted(result, key=lambda r: r['date'], reverse=True)
