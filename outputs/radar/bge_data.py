"""Frozen corpora. No embedding dependencies are needed to audit an existing snapshot."""
import hashlib, json, re
from pathlib import Path
from urllib.request import urlopen
import finagent9
BASE=Path(__file__).resolve().parent
URL="https://raw.githubusercontent.com/patronus-ai/financebench/main/data/financebench_open_source.jsonl"
SHA="a5a2aa673e573e55675fc3c0f9aa38c1cf59d2abc91edb077534f71f10a71877"
COMPANY={'MSFT':'微软','GOOGL':'Alphabet','AMZN':'亚马逊','META':'Meta'}
FIELDS={'cap':('现金购建支出','购买物业及设备的现金支出'),'rev':('营业收入','营收'),'op':('营业利润','营业利润'),'ocf':('经营活动现金流量净额','经营活动产生的净现金流')}
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def checked(path,u,digest):
    if not path.exists():
        path.parent.mkdir(parents=True,exist_ok=True)
        with urlopen(u,timeout=90) as h:raw=h.read()
        if hashlib.sha256(raw).hexdigest()!=digest:raise ValueError('下载的版本与快照不符，请核查 '+path.name)
        path.write_bytes(raw)
    data=path.read_bytes()
    if hashlib.sha256(data).hexdigest()!=digest:raise ValueError('缓存版本不符 '+path.name)
    return data
def sec():
    bank={};items=[]
    for t in read(BASE/'panel8.json'):
        tk=t['ticker'];company=COMPANY[tk];year=int(t['period'][:4]);q=int(t['period'][-1])
        for k,refs in t['refs'].items():
            ids=[]
            for u in refs:
                code='.'.join([tk,k,u['start'],u['end'],u['acc']])
                m1=int(u['start'][5:7]);m2=int(u['end'][5:7])
                months=(int(u['end'][:4])-int(u['start'][:4]))*12+m2-m1+1
                text=f"{company}（{tk}）{u['form']}，{u['start']} 至 {u['end']}，共 {months} 个月。{FIELDS[k][0]} {u['v']:,} 百万美元。"
                row=dict(id=code,text=text,company=tk,field=k,date=u['filed'],year=int(u['end'][:4]),end=u['end'],start=u['start'],val=u['v'],url=u['url'])
                if code in bank:assert row==bank[code]
                bank[code]=row;ids.append(code)
            question=f"{company}在 {year} 年第{q}季度的单季{FIELDS[k][1]}是多少？"
            items.append(dict(id=t['period']+'-'+tk+'-'+k,text=question,year=year,company=tk,field=k,
                   gold=ids,answer=t[k],end=t['end'],filed=t['filed']))
    assert len(bank)==356 and len(items)==304 and sum(len(x['gold']) for x in items)==412
    return sorted(bank.values(),key=lambda x:x['id']),items
def calendar_sec():
    # Display-only calendar descriptors from each individual fact. No labels or queries used.
    candidates,qs=sec()
    for x in candidates:
        y=int(x['end'][:4]);q=(int(x['end'][5:7])+2)//3
        a=int(x['start'][:4]);b=(int(x['start'][5:7])+2)//3
        span=(y-a)*4+q-b+1
        label='单季' if span==1 else f'累计{span}个季度'
        x['text']=f"{y} 年第{q}季度末，{label}。"+x['text']
    return candidates,qs
def fb(cache):
    raw=checked(cache/'finance.jsonl',URL,SHA)
    data=[json.loads(s) for s in raw.splitlines() if s.strip()]
    bank={};qs=[]
    for q in data:
        gold=[]
        for x in q['evidence']:
            code=x['doc_name']+' · p'+str(x['evidence_page_num'])
            s=(x.get('evidence_text_full_page') or '').strip()
            if not s:raise ValueError(code)
            if code not in bank or len(s)>len(bank[code]['text']):bank[code]=dict(id=code,text=s)
            if code not in gold:gold.append(code)
        year=int(re.search(r'_(20\d\d)',q['doc_name'])[1])
        qs.append(dict(id=q['financebench_id'],text=q['question'],year=year,gold=gold,company=q['company'],kind=q['question_type']))
    assert len(qs)==150 and len(bank)==168
    return sorted(bank.values(),key=lambda x:x['id']),qs
def fa(cache):
    z=finagent9.build(checked(cache/'finagent.json',finagent9.SOURCE,finagent9.SHA256))
    return [dict(id=x['id'],text=x['evidence']) for x in z],[dict(id=x['id'],year=2024,company=x['company'],text=x['question'],gold=[x['id']])for x in z]
def videos():
    import finance
    bank=[]
    for t in finance.payload()['episodes']:
        summary='　'.join([t['guests'],t['show'],t['title'],t['cue'],t['angle']])
        bank.append(dict(id=t['id'],text=summary,title=t['title'],guest=t['guests'],date=t['date'],url=t['start'] or t['source'],video=bool(t['links'])))
    return bank,[dict(id='Q'+str(i+1).zfill(2),text=q) for i,q in enumerate([
        '量化投资使用机器学习，怎样防止过拟合？','审计智能体如何核对银行流水和证据出处？','哪位财务负责人讨论如何保证不同用户问到的数字一致？',
        '投行和资管公司怎样测试生成式人工智能？','算力投资什么时候转化为收入，提前承诺采购有什么风险？','模型与上层应用如何分配利润？',
        '大语言模型怎样辅助研究员阅读财务报告？','量化交易系统里的模型延迟和低信噪比问题','谁在讨论人工智能替代哪些工作、生产率怎样衡量？',
        '金融机构如何批准模型上线并让人工参与审核？','数据中心扩建的瓶颈和前期支出有哪些？','大模型能力密度与推理成本有什么关系？']) ]
def get(key,cache):
    return {'sec':sec,'cal':calendar_sec,'fb':lambda:fb(cache),'fa':lambda:fa(cache),'video':videos}[key]()

