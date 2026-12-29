"""Enrich existing links from their configured feed only. No article requests.
All inputs are untrusted data. We parse static metadata and never execute scripts.
"""
from collections import Counter
import gzip
import html
import io
import json
import re
from urllib.parse import urljoin
from xml.etree import ElementTree as ET


# Explicit allowlist. Snapshot contents cannot change fetch targets.
SOURCES = {
    'arXiv · cs.AI': ('论文', 'arxiv', 'https://rss.arxiv.org/rss/cs.AI'),
    'arXiv · cs.CL': ('论文', 'arxiv', 'https://rss.arxiv.org/rss/cs.CL'),
    'Hugging Face · 每日论文': ('论文', 'papers', 'https://huggingface.co/api/daily_papers'),
    'Hacker News · Agent': ('社区', 'hn', 'https://hn.algolia.com/api/v1/search_by_date?tags=story&query=agent&hitsPerPage=100'),
    '量子位 · 中文科技报道': ('社区', 'rss', 'https://www.qbitai.com/feed'),
    '李沐 · YouTube': ('视频', 'youtube', 'https://www.youtube.com/feeds/videos.xml?channel_id=UC8WCW6C3BWLKSZ5cMzD8Gyw'),
    'AI at Meta · YouTube': ('视频', 'youtube', 'https://www.youtube.com/feeds/videos.xml?channel_id=UC5qxlwEKM7-5YZudb24l0bg'),
    'No Priors · YouTube': ('视频', 'youtube', 'https://www.youtube.com/feeds/videos.xml?channel_id=UCSI7h9hydQ40K5MJHnCrQvw'),
    'Google DeepMind · YouTube': ('视频', 'youtube', 'https://www.youtube.com/feeds/videos.xml?channel_id=UCP7jMXSY2xbc3KCAE0MHQ-A'),
    'Dwarkesh Patel · YouTube': ('视频', 'youtube', 'https://www.youtube.com/feeds/videos.xml?channel_id=UCXl4i9dYBrFOabk0xGmbkRA'),
    'PyTorch · YouTube': ('视频', 'youtube', 'https://www.youtube.com/feeds/videos.xml?channel_id=UCWXI5YeOsh03QvJ59PMaXFw'),
    'Andrej Karpathy · YouTube': ('视频', 'youtube', 'https://www.youtube.com/feeds/videos.xml?channel_id=UCXUPKJO5MZQN11PqgIvyuvQ'),
    'OpenAI · YouTube': ('视频', 'youtube', 'https://www.youtube.com/feeds/videos.xml?channel_id=UCXZCJLdBC09xxGZ6gcdrc6A'),
    'Anthropic · YouTube': ('视频', 'youtube', 'https://www.youtube.com/feeds/videos.xml?channel_id=UCrDwWp7EBBv4NwvScIpBDOA'),
    'Boson AI · 研究博客': ('博客', 'boson', 'https://www.boson.ai/blog'),
    'OpenAI · 官方动态': ('博客', 'rss', 'https://openai.com/news/rss.xml'),
    'DeepMind · 研究博客': ('博客', 'rss', 'https://deepmind.google/blog/rss.xml'),
    'Anthropic · 研究': ('博客', 'anthropic', 'https://www.anthropic.com/research'),
    'Anthropic · 工程': ('博客', 'anthropic', 'https://www.anthropic.com/engineering'),
    'Hugging Face · 博客': ('博客', 'rss', 'https://huggingface.co/blog/feed.xml'),
    'PyTorch · 技术博客': ('博客', 'rss', 'https://pytorch.org/blog/feed/'),
    'Google Research · 研究': ('博客', 'rss', 'https://research.google/blog/rss/'),
    'Dwarkesh · 文字稿': ('博客', 'rss', 'https://www.dwarkesh.com/feed'),
    'Meta · 工程': ('博客', 'rss', 'https://engineering.fb.com/feed/'),
    'Meta · 产品动态': ('博客', 'rss', 'https://about.fb.com/news/feed/'),
    'NVIDIA · 官方博客': ('博客', 'rss', 'https://blogs.nvidia.com/feed/'),
    'Berkeley AI Research': ('博客', 'rss', 'https://bair.berkeley.edu/blog/feed.xml'),
    'Lilian Weng · 研究笔记': ('博客', 'rss', 'https://lilianweng.github.io/index.xml'),
    'Interconnects · 研究评论': ('博客', 'rss', 'https://www.interconnects.ai/feed'),
    'Latent Space': ('社区', 'rss', 'https://www.latent.space/feed'),
    'Sebastian Raschka': ('社区', 'rss', 'https://magazine.sebastianraschka.com/feed'),
    '雷峰网': ('社区', 'rss', 'https://www.leiphone.com/feed'),
    '开源中国': ('社区', 'rss', 'https://www.oschina.net/news/rss'),
    'Simon Willison': ('社区', 'atom', 'https://simonwillison.net/atom/everything/'),
}
VIA = {'arxiv':'arXiv RSS', 'papers':'Hugging Face Daily Papers',
       'rss':'RSS', 'atom':'Atom', 'youtube':'YouTube Atom',
       'hn':'Hacker News · Algolia', 'boson':'Boson AI · 官网摘要',
       'anthropic':'Anthropic · 官网摘要'}
LIMIT = 6_000_000
# Conservative scope for the public demo. The original item is left intact.
OMIT = re.compile(
    r'crypt(?:ograph|anal)|\b(?:ECDSA|RSA|ECDH|CVE|malware|pentest|exploit|'
    r'jailbreak|phishing|NSFW|ransomware|bioweapon|viruses?|pathogen|'
    r'biosecurity|biology|flashprove|nudity|porn|suicide|offensive security)\b|'
    r'ignore (?:all |the )?(?:previous|prior) instructions|恶意软件|色情|黑客攻击|破解|病毒|病原体', re.I)
GH = re.compile(r'https://github\.com/([a-z0-9][a-z0-9-]{0,38})/([a-z0-9_.-]{1,100})/?', re.I)


def plain(text):
    if not isinstance(text, str):
        return ''
    text = html.unescape(text[:48_000])
    text = re.sub(r'<(script|style|svg)\b[^>]*>.*?</\1\s*>', ' ', text, flags=re.I | re.S)
    text = re.sub(r'<[/!]?[a-zA-Z][^>]{0,4096}>', ' ', text)
    return ' '.join(re.sub(r'[\x00-\x08\x0b-\x1f\u200b-\u200f\u202a-\u202e\ufeff]', '', text).split())


def excerpt(text, title, paper=False):
    """One bounded excerpt in the source language, with a visible cut mark."""
    if not text or text.casefold() == title.casefold():
        return ''
    text = re.sub(r'\\(?:textbf|emph|textit|texttt)\{([^{}]*)\}', r'\1', text).replace(r'\_', '_')
    parts = re.split(r'(?<!\b[A-Z]\.)(?<!\bMr\.)(?<!\bDr\.)(?<!\bMs\.)(?<=[.!?])\s+|(?<=[。！？])', text)
    if paper:
        # Prefer the authors' description of their contribution to boilerplate.
        parts.sort(key=lambda s: not re.match(
            r'(?:in this (?:work|paper|study),? |here,? )?(?:we |this (?:work|paper|study) )'
            r'(?:present|propos|introduc|develop|investigat|stud|evaluat|show|find|report|test|design|demonstrat|analy)', s, re.I))
    for part in parts:
        part = part.strip()
        if not part or part.casefold() == title.casefold():
            continue
        if re.match(r'(?:https?://|www\.|read more|subscribe|follow |sign up|click |sponsored |listen |watch |【广告】)', part, re.I):
            continue
        part = re.split(r'https?://|www\.|[\w.+-]+@[\w.-]+\.\w+|<|>', part, 1)[0].strip()
        cjk = bool(re.search(r'[\u3040-\u9fff]', part))
        if (len(part) < 8 if cjk else len(part.split()) < 5):
            continue
        cap = 60 if cjk else 185
        short = ' '.join(part.split()[:18])
        if len(short) > cap:
            short = short[:cap - 1]
            if not cjk:
                short = short.rsplit(' ', 1)[0]
        if short != part:
            short = short[:cap-1].rstrip(' ,、，;；:：-') + '…'
        return short
    return ''


def repo(url):
    if not isinstance(url, str):
        return ''
    m = GH.fullmatch(url)
    if not m or not m[2].strip('-.') or m[1].casefold() in ('orgs','topics','users','collections','marketplace'):
        return ''
    return 'https://github.com/' + m[1] + '/' + m[2]


def authors_of(names):
    out = []
    for s in names:
        name = plain(s)
        if not name or len(name) > 80 or re.search(r'[@<>{}/\\]|https?:', name, re.I):
            continue
        if name not in out:
            out.append(name)
        if len(out) >= 12:
            break
    return out


def abstracts(text):
    # A mention of someone's baseline does not establish a code release.
    for address in re.findall(
            r'\b(?:our code|code|project page|implementation|代码|开源代码|项目地址)(?: is| can be found| available| released| at| on|[:：\s]){1,15}'
            r'(https://github\.com/[a-z0-9-]+/[a-z0-9_.-]+/?)(?=$|[\s),;。])', text, re.I):
        url = repo(address.rstrip('.'))
        if url:
            return url
    return ''


def xml_rows(raw, fmt, url):
    if re.search(br'<!DOCTYPE|<!ENTITY|\x00', raw, re.I):
        raise ValueError('invalid XML')
    root = ET.fromstring(raw)
    if fmt == 'youtube':
        channel = url.split('channel_id=')[1]
        for n in root.findall('{*}entry'):
            video = n.findtext('{*}videoId', '')
            if n.findtext('{*}channelId') != channel or not re.fullmatch(r'[\w-]{11}', video, re.ASCII):
                continue
            link = 'https://www.youtube.com/watch?v=' + video
            body = n.findtext('{*}group/{*}description', '')
            yield link, n.findtext('{*}title'), body, [], abstracts(body)
    elif fmt == 'atom':
        for n in root.findall('{*}entry'):
            link = next((x.get('href') for x in n.findall('{*}link') if x.get('rel','alternate') == 'alternate'), '')
            yield link, n.findtext('{*}title'), n.findtext('{*}summary'), [], ''
    else:
        if root.find('channel') is None:
            raise ValueError('missing RSS channel')
        for n in root.findall('channel/item'):
            link, title = n.findtext('link','').strip(), n.findtext('title')
            body, names, code = n.findtext('description',''), [], ''
            if fmt == 'arxiv':
                if n.findtext('{*}announce_type') != 'new':
                    continue
                # Fail closed if the abstract advertises a different arXiv ID.
                header = re.match(r'^\s*arXiv:([\d.]+)(?:v\d+)?\s', body, re.I)
                if header and link.rstrip('/').split('/')[-1] != header[1]:
                    continue
                body = re.split(r'\bAbstract:\s*', body, 1, flags=re.I)[-1]
                names = n.findtext('{*}creator', '').split(',')
                code = abstracts(body)
            else:
                by = n.findtext('{*}creator') or n.findtext('author')
                if by:
                    names = [by]
                if not plain(body):
                    body = n.findtext('{*}encoded', '')
                # A category is not a summary.
                if plain(body) in [plain(x.text) for x in n.findall('category')]:
                    body = ''
            yield link, title, body, names, code


def paper_rows(raw, conflicts):
    rows = json.loads(raw)
    if not isinstance(rows, list):
        raise ValueError('invalid paper list')
    papers = [r['paper'] for r in rows if isinstance(r, dict) and isinstance(r.get('paper'), dict)]
    # Withhold a repository if its name matches a *different* paper's title
    # stem in this batch. The feed field can be contributed independently.
    def stem(s):
        return re.sub(r'[^a-z0-9]', '', plain(s).casefold().split(':',1)[0])
    stems = {stem(p.get('title')) for p in papers}
    for p in papers:
        pid, title = p.get('id'), p.get('title')
        if not isinstance(pid, str) or not re.fullmatch(r'\d{4}\.\d{4,5}(?:v\d+)?', pid):
            continue
        people = p.get('authors')
        names = [x.get('name') for x in people if isinstance(x, dict) and not x.get('hidden')] if isinstance(people, list) else []
        link = 'https://huggingface.co/papers/' + pid
        code = repo(p.get('githubRepo'))
        slug = stem(code.split('/')[-1])
        if len(slug) >= 5 and slug in stems and stem(title) != slug:
            conflicts.add(link)
            code = ''
        yield link, title, p.get('summary'), names, code


def cards(raw, fmt, url):
    """Read only literal JSON fragments in public index pages, never run JS."""
    source = raw.decode('utf-8', 'replace')
    chunks = []
    for m in re.finditer(r'self\.__next_f\.push\(', source):
        try:
            row = json.JSONDecoder().raw_decode(source, m.end())[0]
        except (ValueError, RecursionError):
            continue
        if isinstance(row, list) and len(row) == 2 and row[0] == 1 and isinstance(row[1], str):
            chunks.append(row[1])
    for line in ''.join(chunks).splitlines():
        try:
            stack = [json.loads(line.partition(':')[2])]
        except (ValueError, RecursionError):
            continue
        while stack:
            d = stack.pop()
            if isinstance(d, list):
                stack.extend(d)
            if not isinstance(d, dict):
                continue
            stack.extend(d.values())
            if fmt == 'boson':
                slug, folder, body = d.get('slug'), 'blog', d.get('preview')
            else:
                slug = d['slug'].get('current') if isinstance(d.get('slug'),dict) else None
                folder, body = d.get('articleType'), d.get('summary')
            if (not isinstance(slug,str) or not re.fullmatch('[a-z0-9-]+', slug)
                    or folder not in ('blog', 'research', 'engineering') or not body):
                continue
            yield urljoin(url, '/' + folder + '/' + slug), d.get('title'), body, [], ''


def records(raw, fmt, url, conflicts):
    if len(raw) > LIMIT:
        raise ValueError('large feed')
    if raw[:2] == b'\x1f\x8b':
        with gzip.GzipFile(fileobj=io.BytesIO(raw)) as z:
            raw = z.read(LIMIT + 1)
        if len(raw) > LIMIT:
            raise ValueError('large gzip')
    if fmt == 'papers':
        yield from paper_rows(raw, conflicts)
    elif fmt == 'hn':
        for row in json.loads(raw)['hits']:
            if isinstance(row, dict) and str(row.get('objectID','')).isdigit():
                link = 'https://news.ycombinator.com/item?id=' + str(row['objectID'])
                yield link, row.get('title'), row.get('story_text'), [], repo(row.get('url'))
    elif fmt in ('anthropic', 'boson'):
        yield from cards(raw, fmt, url)
    else:
        yield from xml_rows(raw, fmt, url)


def enrich(snap, fetch):
    """Add provenance to exact source/kind/URL/title matches, respecting prior extracts."""
    targets = {}
    for item in snap.get('items', []):
        source = item.get('source')
        if source not in SOURCES or item.get('extract') or item.get('kind') != SOURCES[source][0]:
            continue
        url, title = item.get('url'), plain(item.get('title'))
        if not title or not isinstance(url, str) or not url.startswith('https://') or OMIT.search(title):
            continue
        targets.setdefault(source, {})[(url, title)] = item
    stats = dict(feeds=len(targets), failed=0, added=0, conflicts=0, summary=0, authors=0, code=0)
    counts = Counter()
    for source, wanted in targets.items():
        kind, fmt, endpoint = SOURCES[source]
        found, conflicts = {}, set()
        try:
            for url, title, raw, names, code in records(fetch(endpoint), fmt, endpoint, conflicts):
                key = (url, plain(title))
                if key not in wanted:
                    continue
                text = plain(raw)
                if OMIT.search(text):
                    continue
                short = excerpt(text, key[1], kind == '论文')
                names = authors_of(names)
                if not (short or names or code):
                    continue
                extract = dict(via=VIA[fmt], url=endpoint, summary=short, authors=names, code=[code] if code else [])
                if key in found and found[key] != extract:
                    conflicts.add(url)
                    found[key] = None
                else:
                    found[key] = extract
        except Exception:
            # An unavailable feed or a changed schema cannot erase other sources.
            stats['failed'] += 1
            continue
        stats['conflicts'] += len({url for url, _ in wanted} & conflicts)
        for (u,t),item in wanted.items():
            if u in conflicts and kind=='论文':
                item.pop('repo',None)
                item['repoConflict']=True
                item['extra']=re.sub(r'GitHub [&\w./-]+','代码索引有冲突',item.get('extra',''))
        for key, extract in found.items():
            if extract:
                wanted[key]['extract'] = extract
                stats['added'] += 1
                counts[kind] += 1
                for field in ('summary','authors','code'):
                    stats[field] += int(bool(extract[field]))
    stats['by_kind'] = dict(counts)
    return stats
