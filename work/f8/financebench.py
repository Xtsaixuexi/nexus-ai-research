"""CPU-only retrieval experiment. No source text is written to disk."""
from collections import Counter
from pathlib import Path
from urllib.request import urlopen
import hashlib, json, math, re, argparse

URL="https://raw.githubusercontent.com/patronus-ai/financebench/main/data/financebench_open_source.jsonl"
SHA256="a5a2aa673e573e55675fc3c0f9aa38c1cf59d2abc91edb077534f71f10a71877"

def token(s):
    return re.findall("[a-z0-9]+",s.lower())
def key(e):
    return e['doc_name'],str(e['evidence_page_num'])
def public_name(doc_id):
    # Only candidate-side filenames are indexed. Ignore filing date suffixes.
    m=re.match(r"^(.+?)_(20\d\d)(Q[1-4])?_(10K|10Q|8K|EARNINGS)",doc_id,re.I)
    if not m:return ('','','','')
    return (''.join(token(m[1])),m[2],(m[3] or '').lower(),m[4].lower())

def features(question):
    parts=token(question)
    grams={''.join(parts[i:i+k]) for i in range(len(parts)) for k in range(1,5)}
    years=set(re.findall(r"(?<!\d)20\d\d(?!\d)",question))
    quarters=set(re.findall(r"q[1-4]",question.lower()))
    return grams,years,quarters

def match(meta,query):
    entity,year,quarter,kind=meta
    grams,years,quarters=query
    # Match entity first, then year, then quarter and form if explicitly stated.
    return (entity in grams,year in years,quarter in quarters,kind in grams)

def run(raw):
    if hashlib.sha256(raw).hexdigest()!=SHA256:
        raise ValueError("FinanceBench 已变更，请检查版本。")
    qs=[json.loads(s) for s in raw.splitlines() if s.strip()]
    pages={}
    for q in qs:
        for e in q['evidence']:
            txt=(e.get('evidence_text_full_page') or '').strip()
            if not txt: raise ValueError('missing evidence page '+q['financebench_id'])
            if len(txt)>len(pages.get(key(e),'')):pages[key(e)]=txt
    n=len(pages)
    bag={p:Counter(token(txt)) for p,txt in pages.items()}
    df=Counter(w for b in bag.values() for w in b)
    length={p:sum(b.values()) for p,b in bag.items()}
    avg=sum(length.values())/n
    result=dict(source=URL,sha256=SHA256,questions=len(qs),companies=len(set(q['company'] for q in qs)),
                documents=len(set(p[0] for p in pages)),pages=n,methods=[])
    meta={p:public_name(p[0]) for p in pages}
    for mode in ('overlap','bm25','entity_bm25','metadata'):
        ranks=[]
        for q in qs:
            words=sorted(set(token(q['question'])))
            query=features(q['question'])
            def score(p):
                b=bag[p]
                if mode=='overlap':return sum(w in b for w in words)
                penalty=1.2*(.25+.75*length[p]/avg)
                return sum(math.log((n+1)/(df[w]+.5))*b[w]*2.2/(b[w]+penalty) for w in words if w in b)
            if mode in ('entity_bm25','metadata'):
                order=sorted(bag,key=lambda p:(tuple(-int(v) for v in match(meta[p],query)),0 if mode=='metadata' else -score(p),p))
            else:
                order=sorted(bag,key=lambda p:(-score(p),p))
            # Relevance labels only enter evaluation after ranking is fixed.
            gold={key(e) for e in q['evidence']}
            pos=[order.index(p)+1 for p in gold]
            ranks.append((min(pos),max(pos),q['financebench_id'],q['question_type'],len(gold)))
        def metrics(xs):
            return dict(n=len(xs),hit1=sum(lo==1 for lo,*_ in xs),hit5=sum(lo<=5 for lo,*_ in xs),
                        all5=sum(hi<=5 for _,hi,*_ in xs),mrr=round(sum(1/x[0] for x in xs)/len(xs),4))
        multi=[x for x in ranks if x[4]>1]
        result['methods'].append(dict(id=mode,name={'overlap':'词项重合','bm25':'BM25','entity_bm25':'公司与报告期优先 + BM25','metadata':'仅文件名元数据'}[mode],**metrics(ranks),
           multi=metrics(multi),by_type={kind:metrics([x for x in ranks if x[3]==kind]) for kind in sorted({x[3] for x in ranks})},
           misses=[x[2] for x in ranks if x[0]>5][:5]))
    result.update(protocol='用全部 150 题标注的证据整页组成候选池，按文件名和页号去重，重复页取最长版本。仅查询题目文本，英文小写和数字分词，查询去重。词项重合统计命中的不同词项数，BM25 取 k1=1.2、b=0.75。第三种方法从候选页文件名解析公司、年份、季度和报告类型，按这四项与问题文字匹配与否依次优先排序，再按 BM25 排序。第四种方法保留相同的文件名匹配规则，省去 BM25。公司和类型与问题中相连 1 至 4 个英文或数字词拼接后精确比对。不读取题目侧公司、文件名或答案来排名。同分按文件名和页号字符串排序。',
        metrics='hit1、hit5 是前 1 或前 5 页命中任一标注页的题数，all5 是前 5 页包含全部标注页的题数。MRR 为第一个标注页名次倒数的平均值。multi 只计多个不同证据页的题。misses 为前五页未命中任一证据的题号示例。',
        limit='第三、四种方法在观察样本和文件名格式后设计，属探索性调试，未独立评测，且使用了文件名信息。只从带答案证据的候选页中检索，无完整财报中大量无关页。只识别标注页，未验证其他有效证据或最终回答，不能据此推断投资回报。')
    return result

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--input',type=Path,help='Optional local FinanceBench public JSONL')
    parser.add_argument('--out',type=Path,default=Path(__file__).with_suffix('.json'))
    args=parser.parse_args()
    if args.input:raw=args.input.read_bytes()
    else:
        with urlopen(URL,timeout=30) as f:raw=f.read(20000000)
    result=run(raw)
    args.out.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
    print(result['questions'],result['companies'],result['documents'],result['pages'])
    for row in result['methods']:print({k:v for k,v in row.items() if k not in ('by_type','misses')})
