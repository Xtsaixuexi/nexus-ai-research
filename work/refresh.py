"""AI research news reader. Run manually, without a web server or account."""
import io, gzip, csv, re, json, sys, os, time, html
from urllib import request,parse,error
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime,timezone,timedelta
from collections import Counter
from functools import lru_cache
from threading import Lock
hub_lock=Lock()
import ghfeed,webfeed,researchfeed,extra
ROOT=Path(__file__).resolve().parent
OUT=ROOT.parent/'AI情报工作台.html'
TZ=timezone(timedelta(hours=8))
def read(p):
    return (ROOT/p).read_text(encoding='utf-8-sig')
def load(p):
    return json.loads(read(p))
def safeurl(u):
    try:
        x=parse.urlsplit(u)
        return x.scheme=='https' and x.hostname and not x.username and not x.password and not re.search(r'[\x00-\x20\\<>"]',u)
    except ValueError:
        return False
def check(u):
    if not safeurl(u) or parse.urlsplit(u).hostname not in HOSTS:raise ValueError('不在配置的公开源中')
class Redirect(request.HTTPRedirectHandler):
    def redirect_request(self,req,fp,code,msg,hdrs,newurl):
        check(newurl)
        return super().redirect_request(req,fp,code,msg,hdrs,newurl)
@lru_cache(maxsize=240)
def fetch(url):
    if parse.urlsplit(url).hostname=='huggingface.co':
        with hub_lock:
            time.sleep(1.6)
            return resilient_fetch(url)
    return resilient_fetch(url)
def resilient_fetch(url):
    try:return fetch_one(url)
    except error.HTTPError:raise
    except (error.URLError, TimeoutError,ConnectionError):
        time.sleep(.7)
        return fetch_one(url)
def fetch_one(url):
    check(url)
    req=request.Request(url,headers={'User-Agent':'Mozilla/5.0 (Windows NT 10.0; Win64; x64) PersonalResearchReader/1.0','Accept-Encoding':'gzip','Accept-Language':'en-US,en;q=0.9'})
    with request.build_opener(Redirect()).open(req,timeout=11) as f:
        data=f.read(12_000_001)
        if len(data)>12_000_000: raise ValueError('响应过大')
        if data[:2]==b'\x1f\x8b':
            with gzip.GzipFile(fileobj=io.BytesIO(data)) as g:data=g.read(12_000_001)
        if len(data)>12_000_000: raise ValueError('解压超限')
        if b'<!ENTITY' in data.upper():raise ValueError('无效订阅数据')
        return data
def collect():
    global HOSTS
    repos,web,research=load('repos.json'),load('webfeeds.json'),load('researchfeeds.json')
    HOSTS={'github.com','www.youtube.com','youtube.com','latent.space','interconnects.ai','www.dwarkesh.com','www.leiphone.com','www.oschina.net'}
    for c in web+research:
        for k in ['feed','endpoint','url']:
            if k in c:HOSTS.add(parse.urlsplit(c[k]).hostname)
    HOSTS.update(parse.urlsplit(f[1]).hostname for f in extra.sources)
    todo=[('GitHub',ghfeed,repos),('团队与视频',webfeed,web),('论文与社区',researchfeed,research),('媒体与 X 引用',extra,[])]
    rows,stats=[],[]
    with ThreadPoolExecutor(4) as pool:
        jobs={pool.submit(mod.collect,cfg,fetch):tag for tag,mod,cfg in todo}
        for task in as_completed(jobs):
            tag=jobs[task]
            try:items,status=task.result()
            except Exception as e:items,status=[],[dict(source=tag,url='',count=0,error=type(e).__name__)]
            for x in status:x['group']=tag
            print(tag,len(items),'条，',sum(bool(x['error']) for x in status),'路需核查',flush=True)
            stats.extend(status);rows.extend(items)
    return rows,stats
def key(row):
    url=row['url']
    m=re.match(r'https://(?:arxiv\.org/abs/|huggingface\.co/papers/)(\d{4}\.\d{4,5})',url)
    if m:return 'paper:'+m[1]
    if 'x.com/' in url and '/status/' in url: return 'x:'+url.rsplit('/',1)[-1]
    return url.split('?utm_')[0].rstrip('/')
def tidy(x,now):
    if not safeurl(x.get('url','')) or not x.get('title'):return
    try:d=datetime.fromisoformat(x['date'])
    except (KeyError,TypeError,ValueError):return
    if d.tzinfo:
        if d>now+timedelta(minutes=1):return
        date=d.astimezone(TZ).isoformat(timespec='seconds')
    else:
        if d.date()>now.date():return
        date=d.date().isoformat()
    row={k:' '.join(str(x.get(k,'')).split())[:420] for k in ['source','title','topic','kind','note','extra']}
    row.update(date=date,url=x['url'])
    if safeurl(x.get('ref','')):row['ref']=x['ref']
    match=re.search(r'GitHub ([\w.-]+/[\w.-]+)',row['extra'])
    if match:row['repo']='https://github.com/'+match[1]
    if row['kind']=='论文':
        m=re.search(r'/(\d{4}\.\d{4,5})',row['url'])
        if m:row['paper']=m[1]
    return row
def combine(rows,stats,prev,now):
    stamp=now.isoformat(timespec='seconds')
    prior={key(r):r for r in prev.get('items',[])}
    seen={}; rejected=Counter()
    for x in rows:
        row=tidy(x,now)
        if not row:
            rejected[x.get('source','')]+=1;continue
        k=key(row)
        if k in seen:
            if row.get('repo'):seen[k]['repo']=row['repo']
            if seen[k]['source']!=row['source']:seen[k]['also']=row['source']
            continue
        last=prior.get(k)
        row.update(first=last['first'] if last else stamp,seen=stamp,change='')
        if prev and not last:row['change']='新增'
        if last and (last['title']!=row['title'] or last['date']!=row['date']) and row['kind'] not in ['X 线索','论文','新仓']:
            row['change']='变更'
        seen[k]=row
    if not seen:raise RuntimeError('没有有效数据。原工作台未变，请确认网络后重试。')
    for x in stats:
        if rejected[x['source']]:
            x['count']=max(0,x['count']-rejected[x['source']])
            x['error']=(x.get('error','')+' 有日期或链接异常的记录已跳过').strip()
    live=len(seen)
    for k,r in sorted(prior.items(),key=lambda p:p[1]['seen'],reverse=True):
        if k not in seen and len(seen)<4000 and (now-datetime.fromisoformat(r['seen'])).days<90:
            seen[k]=dict(r,change='')
    records=sorted(seen.values(),key=lambda r:(r['date'],r['source']),reverse=True)
    return dict(stamp=stamp,previous=prev.get('stamp',''),stats=sorted(stats,key=lambda s:(s['group'],s['source'])),items=records,live=live)
def pack(obj):
    return json.dumps(obj,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c').replace('>','\\u003e').replace('&','\\u0026')
def render(data):
    template=read('panel.html')
    assert all(template.count(token)==1 for token in ['@@STATE@@','@@LIBRARY@@'])
    lib=dict(repos=load('repos.json'),cases=load('cases.json'),network=read('network.html'))
    return template.replace('@@LIBRARY@@',pack(lib)).replace('@@STATE@@',pack(data))
def prior(path):
    if not path.exists():return {}
    return json.loads(path.read_text(encoding='utf-8').split('<script id="state" type="application/json">',1)[1].split('</script>',1)[0])
def run():
    base=prior(OUT)
    print('正在读取公开来源，通常需要几十秒。未开启定时任务。',flush=True)
    rows,stats=collect()
    snap=combine(rows,stats,base,datetime.now(TZ))
    page=render(snap)
    pending=OUT.with_suffix('.writing')
    pending.write_text(page,encoding='utf-8')
    assert len(prior(pending)['items'])==len(snap['items'])
    pending.replace(OUT)
    print('本次获取',snap['live'],'条，新增',sum(r['change']=='新增' for r in snap['items']),'条。来源状态请在页面内查看。')
    if '--open' in sys.argv:os.startfile(str(OUT))
if __name__=='__main__':
    try:run()
    except Exception as ex:
        print('更新未完成，保留已保存的页面。',str(ex))
        sys.exit(1)
