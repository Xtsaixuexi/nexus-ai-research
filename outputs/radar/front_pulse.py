"""Bounded manual X discovery. No credentials. Snapshots and links stay separate."""
import csv,json,re,html
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from datetime import datetime,timedelta,timezone
BASE=Path(__file__).resolve().parents[1]
UTC=timezone.utc
PAT=re.compile(r'https://(?:www\.)?(?:x|twitter)\.com/([a-zA-Z0-9_]{1,20})/status/([0-9]{18,20})(?!\d)')
FEEDS=[('What is the latest','https://whatisthelatest.ai/top-10/{}/'),('GeekXiao','https://geekxiao.com/ai-daily-report-{}/en/')]
DISCOVERY_LIMIT=12
FOLLOW_LIMIT=12
def when(k):return datetime.fromtimestamp(((int(k)>>22)+1288834974657)/1000,UTC)
def address(a,k):return 'https://x.com/'+a+'/status/'+k
def snap(x,k,a,now):
    d=x['tweet']
    if str(d['id'])!=k or d['author']['screen_name'].lower()!=a.lower():raise ValueError('bad id or handle')
    if abs(d['created_timestamp']-when(k).timestamp())>=1:raise ValueError('bad timestamp')
    def count(key):
        v=d.get(key)
        return v if type(v) is int and v>=0 else None
    return dict(at=now.isoformat(timespec='seconds'),views=count('views'),likes=count('likes'),saves=count('bookmarks'),reposts=count('retweets'))
def seed():
    a={}
    def count(value):
        value=(value or '').strip()
        return int(value) if value.isdecimal() else None
    with (BASE/'X热帖Benchmark/02_互动快照72.csv').open(encoding='utf-8-sig',newline='')as f:
        for v in csv.DictReader(f):
            m=PAT.fullmatch(v['原帖']);k=m[2]
            a[k]=dict(id=k,handle=m[1],url=v['原帖'],date=when(k).isoformat(timespec='seconds'),first=v['指标读取 UTC'],title=v['精读标题'],cur=dict(at=v['指标读取 UTC'],views=count(v['浏览']),likes=count(v['点赞']),saves=count(v['收藏']),reposts=count(v['转帖'])),via=[],base=True)
    return a

def _utc(stamp):
    value=datetime.fromisoformat(stamp.replace('Z','+00:00'))
    return value.astimezone(UTC) if value.tzinfo else value.replace(tzinfo=UTC)

def _attempt(r):
    """Snapshots before lastTry was introduced get one turn before retries."""
    stamp=r.get('lastTry')
    if not stamp:return datetime.min.replace(tzinfo=UTC)
    return _utc(stamp)

def _queue(rows,now):
    # A missing/failed counter must not pin a popular post to the front.
    # Keep pending discoveries eligible even after their source day rolls off.
    new,follow=[],[]
    for r in rows.values():
        age=now-when(r['id'])
        if age<timedelta(0):continue
        cur=r.get('cur')
        if not cur:
            if age<timedelta(days=7):new.append(r)
        elif age<timedelta(days=30) and now-_utc(cur['at'])>=timedelta(hours=1):
            follow.append(r)
    new.sort(key=lambda r:(_attempt(r),r.get('first',''),-len(r.get('via',[])),-int(r['id'])))
    follow.sort(key=lambda r:(_attempt(r),-bool(r.get('title')),r['cur']['at'],-int(r['id'])))
    return new[:DISCOVERY_LIMIT],follow[:FOLLOW_LIMIT]

def scan(previous,fetch,now):
    now=now.astimezone(UTC);stamp=now.isoformat(timespec='seconds')
    old=previous or {};rows=seed()
    for r in old.get('rows',[]):rows[r['id']]=dict(r)
    stats=[];found={};addedIds=[];readIds=[];failedIds=[]
    def find(u):
        try:
            text=fetch(u).decode('utf8')
            return list(dict.fromkeys(PAT.findall(html.unescape(text)))),None
        except Exception as e:return [],type(e).__name__
    days=[(now-timedelta(days=i)).date().isoformat()for i in range(3)]
    tasks=[(s,fmt.format(d),d)for d in days for s,fmt in FEEDS]
    with ThreadPoolExecutor(3)as ex:
        for (s,u,d),(items,err)in zip(tasks,ex.map(find,[x[1]for x in tasks])):
            valid=[(a,k)for a,k in items if a!='i' and timedelta(0)<=now-when(k)<timedelta(days=7)]
            stats.append(dict(label=s,day=d,url=u,count=len(valid),error=err or ('' if valid else '尚无可解析链接')))
            for a,k in valid[:60]:
                if k not in found:found[k]=dict(id=k,handle=a,url=address(a,k),date=when(k).isoformat(timespec='seconds'),via=[])
                if u not in found[k]['via']:found[k]['via'].append(u)
    for k,x in found.items():
        if k not in rows:
            rows[k]=dict(x,first=stamp,cur=None,title='',base=False)
            addedIds.append(k)
        rows[k]['via']=list(dict.fromkeys(x['via']+rows[k].get('via',[])))[:6]
        rows[k]['seen']=stamp
    new,follow=_queue(rows,now)
    def read(r):
        try:
            k=r['id'];a=r['handle'];u='https://api.fxtwitter.com/'+a+'/status/'+k
            raw=json.loads(fetch(u).decode('utf8'))
            b=snap(raw,k,a,now)
            if b['views'] is None and b['likes'] is None:raise ValueError('No counters')
            return r,b,''
        except Exception as e:return r,None,type(e).__name__
    with ThreadPoolExecutor(3)as ex:
        for r,c,err in ex.map(read,new+follow):
            r['lastTry']=stamp;r['error']=err
            if not c:
                failedIds.append(r['id']);continue
            readIds.append(r['id'])
            if r.get('cur'):r['prev']=r['cur']
            r['cur']=c
    kept=sorted([v for v in rows.values() if v.get('base') or now-when(v['id'])<timedelta(days=45)],key=lambda x:x['date'],reverse=True)
    return dict(stamp=stamp,stats=stats,rows=kept,discovered=len(found),added=len(addedIds),ok=len(readIds),attempted=len(new)+len(follow),
                addedIds=addedIds,readIds=readIds,failedIds=failedIds)
def collect(prev):
    import refresh
    refresh.HOSTS.update({'whatisthelatest.ai','geekxiao.com','api.fxtwitter.com'})
    return scan(prev,refresh.fetch,datetime.now(UTC))

