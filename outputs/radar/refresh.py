"""AI research news reader. Run manually, without a web server or account."""
import io, gzip, csv, re, json, sys, os, time, html
from copy import deepcopy
from uuid import uuid4
from urllib import request,parse,error
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime,timezone,timedelta
from collections import Counter
from functools import lru_cache
from threading import Lock
# When launched as a script, feed helpers must use this instance's HOSTS and fetch.
if __name__=='__main__':
    sys.modules.setdefault('refresh',sys.modules[__name__])
hub_lock=Lock()
import ghfeed,webfeed,researchfeed,extra,evidence,podcasts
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
    except (error.URLError, TimeoutError,ConnectionError,EOFError,gzip.BadGzipFile):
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
        if (parse.urlsplit(url).hostname=='rss.arxiv.org' or url.endswith('MLN2155636147')) and b'</rss>' not in data[-2048:]:
            raise EOFError('订阅数据不完整')
        return data
def collect():
    global HOSTS
    repos,web,research=load('repos.json'),load('webfeeds.json'),load('researchfeeds.json')
    HOSTS={'feeds.fireside.fm','rss.latepost.com','api.github.com','github.com','www.youtube.com','youtube.com','latent.space','interconnects.ai','www.dwarkesh.com','www.leiphone.com','www.oschina.net'}
    casts=load('podcasts.json')
    for c in web+research+casts:
        for k in ['feed','endpoint','url']:
            if k in c:HOSTS.add(parse.urlsplit(c[k]).hostname)
    HOSTS.update(parse.urlsplit(f[1]).hostname for f in extra.sources)
    todo=[('GitHub',ghfeed,repos),('团队与视频',webfeed,web),('论文与社区',researchfeed,research),('媒体与 X 引用',extra,[])]
    todo.append(('播客',podcasts,casts))
    rows,stats=[],[]
    with ThreadPoolExecutor(5) as pool:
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
    u=parse.urlsplit(row['url'])
    site=u.hostname
    if site in ('huggingface.co','arxiv.org','www.arxiv.org'):
        m=re.fullmatch(r'/(?:abs|papers|pdf)/(\d{4}\.\d{4,5})(?:v\d+)?(?:\.pdf)?/?',u.path)
        if m:return 'paper:'+m[1]
    if site in ('x.com','twitter.com'):
        x=re.search(r'/status/(\d+)(?:/|$)',u.path)
        if x:return 'x:'+x[1]
    q=parse.urlencode([(k,v) for k,v in parse.parse_qsl(u.query,keep_blank_values=True) if not k.lower().startswith('utm_')])
    return parse.urlunsplit((u.scheme,site,u.path.rstrip('/'),q,''))
def tidy(x,now):
    if not safeurl(x.get('url','')) or not str(x.get('title') or '').strip():return
    try:d=datetime.fromisoformat(x['date'].replace('Z','+00:00'))
    except (KeyError,AttributeError,TypeError,ValueError):return
    if d.tzinfo:
        if d>now+timedelta(minutes=1):return
        date=d.astimezone(TZ).isoformat(timespec='seconds')
    else:
        if d.date()>now.date():return
        date=d.date().isoformat()
    row={k:' '.join(str(x.get(k,'')).split())[:420] for k in ['source','title','topic','kind','note','extra']}
    row.update(date=date,url=x['url'])
    ext=x.get('extract') or {}
    if row['kind']=='播客' and safeurl(ext.get('url','')) and ext.get('summary'):
        row['extract']=dict(url=ext['url'],summary=str(ext['summary'])[:360],via=str(ext.get('via','播客简介'))[:100],authors=[],code=[])
    if safeurl(x.get('ref','')):row['ref']=x['ref']
    match=re.search(r'GitHub ([\w.-]+/[\w.-]+)',row['extra'])
    if match:row['repo']='https://github.com/'+match[1]
    if key(row).startswith('paper:'):row['paper']=key(row).split(':')[1]
    return row

def combine(rows,stats,prev,now):
    stamp=now.isoformat(timespec='seconds')
    prior={key(r):r for r in prev.get('items',[])}
    seen={}; rejected=Counter()
    grouped={}
    for x in rows:
        row=tidy(x,now)
        if not row:
            rejected[x.get('source','')]+=1;continue
        grouped.setdefault(key(row),[]).append(row)
    for k,versions in grouped.items():
        versions.sort(key=lambda r:(r['source'].startswith('arXiv'),r['kind']=='播客',r['date'],r['url']),reverse=True)
        last=prior.get(k,{})
        row=versions[0].copy()
        hist=last.get('citations',[]) or ([last] if last else [])
        ids=set(); c=[]
        for v in versions+hist:
            token=(v['url'],v.get('ref',''),v['source'])
            if token in ids:continue
            ids.add(token)
            c.append({a:v[a] for a in ['url','ref','source','date','extra'] if a in v})
            if v.get('repo') and safeurl(v['repo']):row.setdefault('repo',v['repo'])
        if len(c)>1:
            row['citations']=c[:20]
            row['also']='、'.join(sorted(set(t['source'] for t in c if t['source']!=row['source'])))
        if 'repo' not in row and safeurl(last.get('repo','')):row['repo']=last['repo']
        if not row.get('extract') and last.get('extract') and last['title']==row['title'] and last['url']==row['url'] and last.get('source')==row['source']:row['extract']=last['extract']
        if last.get('repoConflict') and row.get('extract') and not row['extract'].get('code'):
            row.pop('repo',None)
            row['repoConflict']=True
            row['extra']=re.sub(r'GitHub [&\w./-]+','代码索引有冲突',row.get('extra',''))
        row.update(first=last.get('first',stamp),seen=stamp,change='')
        if prev and not last:row['change']='新增'
        if last and (last['title']!=row['title'] or last['date']!=row['date']) and row['kind'] not in ['X 线索','论文','新仓']:
            row['change']='变更';row['before']={a:last[a] for a in ('title','date')}
        if last and len(c)>len(hist):row['change']='补充来源'
        seen[k]=row
    if not seen:raise RuntimeError('未获取到有效记录，原数据保留。请检查网络。')
    for x in stats:
        if rejected[x['source']]:
            x['count']=max(0,x['count']-rejected[x['source']])
            x['error']=(x.get('error','')+' 有日期或链接异常的记录已跳过').strip()
    live=len(seen)
    for k,r in sorted(prior.items(),key=lambda p:p[1]['seen'],reverse=True):
        if k not in seen and len(seen)<4000 and (now-datetime.fromisoformat(r['seen'])).days<90:
            seen[k]=dict(r,change='')
    records=sorted(seen.values(),key=lambda r:(r['date'],r['source'],r['url']),reverse=True)
    data=dict(stamp=stamp,previous=prev.get('stamp',''),stats=sorted(stats,key=lambda s:(s['group'],s['source'])),items=records,live=live)
    return evidence.report(data,prev)
def pack(obj):
    return json.dumps(obj,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c').replace('>','\\u003e').replace('&','\\u0026')
def render(data):
    from window import analyze
    import curation,weave,bylines,interviews
    template=read('panel.html')
    assert all(template.count(token)==1 for token in ['@@STATE@@','@@LIBRARY@@'])
    lib=dict(repos=load('repos.json'),cases=load('cases.json'),network=read('network.html'),bench=load('benchmark.json'))
    lib['notes']=load('notes.json')
    lib['atlas']=interviews.attach(curation.build())
    lib['weave']=weave.build(data,lib['atlas'],lib['cases'])
    lib['weave']['overlaps']=bylines.overlaps(data.get('items',[]))
    lib['window']=analyze(lib['bench']['rows'])
    template=template.replace('<title>前沿情报 · AI 研究工作台</title>','<title>Nexus · 前沿研究台</title>')
    template=template.replace('</head>', '<style>'+read('desk.css')+'\n'+read('studio.css')+'</style></head>')
    template=template.replace('<body>','<body class="nx-mode">'+read('top.html'))
    template=template.replace('function go(i,g=0,p=\'\',q=\'\',s=\'\'){',"function go(i,g=0,p='',q='',s=''){nxLibrary();")
    template=template.replace('go(0)\n</script>',read('metrics.js')+'\n'+read('bias.js')+'\n'+read('paths.js')+'\n'+read('desk.js')+'\n'+read('constellation.js')+'\n'+read('bylines.js')+'\n'+read('traces.js')+'\n'+read('footprints.js')+'\n'+read('interviews.js')+'\n'+read('studio.js')+'\n</script>')
    assert '\nnxStart()\n' in template and 'nxLibrary();' in template
    values={'@@LIBRARY@@':pack(lib),'@@STATE@@':pack(data)}
    return re.sub(r'@@(?:LIBRARY|STATE)@@',lambda m:values[m[0]],template)
def prior(path):
    if not path.exists():return {}
    return json.loads(path.read_text(encoding='utf-8').split('<script id="state" type="application/json">',1)[1].split('</script>',1)[0])
def outcomes(base,life):
    """Keep compact, verified observations even after detailed PR history rotates."""
    rows={x['url']:x for x in base.get('outcomes',[]) if safeurl(x.get('url',''))}
    for r in life.get('records',[]):
        if (r.get('kind')!='PR' or not r.get('checked') or not r.get('first')
                or r.get('state') not in ['merged','open','closed']):continue
        if not (r.get('pinned') or r.get('trackUntil') or r.get('merged')):continue
        if (r['state']=='merged') != bool(r.get('merged')):continue
        if r['checked']>rows.get(r['url'],{}).get('checked',''):
            rows[r['url']]={k:r.get(k,'') for k in ('url','checked','merged','state')}
    return sorted(rows.values(),key=lambda x:x['checked'],reverse=True)[:2048]

class RollbackError(RuntimeError):
    """A failed restore left a previous version beside its target."""

def _contents(path):
    try:return path.read_bytes()
    except FileNotFoundError:return None

def publish(snap,base):
    """Stage all four views, then commit the authoritative snapshot last."""
    import front,valueboard
    views=((front.FILE,front.render),(front.BRIEF,front.brief),
           (valueboard.FILE,valueboard.render),(OUT,render))
    if len({path for path,_ in views})!=len(views):
        raise ValueError('输出文件路径重复')
    token=str(os.getpid())+'.'+uuid4().hex
    lock=OUT.with_suffix('.publishing')
    original={p:_contents(p) for p,_ in views}
    staged,backups,expected={},{},{}
    changed=[]
    owned=False
    conflict='另一轮更新或外部修改已改变文件，请稍后重试。'
    try:
        # Verify the embedded data, not just the number of records.
        for path,build in reversed(views):
            body=build(snap)
            if not isinstance(body,str) or not body.strip():
                raise ValueError(path.name+' 内容为空')
            temp=staged[path]=path.with_suffix('.writing.'+token)
            temp.write_text(body,encoding='utf-8',newline='')
            if temp.read_text(encoding='utf-8')!=body:
                raise RuntimeError(path.name+' 写入校验失败')
            expected[path]=body.encode('utf-8')
            if path==OUT:
                if prior(temp)!=json.loads(pack(snap)):
                    raise RuntimeError('工作台快照校验失败')
                current=prior(OUT)
                if current.get('stamp')!=base.get('stamp') or ('items' in base and current!=base):
                    raise RuntimeError(conflict)
        # An exclusive, short-lived lock closes the race between two publishers.
        try:
            with lock.open('xb'):
                owned=True
        except FileExistsError as exc:
            raise RuntimeError('另一轮更新正在写入，请稍后重试。') from exc
        for path,old in original.items():
            if _contents(path)!=old:raise RuntimeError(conflict)
            if old is not None:
                backup=backups[path]=path.with_suffix('.previous.'+token)
                backup.write_bytes(old)
                if backup.read_bytes()!=old:raise RuntimeError(path.name+' 备份校验失败')
        for path,_ in views:
            if _contents(path)!=original[path]:raise RuntimeError(conflict)
            if any(_contents(p)!=expected[p] for p in changed):raise RuntimeError(conflict)
            staged[path].replace(path)
            changed.append(path)
        if any(_contents(p)!=expected[p] for p in changed):
            raise RuntimeError('发布后文件校验失败')
    except BaseException as cause:
        failed=[]
        for path in reversed(changed):
            try:
                if _contents(path)!=expected[path]:
                    raise RuntimeError('检测到外部修改，未覆盖')
                if original[path] is None:path.unlink(missing_ok=True)
                else:backups[path].replace(path)
            except BaseException as error:
                # Never discard a backup if even the rollback cannot write.
                backup=backups.pop(path,None)
                failed.append(path.name+'（'+str(error)+'）'+(' 备份 '+str(backup) if backup else ''))
        if failed:raise RollbackError('部分文件无法恢复，请核对 '+'、'.join(failed)) from cause
        raise
    finally:
        cleanup=[*staged.values(),*backups.values()]
        if owned:cleanup.append(lock)
        for tmp in cleanup:
            try:tmp.unlink(missing_ok=True)
            except OSError:pass

def run():
    import lifecycle
    base=prior(OUT)
    print('正在读取公开来源。仅本次更新，无后台任务。',flush=True)
    rows,stats=collect()
    stamp=datetime.now(TZ)
    snap=combine(rows,stats,base,stamp)
    print('核实仓库提案和版本关系…',flush=True)
    previous=base.get('life',{})
    try:
        snap['life']=lifecycle.collect([i for i in snap['items'] if i['seen']==snap['stamp']],load('cases.json'),fetch,previous)
        if not snap['life'].get('records'):raise ValueError('empty')
    except Exception as e:
        snap['life']=dict(previous,warning='本轮状态获取失败，保留上次记录。'+type(e).__name__)
    snap['outcomes']=outcomes(base,snap['life'])
    import deltas
    snap['deltas']=deltas.update(snap,base)
    try:
        import enrich
        snap['enrich']=enrich.enrich(snap,fetch)
        print('补充摘要或作者',snap['enrich'].get('added',0),'条',flush=True)
    except Exception as e:
        snap['enrich']={'error':type(e).__name__}
    import catalog
    snap['programs']=catalog.build(load('podcasts.json'),fetch,stamp,base.get('programs'))
    previous=base.get('pulse') or {}
    try:
        import front_pulse
        pulse=front_pulse.collect(deepcopy(previous))
        if not isinstance(pulse,dict) or not isinstance(pulse.get('rows'),list):
            raise ValueError('X 记录格式异常')
        snap['pulse']=pulse
    except Exception as e:
        snap['pulse']=dict(previous,warning='本轮 X 来源获取失败，保留上次记录。'+type(e).__name__)
        print(snap['pulse']['warning'],flush=True)
    publish(snap,base)
    print('本次获取',snap['live'],'条，新增',sum(r['change']=='新增' for r in snap['items']),'条。详见采集状态。')
    if '--open' in sys.argv:
        import front
        try:os.startfile(str(front.FILE))
        except Exception as exc:
            print('页面已更新，未能自动打开。请手动打开',front.FILE,'（'+type(exc).__name__+'）')
if __name__=='__main__':
    try:run()
    except RollbackError as ex:
        print('更新中断。',str(ex))
        sys.exit(1)
    except Exception as ex:
        print('更新未完成，保留已保存的页面。',str(ex))
        sys.exit(1)
