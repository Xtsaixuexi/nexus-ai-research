"""Reproduce the paired BGE audit. Reading and replaying the archive only needs Python.

    python -B -X utf8 radar/bge_analysis.py --check
    python -B -X utf8 radar/bge_analysis.py [--cache path]
    python -B -X utf8 radar/front.py

The optional second command encodes with an existing local CPU model, then saves an
atomic archive. It does not edit the fixed protocol, fetch models, or publish pages.
"""
import argparse
from collections import Counter
import hashlib
import json
import math
import os
from pathlib import Path
import tempfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
FILE = HERE / 'bge_analysis.json'

def read(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))

def fingerprint(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':'),
        ensure_ascii=False, allow_nan=False).encode('utf8')).hexdigest()

def signature(root, snapshot):
    import front_bge as b
    from front_topics import QUESTIONS
    root = Path(root)
    lib = read(root/'radar/front_library.json')
    fixed = read(root/'radar/front_bge.json')
    csv_hashes = {k: hashlib.sha256((root/v).read_bytes()).hexdigest() for k,v in b.SOURCES.items()}
    # Hash only the information used for scoring or the topic-to-reference mapping.
    rows = [(x.get('url'),x.get('title'),x.get('source'),x.get('kind'),x.get('topic'),x.get('date'),
             (x.get('extract') or {}).get('summary')) for x in snapshot.get('items',[])]
    topics = [(x['id'],x['name'],x['refs']) for x in lib['topics']]
    return fingerprint([snapshot['stamp'], rows, lib['refs'], topics, list(QUESTIONS.items()),
                        fixed, csv_hashes, b.PROBES, b.STRESS])

def _rank(scores):
    # Stable sort in candidate order for ties.
    return sorted(range(len(scores)), key=lambda i: -scores[i])

def _metrics(ranks):
    return dict(n=len(ranks),hit1=ranks.count(1),hit5=sum(r<=5 for r in ranks),
                mrr=sum(1/r for r in ranks)/len(ranks))

def summarize(doc):
    """Rebuild all reported figures from the score matrix. Grouping happens after scoring."""
    rows, base, feed = doc['rows'],doc['base'],doc['feed']
    ids = [x['id'] for x in rows]
    urls = [x['url'] for x in rows]
    if len(ids)!=len(set(ids)) or not 0<base<base+feed<=len(ids):
        raise ValueError('候选 ID 或范围无效')
    queries = doc['questions']
    if len(queries)!=len(doc['scores']) or doc['stats']['pairs']!=len(queries)*len(ids):
        raise ValueError('题目与打分数量不符')
    groups, topics = {k:[] for k in ('queries','stress')}, []
    wins = Counter()
    changes = 0
    for q, scores in zip(queries,doc['scores']):
        if len(scores)!=len(ids) or any(not math.isfinite(s) or abs(s)>1.00002 for s in scores):
            raise ValueError('余弦分数无效')
        order = _rank(scores)
        best = rows[order[0]]
        top = dict(top=best['title'], topUrl=best['url'], topType=best['type'])
        if q['group']=='topics':
            first_feed = rows[next(i for i in order if base<=i<base+feed)]
            linked = {'ref:'+k for k in q['refs']}
            first = next(i for i in order if ids[i] in linked)
            topics.append(dict(id=q['id'],name=q['name'],query=q['text'], **top,
                               feedTop=first_feed['title'],feedUrl=first_feed['url'],
                               firstRef=order.index(first)+1,refTitle=rows[first]['title'],refUrl=urls[first]))
            continue
        idx = ids.index(q['gold'])
        if idx>=base:
            raise ValueError('指定目标不在固定库')
        fixed = [i for i in order if i<base].index(idx)+1
        if fixed!=q['fixed']:
            raise ValueError('固定候选的复算名次不一致')
        full = order.index(idx)+1
        # Per exact URL, its top scoring representation wins. Preserve timestamps and query strings.
        unique = list(dict.fromkeys(urls[i] for i in order)).index(urls[idx])+1
        changes += int(unique!=full)
        wins[best['type']]+=1
        runner = order[1] if order[0]==idx else order[0]
        groups[q['group']].append(dict(text=q['text'],gold=ids[idx],goldTitle=rows[idx]['title'],
            goldUrl=urls[idx],type=rows[idx]['type'],fixed=fixed,full=full,unique=unique,
            margin=scores[idx]-scores[runner],**top))
    if not groups['queries'] or [x['gold'] for x in groups['queries']]!=[x['gold'] for x in groups['stress']]:
        raise ValueError('成对题组的指定目标不一致')
    result = []
    for key,cases in groups.items():
        means = {part:_metrics([x[part] for x in cases]) for part in ('fixed','full','unique')}
        result.append(dict(id=key,label='明确线索' if key=='queries' else '低线索',cases=cases,**means))
    types = [dict(name=k,n=n,wins=wins[k]) for k,n in Counter(r['type'] for r in rows).most_common()]
    return dict(stamp=doc['stamp'], n=len(ids), base=base,feed=feed,refs=len(rows)-base-feed,
                urls=len(set(urls)), pairs=doc['stats']['pairs'], duplicateImpact=changes,
                groups=result,topics=topics,types=types)

def report(root,snapshot):
    root = Path(root)
    path = root/'radar/bge_analysis.json'
    if not path.exists():
        return None
    doc = read(path)
    if doc['matrix_hash']!=fingerprint([doc['questions'],doc['rows'],doc['scores']]):
        raise ValueError('检索复算数据已更改，请重新生成')
    current = doc['stamp']==snapshot.get('stamp') and doc['signature']==signature(root,snapshot)
    return dict(summarize(doc),current=current)

def archive(root,snapshot,bank,queries,matrix,stats):
    """Freeze record IDs and exact scores; the designated targets never enter the scorer."""
    import front_bge as b
    from front_topics import QUESTIONS
    root = Path(root)
    lib=read(root/'radar/front_library.json')
    fixed=read(root/'radar/front_bge.json')
    n=len(fixed['rows'])
    if bank[:n]!=fixed['rows']:
        raise ValueError('固定库与公开候选版本不同，请先同步固定库')
    questions = [dict(group=k,text=q['text'],gold=q['gold'],fixed=q['rank'])
                 for k in ('queries','stress') for q in fixed[k]]
    mapping={t['id']:t for t in lib['topics']}
    for key,text in QUESTIONS.items():
        t=mapping[key]
        questions.append(dict(group='topics',id=key,text=text,name=t['name'],refs=t['refs']))
    if queries!=[q['text'] for q in questions]:
        raise ValueError('题目顺序或内容不同')
    delta=max(abs(a-b) for q,sc in zip(fixed['queries']+fixed['stress'],matrix)
              for a,b in zip(q['scores'],sc[:n]))
    if delta>2e-5 or stats['err']>2e-5:
        raise ValueError('固定分数或复核误差超过容许范围')
    rows=[{k:v[k] for k in ('id','url','title','date','type')} for v in bank]
    doc=dict(stamp=snapshot['stamp'],base=n,feed=len(snapshot['items']),
             model=fixed['model'],revision=fixed['revision'],modelsha=fixed['modelsha'],
             tokenizersha=fixed['tokenizersha'],stats=stats,fixed_max_diff=delta,
             signature=signature(root,snapshot),rows=rows,questions=questions,scores=matrix,
             matrix_hash=fingerprint([questions,rows,matrix]),corpus_hash=b._digest(bank),
             method='固定、快照、专题三部分逐条评分，同分沿用材料顺序。网址按原字符串分组取最高分。'
                    '固定问题的指定目标保持不变，排名衡量找回这份指定材料的能力。'
                    '专题只检查已有编辑参考是否出现，未标注材料不能视为不相关。')
    summarize(doc)
    return doc

def build(root,cache,snapshot):
    import front_bge as b
    from front_topics import QUESTIONS
    fixed=read(Path(root)/'radar/front_bge.json')
    for name,sha in [('model.onnx',fixed['modelsha']),('tokenizer.json',fixed['tokenizersha'])]:
        file=Path(cache)/'zh'/name
        if not file.exists() or hashlib.sha256(file.read_bytes()).hexdigest()!=sha:
            raise ValueError('缺少匹配的中文模型或分词器。请检查本地缓存。')
    bank=b.rows()
    cut1=len(bank)
    bank.extend(b._snapshot(snapshot))
    cut2=len(bank)
    bank.extend(b._refs())
    queries=[q for q,_ in b.PROBES]+list(b.STRESS)+list(QUESTIONS.values())
    scores,stats=b._score(queries,bank,cache,None,(cut1,cut2))
    return archive(root,snapshot,bank,queries,scores.tolist(),stats)

def main():
    import refresh
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--cache',type=Path)
    parser.add_argument('--check',action='store_true')
    args=parser.parse_args()
    snap=refresh.prior(refresh.OUT)
    if args.check:
        r=report(ROOT,snap)
        if not r:
            raise SystemExit('缺少 bge_analysis.json')
        print('匹配当前快照' if r['current'] else '历史快照',r['stamp'])
    else:
        import bge_live
        cache=(args.cache or bge_live.default_cache()).resolve()
        before=signature(ROOT,snap)
        doc=build(ROOT,cache,snap)
        fd,path=tempfile.mkstemp(prefix=FILE.name+'.',suffix='.tmp',dir=HERE)
        try:
            with os.fdopen(fd,'w',encoding='utf8') as f:
                json.dump(doc,f,ensure_ascii=False,separators=(',',':'),allow_nan=False)
            r=summarize(read(Path(path)))
            if doc['signature']!=before or signature(ROOT,refresh.prior(refresh.OUT))!=before:
                raise ValueError('计算时输入已变化，未覆盖已有结果')
            os.replace(path,FILE)
        finally:
            Path(path).unlink(missing_ok=True)
        print('已重算，请运行 python -B -X utf8 radar/front.py 同步总览')
    print(r['n'],'条记录',r['urls'],'个独立网址',r['pairs'],'次比较')
    for g in r['groups']:
        print(g['label'],'原题首位',g['fixed']['hit1'],'扩展首位',g['full']['hit1'],
              '扩展前五',g['full']['hit5'],'平均倒数排名',round(g['full']['mrr'],4))

if __name__=='__main__':
    main()
