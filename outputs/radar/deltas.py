"""Rolling observations for a local snapshot, separate from source publication time."""
from datetime import datetime, timedelta, timezone
from unicodedata import normalize

TZ = timezone(timedelta(hours=8))
LIMIT = 3000
DAYS = 30


def instant(value):
    """A plain date or a naive timestamp cannot authorize a rolling-hour claim."""
    if not isinstance(value, str):
        return None
    try:
        dt = datetime.fromisoformat(value.replace('Z', '+00:00'))
        return dt.astimezone(TZ) if dt.tzinfo else None
    except (ValueError, OverflowError):
        return None


def iso(value):
    return value.isoformat(timespec='seconds')


def text(value):
    return normalize('NFKC', ' '.join((value or '').split())).casefold()


def sources(row):
    return {(x.get('url',''), x.get('ref',''), text(x.get('source')))
            for x in row.get('citations') or [row]}


def state(row):
    s = row.get('state')
    if s == 'open' and row.get('draft'):
        return 'draft'
    return s if s in ('open', 'closed', 'merged') else ''


def relations(row):
    from refresh import safeurl
    return {(r['type'], r['url']) for r in row.get('relations', [])
            if r.get('type') in ('linked', 'mentions', 'release_note')
            and safeurl(r.get('url',''))}


def update(snap, base):
    """Report observed changes, not implied events between successful snapshots.

    The same URL may emit a state change and a new reference independently.
    On first load only a baseline is recorded. Replaying a batch is idempotent.
    """
    from refresh import key, safeurl
    stamp = snap['stamp']
    start = instant(stamp)
    if not start:
        raise ValueError('快照时间缺少时区')
    life = snap.get('life') or {}
    current = [] if life.get('warning') else [r for r in life.get('records', []) if r.get('fresh')]
    end = max([start, instant(life.get('stamp')) or start]
              + [instant(r.get('checked')) or start for r in current])
    since = end - timedelta(days=DAYS)
    previous = base.get('deltas') or {}
    baseline = not base.get('stamp')
    events = {}

    def store(e):
        when = instant(e.get('at'))
        if not when or not since < when <= end or not safeurl(e.get('url','')):
            return
        sig = tuple(e.get(field,'') for field in ('url','type','at','before','after','ref'))
        events[sig] = dict(e, at=iso(when))

    for event in previous.get('events', []):
        store(event)

    def emit(row, tag, before='', after='', ref='', at=start):
        source = row.get('source') or ('GitHub · ' + row.get('repo',''))
        store(dict(type=tag, at=iso(at), stamp=stamp, url=row['url'], title=row.get('title',''),
                   source=source, kind=row.get('kind',''), before=before, after=after, ref=ref))

    if not baseline:
        old = {key(row):row for row in base.get('items', [])}
        for row in snap.get('items', []):
            if row.get('seen') != stamp or not safeurl(row.get('url','')):
                continue
            last = old.get(key(row))
            if not last:
                when = instant(row.get('date'))
                # X dates refer to quoting articles. Newly indexed repositories
                # and datasets report update times, not creation times.
                recent = (when is not None and start-timedelta(hours=24) < when <= start
                          and row['kind'] not in ('新仓','数据集','X 线索'))
                emit(row, '新增' if recent else '补录', after=row.get('date',''))
                continue
            if text(row.get('title')) != text(last.get('title')) and row['kind'] != 'X 线索':
                emit(row, '变更', last.get('title',''), row.get('title',''))
            if (row['kind'] == '发布' and last.get('extra') in ('预发布','正式发布')
                    and row.get('extra') in ('预发布','正式发布') and last['extra'] != row['extra']):
                emit(row, '状态', last['extra'], row['extra'])
            past = sources(last)
            present = sources(row)
            if present - past:
                additions = sorted(present - past)
                link, ref, _ = additions[0]
                emit(row, '补充来源', str(len(past)), str(len(past | present)), ref or link)

        history = {r['url']:r for r in (base.get('life') or {}).get('records', [])}
        for row in current:
            prior = history.get(row['url'])
            check = instant(row.get('checked'))
            if not prior or not check or not state(prior) or not state(row):
                continue
            last_checked = instant(prior.get('checked'))
            if not last_checked or check < last_checked:
                continue
            if state(row) != state(prior):
                emit(row, '状态', state(prior), state(row), at=check)
            for typ, ref in sorted(relations(row) - relations(prior)):
                # The release-note match is made *after* the PR detail read.
                emit(row, '关联', after=typ, ref=ref, at=end if typ=='release_note' else check)

    ordered = sorted(events.values(), key=lambda e:e['at'], reverse=True)
    return dict(asof=iso(end), baseline=baseline, lookbackDays=DAYS, limit=LIMIT,
                events=ordered[:LIMIT], truncated=len(ordered) > LIMIT)
