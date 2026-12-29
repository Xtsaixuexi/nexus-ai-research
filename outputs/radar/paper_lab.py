"""Compile the journal snapshot. No remote call is made on build or verification."""
from datetime import date
from pathlib import Path
from collections import Counter,defaultdict
from statistics import mean
import csv,io,argparse,html,json,re,unicodedata,math
import refresh as app
BASE=Path(__file__).resolve().parent
BOARD=BASE.parent/'AI论文与思想追踪.html'
TABLE=BASE.parent/'AI期刊论文数据.csv'
COUNTS=BASE.parent/'期刊年度覆盖.csv'
CASES=BASE.parent/'访谈与论文时间差.csv'
SOURCES=app.load('journals.json')
# These are fixed title proxies, not claims about the full contents of a paper.
RULES={
'cost':r'\b(?:quantiz(?:ed|ation|ing)|quantis(?:ed|ation|ing)|(?:network|model|weight|channel|structured|token) pruning|knowledge distillation|model compression|parameter efficient|efficient inference|edge ai|low bit|small language models?|inference efficiency|resource constrained|efficient transformers?|efficient neural networks?)\b',
'world':r'\b(?:world models?|embodied|robot(?:ic)? manipulation|sim to real|sim2real|visual navigation|model based reinforcement learning|motion planning|robot learning|vision language action|physical reasoning|robotic grasping|policy learning|visual planning)\b',
'auto':r'\b(?:automated (?:scientific|discovery|algorithm|theorem|research|machine learning)|mathematical (?:reasoning|discoveries|proof)|theorem proving|neural architecture search|algorithm discovery|automl|automatic algorithm|program synthesis|self driving lab\w*|ai for science|scientific discovery|automation of ai research|program search|autonomous research|symbolic regression)\b',
'voice':r'\b(?:voice agents?|speech recognition|speech translation|speech synthesis|speech to speech|speech and text|spoken dialogue|speech generation|audio visual speech|speech enhancement|speech separation|turn taking|text to speech|spoken language|talking head|talking face)\b',
'video':r'\b(?:video generation|video synthesis|video prediction|video editing|text to video|image to video|generative video|video diffusion|video super resolution|video interpolation|video frame interpolation|video restoration|video compression|video inpainting|video forecasting|video understanding)\b',
'tool':r'\b(?:agentic|language agents?|llm agents?|ai agents?|tool (?:use|learning|calling|augmentation)|tool augmented|function calling|(?:long term|episodic|external|working) memory|retrieval augmented|code generation|web agents?|multi agent (?:systems?|reinforcement learning|cooperation|collaboration)|coding agents?|program repair|model context protocol)\b',
'search':r'\b(?:interpretab\w*|explainab\w*|counterfactuals?|reasoning models?|chain of thought|causal reasoning|model explanations?|faithful explanations?|mechanistic interpretability|uncertainty quantification|confidence calibration|model calibration|hallucinations?|in context learning)\b',
'jobs':r'\b(?:worker productivity|labor market\w*|labour market\w*|workplace|economic impact|employment|occupation\w* exposure|automation of work|worker performance|human ai collaboration|developer productivity|human ai interaction|human machine collaboration|knowledge workers?|productivity effects?|future of work|workforce|labour productivity)\b'
}
GENERIC=re.compile(r'\b(?:artificial intelligence|generative ai|ai|machine learning|deep learning|deep reinforcement learning|representation learning|computer vision|robotics?|large language models?|language model\w*|convolutional neural network\w*|deep neural network\w*|transformer model\w*|foundation model\w*|diffusion model\w*|generative model\w*|chatgpt|llms?|alphafold\w*|deepmind|alphaproof|neural networks?|deep generative|generative adversarial|self supervised|automated reasoning)\b')
DROP=re.compile(r'^(?:author correction|publisher correction|errat\w*|corrigend\w*|correction\b|corrections to|retract\w*|editorial\b|editor s note|guest editorial|call for |cover image|front matter|back matter|table of contents|about the cover|in memoriam|obituary|acknowledg\w+ (?:to|of) (?:the )?reviewers|index to |annual index|reviewer list|reviewers for|award winners|referee acknowledgment|addendum\b|expression of concern|science this week|news at a glance|this week in science|editors choice|response to comment)\b')
def norm(s):
    return re.sub(r'[\W_]+',' ',unicodedata.normalize('NFKC',s).lower()).strip()
def clean(s):
    return ' '.join(html.unescape(re.sub(r'<[^>]{1,150}>','',str(s or ''))).split())
def day(r,k):
    x=(r.get(k) or {}).get('date-parts',[[]])[0]
    if not x or not all(type(t)==int for t in x):return ''
    return '-'.join([str(x[0])]+[f'{i:02d}' for i in x[1:]])
def process(r,code,curated):
    if code=='JMLR':
        title,authors,dt,url,vol=r['title'],r['authors'],r['date'],r['url'],r['volume']
        doi='';refs=cites=None;online='';issued=dt
    else:
        doi=r['DOI'].lower();url='https://doi.org/'+doi
        title=clean((r.get('title') or [''])[0])
        authors=[clean(' '.join(filter(None,[a.get('given'),a.get('family')])) or a.get('name')) for a in r.get('author',[])]
        authors=[n for n in authors if n]
        vol=r.get('volume','');refs=r.get('references-count');cites=r.get('is-referenced-by-count')
        online=day(r,'published-online');issued=day(r,'issued');dt=issued or online
    if not title or not dt:return '缺少题名或日期',None
    nt=norm(title)
    if DROP.search(nt):return '更正与非论文标题',None
    tags=[k for k,p in RULES.items() if re.search(p,nt)]
    forced=doi in curated and bool(doi)
    if not forced:
        if not authors:return '缺失署名',None
        if code in ('Nature','Science','NatMeth'):
            if code=='Nature' and not doi.startswith('10.1038/s41586-'):return '排除新闻等编号',None
            if code=='Science' and not re.fullmatch(r'10\.1126/science\.[a-z]{3}\d{4}',doi):return '排除其他编号',None
            if not GENERIC.search(nt) and not re.search(r'\b(?:world models?|robotic manipulation|robot learning|robotic grasping|text to video|video generation|text to speech|speech recognition|speech translation|language agents?|vision language|theorem proving|machine translation|deepmind|gpt [345]|computer programs?|program synthesis|language processing|graph networks?|data driven discovery|computer code|reinforcement learning)\b',nt):return '非主题候选',None
            if refs is not None and refs<4:return '参考文献过少',None
    return '纳入',dict(id=doi or url,doi=doi,url=url,code=code,title=title,date=dt,online=online,authors=authors,
                        vol=str(vol),cites=cites,refs=refs,tags=tags)
def gather(root):
    read=lambda f:json.loads((root/f).read_text(encoding='utf-8-sig'))
    cases=app.load('journal_cases.json')
    edges=app.load('cited7.json') if (BASE/'cited7.json').exists() else []
    protected={c['doi'] for c in cases}|{e[k] for e in edges for k in ('from_doi','to_doi')}
    audit=[];papers={};dates=[];queries=[]
    for code,name,issn,field in SOURCES:
        for yr in range(2022,2027):
            if code=='JMLR':
                page=[t for t in read('JMLR.json') if t['date']==str(yr)]
                total=len(page);link='https://www.jmlr.org/papers/v'+str(yr-1999)+'/'
                queries.append([code,yr,link,total,total])
            else:
                dump=read(code+str(yr)+'.json');page=dump['items'];total=dump['pages'][0][1]
                dates.append(dump['asof']);link=dump['pages'][0][0].split('&select=')[0]
                queries.extend([[code,yr,*row] for row in dump['pages']])
                if not all(issn in x[0] for x in dump['pages']):raise ValueError('ISSN mismatch '+code)
            kept=[];seen=set();counts=Counter()
            for item in page:
                key=(item.get('DOI') or item.get('url')).lower()
                if key in seen:continue
                seen.add(key)
                reason,x=process(item,code,protected)
                if x and x['date'][:4]!=str(yr):reason='年份不一致';x=None
                if x and x['id'] in papers:reason='跨页重复';x=None
                if x:
                    papers[x['id']]=x;kept.append(x)
                counts[reason]+=1
            audit.append(dict(code=code,year=yr,total=total,unique=len(seen),kept=len(kept),reason=counts,url=link,
                       cites=sum(x['cites'] is not None for x in kept),matched=sum(bool(x['tags']) for x in kept)))
    # Position within the filtered journal-year group. Midrank ties; never impute missing data.
    for row in audit:
        if row['unique']!=row['total']:raise ValueError(f"请核对返回总数与独立标识 {row['code']} {row['year']}")
    groups=defaultdict(list)
    for x in papers.values():
        x['pct']=None
        if x['cites'] is not None:groups[x['code'],x['date'][:4]].append(x)
    for g in groups.values():
        counts=Counter(x['cites'] for x in g)
        rank={};n=0
        for k in sorted(counts):
            rank[k]=round(100*(n+counts[k]/2)/len(g),2)
            n+=counts[k]
        for x in g:x['pct']=rank[x['cites']]
    return list(papers.values()),audit,cases,edges,max(dates)[:10],queries

def chronology(c,ep):
    d=date.fromisoformat(ep['date'])
    last=(date.fromisoformat(c['date'])-d).days if len(c['date'])==10 else None
    first=(date.fromisoformat(c['prior'])-d).days if c['prior'] else None
    if last is None:status='仅有年月' if len(c['date'])==7 else '仅有刊年'
    elif last<=0:status='刊发后访谈' if last<0 else '同日'
    elif first is None:status='早期日期待查'
    elif first<=0:status='已有公开材料'
    else:status='早于项目材料'
    return dict(**c,pubGap=last,earlyGap=first,status=status)

def rankcorr(a,b):
    def ranks(x):return [sum(j<i for j in x)+(sum(j==i for j in x)+1)/2 for i in x]
    u,v=ranks(a),ranks(b);x=mean(u);y=mean(v)
    sd=(sum((i-x)**2 for i in u)*sum((j-y)**2 for j in v))**0.5
    return round(sum((i-x)*(j-y) for i,j in zip(u,v))/sd,4) if sd else None
def replay(papers,talks,exclude='',minrows=1):
    # Hold the venue panel constant; do not include general science outlets with a topic gate.
    pool=[s[0] for s in SOURCES if s[0] not in ('Nature','Science','NatMeth',exclude)]
    sizes=Counter();mentions=Counter()
    for x in papers:
        c=x['code'];y=int(x['date'][:4]);sizes[c,y]+=1
        for j in x['tags']:mentions[c,y,j]+=1
    rows=[]
    for y in range(2022,2026):
        for c in pool:assert sizes[c,y]>=minrows and sizes[c,y+1]>=minrows
        A=Counter(x['topic'] for x in talks if x['date'].startswith(str(y)))
        def rate(y,j):return round(100*mean(mentions[c,y,j]/sizes[c,y] for c in pool),6)
        points=[[j,A[j],rate(y,j),rate(y+1,j)] for j in RULES]
        _,a,b,c=zip(*points)
        rows.append(dict(year=y,points=points,interview=rankcorr(a,c),prior=rankcorr(b,c),
                         growth=rankcorr(a,[round(j-i,6) for i,j in zip(b,c)])))
    return rows
def analysis(papers,talks):
    rows=replay(papers,talks)
    checks=[replay(papers,talks,s[0]) for s in SOURCES if s[0] not in ('Nature','Science','NatMeth')]
    for i,r in enumerate(rows):
        variants=[s[i] for s in checks]
        r['sensitivity']=[round(min(t[k] for t in variants),3) for k in ('interview','prior')]+[round(max(t[k] for t in variants),3) for k in ('interview','prior')]
    return rows

def build(root):
    papers,audit,cases,edges,asof,queries=gather(root)
    raw=app.load('interviews.json');value=app.load('value.json')
    names=lambda keys:'、'.join(raw['names'][i] for i in keys)
    talks=[dict(id=t['id'],date=t['date'],guests=names(t['guests']),hosts=names(t['hosts']),title=t['q'],show=t['show'],
                topic=value['ratings'][t['id']][0],url=t['url'],cue=t['cue'],video=(t.get('videos') or [{}])[0].get('start','')) for t in raw['entries']]
    byid={t['id']:t for t in talks}
    enriched=[chronology(c,byid[c['episode']]) for c in cases]
    stats=analysis(papers,talks)
    cut=json.loads((root/'NMI2026.json').read_text(encoding='utf-8-sig'))['end']
    payload=dict(asof=asof,cut=cut,catalog=SOURCES,audit=audit,cases=enriched,edges=edges,talks=talks,
        topics={k:v[0] for k,v in value['ideas'].items()},patterns=RULES,tests=stats,papers=papers)
    return payload,queries
def csvout(rows):
    f=io.StringIO(newline='');w=csv.writer(f,lineterminator='\r\n')
    for row in rows:
        w.writerow(["'"+s if isinstance(s,str) and re.match(r'^\s*[+=@-]',s) else s for s in row])
    return f.getvalue().encode('utf-8-sig')
def exports(d):
    names={s[0]:s[1] for s in d['catalog']}
    talks={t['id']:t for t in d['talks']}
    files={}
    files[TABLE]=csvout([['期刊代码','期刊','统计日期','日期精度','登记在线日期','卷','题名','作者署名','DOI','原文入口','Crossref 被引记录数','注册参考数','同刊同年样本被引百分位','题名命中方向','来源','采集日期']]+[
        [x['code'],names[x['code']],x['date'],{4:'年',7:'月',10:'日'}[len(x['date'])],x['online'],x['vol'],x['title'],' | '.join(x['authors']),x['doi'],x['url'],x['cites'],x['refs'],x['pct'],'、'.join(d['topics'][k] for k in x['tags']),'JMLR' if x['code']=='JMLR' else 'Crossref',d['asof']] for x in d['papers']])
    files[COUNTS]=csvout([['期刊代码','期刊','年','源返回总数','唯一标识数','纳入数','题名命中八方向','有被引数据','各类筛选数','目录或查询入口']]+[
        [x['code'],names[x['code']],x['year'],x['total'],x['unique'],x['kept'],x['matched'],x['cites'],' | '.join(k+' '+str(n) for k,n in x['reason'].items()),x['url']] for x in d['audit']])
    table=[['访谈日期','嘉宾','访谈','原始节目','影片定位','论文题名','期刊','论文地址','期刊上线或刊年','已知早期日期','早期来源','期刊减访谈天数','早期减访谈天数','关系','顺序','具体证据','局限','可复核问题','早期材料说明','背景日期','背景事件','背景说明','背景出处']]
    for x in d['cases']:
        t=talks[x['episode']]
        table.append([t['date'],t['guests'],t['title'],t['url'],t['video'],x['title'],x['journal'],x['link'],x['date'],x['prior'],x['prior_url'],x['pubGap'],x['earlyGap'],x['relation'],x['status'],x['why'],x['limit'],x['next'],x['prior_note'],*x.get('context',['']*4)])
    files[CASES]=csvout(table)
    files[BASE.parent/'论文直接引用.csv']=csvout([['被引文献','早期 DOI','早期日期','施引文献','后期 DOI','后期日期','原文入口','位置','内容','边界']]+[
        [e[k] for k in ('from_title','from_doi','from_date','to_title','to_doi','to_date','url','cue','why','limit')] for e in d['edges']])
    files[BASE.parent/'技术方向预测回放.csv']=csvout([['起始年','目标年','方向','年内主话题访谈数','当年等权占比 %','次年等权占比 %','增量百分点','访谈与次年排序相关','当年与次年排序相关','访谈与增量排序相关','访谈去一刊最低','访谈去一刊最高','延续去一刊最低','延续去一刊最高']]+[
        [r['year'],r['year']+1,d['topics'][k],n,a,b,round(b-a,6),r['interview'],r['prior'],r['growth'],*[r['sensitivity'][i] for i in (0,2,1,3)]] for r in d['tests'] for k,n,a,b in r['points']])
    counts=Counter((x['code'],int(x['date'][:4]),k) for x in d['papers'] for k in x['tags'])
    files[BASE.parent/'技术方向逐刊分布.csv']=csvout([['主方向','年份','期刊代码','期刊','题名命中','纳入数','刊内命中率 %','至少一篇','至少两篇']]+[
        [t,a['year'],a['code'],names[a['code']],n,a['kept'],round(100*n/a['kept'],6),int(n>0),int(n>=2)] for k,t in d['topics'].items() for a in d['audit'] if a['code'] not in ('Nature','Science','NatMeth') for n in [counts[a['code'],a['year'],k]]])
    return files
def render(d):
    return app.read('papers.html').replace('@@STYLE@@',app.read('papers.css')).replace('@@APP@@',app.read('papers.js')).replace('@@DATA@@',app.pack(d))
def snapshot():
    return json.loads(BOARD.read_text(encoding='utf8').split('<script id="paperData" type="application/json">',1)[1].split('</script>',1)[0])
def save(d):
    for f,data in exports(d).items():f.write_bytes(data)
    BOARD.write_text(render(d),encoding='utf8')
if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('cache',type=Path)
    args=parser.parse_args()
    d,queries=build(args.cache)
    print(len(d['papers']),len(d['cases']),len(d['edges']),[(r['year'],r['interview'],r['prior']) for r in d['tests']])
    save(d)
    (BASE/'paper_sources.json').write_text(json.dumps(queries,indent=1),encoding='utf8')

