"""Manual metadata collection. One outstanding Crossref request, with resumable local cache."""
import argparse, json, time, gzip, os, re, sys
from pathlib import Path
from datetime import datetime,timezone,timedelta
from urllib.request import Request,urlopen
from urllib.error import HTTPError
BASE=Path(__file__).resolve().parent
SOURCES=json.loads((BASE/'journals.json').read_text(encoding='utf-8-sig'))
TZ=timezone(timedelta(hours=8))
def read(f):return json.loads(Path(f).read_text(encoding='utf-8-sig'))
def write(f,data):
    out=Path(f)
    tmp=out.with_suffix('.part')
    tmp.write_text(json.dumps(data,ensure_ascii=False,separators=(',',':')),encoding='utf8')
    tmp.replace(out)
last=0
def fetch(url):
    global last
    for attempt in range(4):
        time.sleep(max(0,1.05-(time.monotonic()-last)))
        try:
            last=time.monotonic()
            with urlopen(Request(url,headers={'User-Agent':'NexusResearchIndex/1.0 (local bibliographic study)','Accept-Encoding':'gzip'}),timeout=35) as h:
                raw=h.read(48000000)
                if raw[:2]==b'\x1f\x8b':raw=gzip.decompress(raw)
                return json.loads(raw)['message']
        except Exception as ex:
            if isinstance(ex,HTTPError) and ex.code in (400,403,404,422):raise
            if attempt==3:raise
            time.sleep((int(ex.headers.get('Retry-After','12')) if isinstance(ex,HTTPError) and ex.code==429 else 2)*(attempt+1))
def repair(row):
    unique={x['DOI'].lower():x for x in row['items']}
    expected=row['pages'][0][1]
    if len(unique)==expected:return row
    root=row['pages'][0][0].split('&rows=')[0]
    extra=[]
    for start in range(0,expected,1000):
        url=root+f'&rows=1000&offset={start}&sort=published&order=desc'
        msg=fetch(url);more=msg['items'];extra.append([url,msg['total-results'],len(more)])
        unique.update({x['DOI'].lower():x for x in more})
        if len(unique)==expected:break
    print('复查',row['code'],row['year'],len(unique),expected,flush=True)
    return dict(row,items=list(unique.values()),pages=row['pages']+extra,asof=datetime.now(TZ).isoformat(timespec='seconds'))
def get(cut,code,issn,yr,cache):
    root=cache/(code+str(yr))
    end=min(str(yr)+'-12-31',cut)
    if root.with_suffix('.json').exists():
        old=read(root.with_suffix('.json'))
        if old.get('end')==end:
            fixed=repair(old)
            if len(fixed['pages'])>len(old['pages']):write(root.with_suffix('.json'),fixed)
            return
    first=f'https://api.crossref.org/journals/{issn}/works?filter=from-pub-date:{yr}-01-01,until-pub-date:{end},type:journal-article'
    params='&select=DOI,title,issued,published-online,published-print,volume,issue,author,is-referenced-by-count,references-count,container-title'
    offset=0;data=[]; records=[]
    while True:
        assert offset<10000
        url=first+params+f'&rows=800&offset={offset}&sort=published&order=asc'
        result=fetch(url)
        total=result['total-results'];page=result['items']
        data.extend(page)
        records.append([url,total,len(page)])
        if len(data)>=total or not page:break
        offset+=len(page)
    row={'asof':datetime.now(TZ).isoformat(timespec='seconds'),'code':code,'year':yr,'end':end,'pages':records,'items':data}
    write(root.with_suffix('.json'),repair(row))
    print(code,yr,len(data),'of',total,'unique',len(set(t['DOI'] for t in data)),flush=True)
def run():
    a=argparse.ArgumentParser()
    a.add_argument('cache',type=Path)
    a.add_argument('--until',default='2026-12-22')
    a.add_argument('--venues',nargs='*')
    args=a.parse_args()
    root=args.cache
    root.mkdir(parents=True,exist_ok=True)
    if (not args.venues or 'JMLR' in args.venues) and not (root/'JMLR.json').exists():
        import jmlr_index
        write(root/'JMLR.json',jmlr_index.collect())
    for code,_,issn,_ in SOURCES:
        if code=='JMLR' or (args.venues and code not in args.venues):continue
        for yr in range(2022,int(args.until[:4])+1):
            try:get(args.until,code,issn,yr,root)
            except Exception as ex:print(code,yr,'ERROR',str(ex),flush=True)
if __name__=='__main__':run()

