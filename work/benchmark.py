"""Reproducible descriptive GitHub timing study. Python 3.10+, no external packages.

python benchmark.py                         # offline validation of bounded source fields
python benchmark.py --rebuild out.json      # fresh GET of 4 public releases + sampled PRs
python benchmark.py --csv results.csv       # UTF-8 BOM export of the validated rows

The release links define a retrospective sample. This is not a return, prediction
or alert-quality study. None of the GitHub source repositories are executed.
"""
from __future__ import annotations
import argparse
from concurrent.futures import ThreadPoolExecutor
import csv
from datetime import datetime,timezone
import json
from pathlib import Path
import re
from statistics import median
import time
from urllib.request import Request,urlopen
from urllib.error import HTTPError

HERE=Path(__file__).resolve().parent
FROZEN=[
    ('huggingface/transformers','v5.27.0'),
    ('openai/openai-agents-python','v0.28.0'),
    ('vllm-project/vllm','v0.35.0'),
    ('pytorch/pytorch','v2.16.0'),
]
N=16
METHOD=('冻结四个仓库各一个 2026 年 12 月稳定发行版本。按发布说明中本仓 PR 链接首次出现顺序去重，'
        '每版等距抽取 16 条，含首尾。只保留 GitHub 明确标为 MERGED 且创建 ≤ 合并 ≤ 发布的记录。'
        '时间均为 UTC。汇总按入选 PR 逐条计算中位数。')
LIMITS=('从已知发布说明回看，未覆盖未发布、被拒绝及没有链接的 PR。创建时间不保证当时公开可见，'
        '发布说明可事后编辑，引用不必然代表代码首次上线。时间差只代表观察机会，不能估算预测准确率或实际预警提前量。')
def require(ok,reason):
    if not ok:raise ValueError(reason)
def parse_date(s):
    require(isinstance(s,str) and s.endswith('Z'),'expected UTC with Z')
    return datetime.fromisoformat(s[:-1]+'+00:00')

def source(url):
    require(url.startswith('https://github.com/'),'unexpected host')
    for attempt in range(2):
        try:
            with urlopen(Request(url,headers={'User-Agent':'AIIntel-Replay/1.0'}),timeout=18) as r:
                require(r.geturl().split('?')[0]==url,'unexpected redirect')
                data=r.read(10_000_001)
                require(len(data)<=10_000_000,'source too large')
                return data.decode('utf8')
        except HTTPError:
            raise
        except OSError:
            if attempt:raise
            time.sleep(1)

def release_info(raw,repo):
    times=re.findall(r'released this\s*<relative-time\b[^>]*?datetime="([^"]+)"',raw)
    require(len(times)==1,'release timestamp absent or ambiguous')
    parse_date(times[0])
    require(raw.count('data-test-selector="body-content"')==1,'ambiguous release notes')
    notes=raw.split('data-test-selector="body-content"')[1].split('data-view-component="true" class="Box-footer')[0]
    # GitHub uses /issues/ID on some public links and /pull/ID/hovercard to
    # designate the linked entity as a pull request, not a regular issue.
    expr=r' (?:href|data-hovercard-url)="(?:https://github.com)?/'+re.escape(repo)+r'/pull/(\d+)(?:/hovercard|[#?][^"]*)?"'
    numbers=list(dict.fromkeys(int(v) for v in re.findall(expr,notes,re.I)))
    require(len(numbers)>=N,'release notes too short or HTML schema changed')
    return times[0],numbers
def positions(total):
    require(total>=N,'short release')
    return [i*(total-1)//(N-1) for i in range(N)]
def extract(raw,repo,num):
    node=re.search(r'<script [^>]*data-target="react-app.embeddedData"[^>]*>(.*?)</script>',raw,re.S)
    require(node,'missing public PR metadata')
    route=json.loads(node[1])['payload']['pullRequestsLayoutRoute']
    project=route['repository']
    require((project['ownerLogin']+'/'+project['name']).lower()==repo.lower(),'unexpected repository')
    p=route['pullRequest']
    require(p['number']==num,'unexpected PR number')
    return {k:p[k] for k in ('number','title','state','createdTime','mergedTime','closedTime')}

def get_data(fetch=source):
    evidence=[]
    for repo,version in FROZEN:
        base='https://github.com/'+repo
        published,refs=release_info(fetch(base+'/releases/tag/'+version),repo)
        sample=[refs[i] for i in positions(len(refs))]
        def one(n):
            return extract(fetch(base+'/pull/'+str(n)),repo,n)
        with ThreadPoolExecutor(4) as pool:
            prs=list(pool.map(one,sample))
        evidence.append(dict(repo=repo,version=version,released=published,orderedRefs=refs,pulls=prs))
    return compile_report(evidence,datetime.now(timezone.utc).isoformat(timespec='seconds').replace('+00:00','Z'))

def summary(rows):
    lead=[(parse_date(r['released'])-parse_date(r['opened'])).total_seconds()/3600 for r in rows]
    residual=[(parse_date(r['released'])-parse_date(r['merged'])).total_seconds()/3600 for r in rows]
    review=[a-b for a,b in zip(lead,residual)]
    metric=lambda x:round(median(x),4) if x else None
    return dict(n=len(rows),medianHours=metric(lead),medianAfterMergeHours=metric(residual),
        medianReviewHours=metric(review),minHours=round(min(lead),4) if lead else None,
        maxHours=round(max(lead),4) if lead else None,
        atLeast24h=sum(h>=24 for h in lead),atLeast72h=sum(h>=72 for h in lead),
        afterMerge24h=sum(h>=24 for h in residual),afterMerge72h=sum(h>=72 for h in residual))

def compile_report(evidence,observed):
    observed_at=parse_date(observed)
    require([(t['repo'],t['version']) for t in evidence]==FROZEN,'frozen populations do not match')
    rows,excluded,cohorts=[],[],[]
    for evidence_item in evidence:
        repo=evidence_item['repo']
        version=evidence_item['version']
        published=evidence_item['released']
        release_url='https://github.com/'+repo+'/releases/tag/'+version
        released=parse_date(published)
        require(released<=observed_at,'future release')
        refs=evidence_item['orderedRefs']
        require(all(type(n)==int and n>0 for n in refs) and len(refs)==len(set(refs)),'bad reference list')
        sample=positions(len(refs))
        require([p['number'] for p in evidence_item['pulls']]==[refs[i] for i in sample],'not an equal-spacing sample')
        batch=[]
        for ix,p in zip(sample,evidence_item['pulls']):
            opened=parse_date(p['createdTime'])
            require(p['title'].strip(),'missing title')
            require(opened<=observed_at,'future PR')
            number=p['number']
            row=dict(repo=repo,version=version,release=release_url,released=published,number=number,
                pr='https://github.com/'+repo+'/pull/'+str(number),rank=ix+1,title=p['title'],
                opened=p['createdTime'],merged=p['mergedTime'],state=p['state'])
            if p['state']!='MERGED' or not p['mergedTime']:
                excluded.append(dict(row,reason='没有 MERGED 状态及明确合并时间，不用关闭时间替代。'))
                continue
            merged=parse_date(p['mergedTime'])
            if not (opened<=merged<=released):
                excluded.append(dict(row,reason='三个时间没有按创建、合并和发布排序。'))
                continue
            hrs=lambda delta:round(delta.total_seconds()/3600,4)
            row.update(leadHours=hrs(released-opened),afterMergeHours=hrs(released-merged),
                       reviewHours=hrs(merged-opened))
            batch.append(row)
        rows.extend(batch)
        cohorts.append(dict(repo=repo,version=version,release=release_url,released=published,
            refs=len(refs),sampled=len(sample),excluded=len(sample)-len(batch),**summary(batch)))
    groups=[g for g in cohorts if g['n']]
    all_stats=summary(rows)
    all_stats.update(refs=sum(c['refs'] for c in cohorts),sampled=sum(c['sampled'] for c in cohorts),
        excluded=len(excluded),projects=len(groups))
    return dict(schema=1,observed=observed,method=METHOD,limits=LIMITS,summary=all_stats,
        rows=rows,groups=groups,cohorts=cohorts,excluded=excluded,evidence=evidence)

def validate(report):
    expected=compile_report(report['evidence'],report['observed'])
    require(report==expected,'stored rows or summary do not match the source fields')
    return report['summary']

def as_csv(rows,out):
    cols=['repo','version','number','title','opened','merged','released','leadHours','reviewHours','afterMergeHours','pr','release']
    with out.open('w',encoding='utf-8-sig',newline='') as f:
        table=csv.DictWriter(f,fieldnames=cols,extrasaction='ignore')
        table.writeheader()
        for row in rows:
            safe=row.copy()
            if safe['title'].lstrip().startswith(('=','+','-','@')):safe['title']="'"+safe['title']
            table.writerow(safe)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--input',type=Path,default=HERE/'benchmark.json')
    p.add_argument('--rebuild',type=Path,help='write a fresh public-data file; never overwrite an existing file')
    p.add_argument('--csv',type=Path,help='export accepted rows')
    args=p.parse_args()
    if args.rebuild:
        require(not args.rebuild.exists(),'choose a new file so the frozen sample remains unchanged')
        data=get_data()
        validate(data)
        with args.rebuild.open('x',encoding='utf8') as f:
            json.dump(data,f,ensure_ascii=False,indent=1)
    else:
        data=json.loads(args.input.read_text(encoding='utf8'))
    print(json.dumps(validate(data),ensure_ascii=False))
    if args.csv:as_csv(data['rows'],args.csv)
if __name__=='__main__':main()
