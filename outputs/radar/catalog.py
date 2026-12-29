"""Index episode metadata in the configured feeds. No audio requests."""
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
import podcasts as cast
TZ=timezone(timedelta(hours=8))
MIN='2022-01-01'
def scan(spec,fetch,asof):
    channel,entries,atom=cast.read_feed(fetch(spec['feed']))
    if not channel.findtext('{*}title','').strip().casefold().startswith(spec['match'].casefold()):
        raise ValueError('节目名称变动')
    links={}
    for item in entries:
        try:
            title=cast.plain(item.findtext('{*}title',''))
            dt=cast.published(item.findtext('{*}published' if atom else '{*}pubDate','').strip())
            t=dt.astimezone(TZ).date().isoformat()
            if not title or t<MIN or dt>asof or cast.SKIP.search(title) or item.findtext('{*}episodeType','').strip().lower()=='trailer':continue
            sec=cast.duration(item.findtext('{*}duration','').strip())
            if sec is not None and sec<600:continue
            u,audio=cast.episode_url(item,spec['url'],channel.findtext('link','').strip(),atom)
            if not u:continue
            row=[t,spec['source'].split(' · ')[0],title[:290],u,(sec or 0)//60,int(audio)]
            if u not in links or links[u][0]>t:links[u]=row
        except (ValueError,TypeError,IndexError,OverflowError):
            continue
    return list(links.values())
def build(specs,fetch,asof,base=None):
    rows={r[3]:r for r in (base or {}).get('rows',[])}
    stats=[]
    with ThreadPoolExecutor(4) as ex:
        calls=[ex.submit(scan,s,fetch,asof) for s in specs]
        for spec,call in zip(specs,calls):
            data=[];error=''
            try:
                data=call.result()
                if not data:error='目录为空'
            except Exception as exc:error=type(exc).__name__
            stats.append([spec['source'],len(data),error])
            for row in data:rows[row[3]]=row
    return dict(stats=stats,rows=sorted(rows.values(),key=lambda x:(x[0],x[1],x[2]),reverse=True),asof=asof.isoformat(timespec='seconds'))
