"""As-filed evidence audit and a calendar-quarter, point-in-time direction replay.

All currency amounts are USD millions. Percentages are on a 0–100 scale.
A negative operating-cash-minus-cash-purchases number is not necessarily the
issuer's definition of free cash flow, or attributable entirely to AI.
"""
import csv
import json
import re
from calendar import monthrange
from collections import defaultdict
from datetime import date, timedelta
from pathlib import Path

PANEL = '四家公司季度财报.csv'
DETAIL = '财报取数明细.csv'
CIK = {'MSFT':789019, 'META':1326801, 'GOOGL':1652044, 'AMZN':1018724}
COLS = {'cap':'现金购建支出 百万美元', 'ocf':'经营现金流 百万美元',
        'rev':'收入 百万美元', 'op':'营业利润 百万美元'}
TAGS = {'ocf':('NetCashProvidedByUsedInOperatingActivities',),
        'rev':('RevenueFromContractWithCustomerExcludingAssessedTax','Revenues'),
        'op':('OperatingIncomeLoss',)}
HISTORY = 12

def _check(ok, label):
    if not ok:
        raise ValueError('财报校验失败 · '+label)

def _csv(root,name):
    with (root/name).open(encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f))

def _period(q,t):
    _check(re.fullmatch(r'\d{4}Q[1-4]',q), '自然季度格式 '+q)
    y,m = int(q[:4]),int(q[-1])*3
    a,b = date(y,m-2,1),date(y,m,monthrange(y,m)[1])
    fiscal = date(y-(m<7),7,1) if t=='MSFT' else date(y,1,1)
    return a,b,fiscal

def _metric(terms,t,q,k,row):
    """Validate sign, period, fiscal start, field and accession before subtraction."""
    label = f'{t} {q} {k} '
    terms = sorted(terms, key=lambda r:r['计算符号'],reverse=True)
    _check([v['计算符号'] for v in terms] in (['1'],['1','-1']),label+'符号、重复项或缺项')
    a,b,fy = _period(q,t)
    cap = 'PaymentsToAcquireProductiveAssets' if t=='AMZN' else 'PaymentsToAcquirePropertyPlantAndEquipment'
    tag = terms[0]['XBRL 标签']
    _check(tag in TAGS.get(k,(cap,)),label+'原始指标不匹配')
    derived = len(terms)==2
    if derived:
        _check(fy<a and terms[0]['申报日']>=terms[1]['申报日'],label+'差额日期')
    for j,v in enumerate(terms):
        end = a-timedelta(days=1) if j else b
        _check(v['期间起']==(fy if derived else a).isoformat() and
               v['期间止']==end.isoformat(),label+'季度或累计期间不匹配')
        _check(v['XBRL 标签']==tag, label+'累计项标签不同')
        _check(int(v['结果 百万美元'])==int(row[COLS[k]]), label+'取数明细结果不匹配')
        year_end = 6 if t=='MSFT' else 12
        _check(v['类型']==('10-K' if end.month==year_end else '10-Q'),label+'申报类型')
        filed = date.fromisoformat(v['申报日'])
        _check(0<=(filed-end).days<91,label+'申报日不在季度申报窗口内')
        acc = v['文件编号']
        _check(re.fullmatch(r'[0-9]{10}-[0-9]{2}-[0-9]{6}',acc),label+'文件编号')
        url = f'https://www.sec.gov/Archives/edgar/data/{CIK[t]}/{acc.replace("-","")}/{acc}-index.html'
        _check(v['SEC 文件']==url,label+'SEC 路径')
        if not j:
            _check(row['文件']==url,label+'本期链接')
    if k=='cap':
        _check(row['购建支出标签']==tag,label+'标签口径')
        _check(row['购建口径']==('累计值相减' if derived else '直接'),label+'取数口径')
        _check(row['差额用前季文件']==(terms[1]['SEC 文件'] if derived else ''),label+'前季凭证')
    vals = [int(v['原表值 百万美元']) for v in terms]
    value = vals[0]-(vals[1] if derived else 0)
    _check(value==int(row[COLS[k]]),label+'带符号复算不符')
    formula = ' − '.join(f'{n:,}' for n in vals)
    if derived:
        formula += f' = {value:,}'
    return value,formula

def _spot_checks(root, grouped):
    """Cross-check previously saved SEC excerpt transcriptions, not fresh downloads."""
    path = root/'radar'/'sec_audit9.json'
    if not path.is_file():
        return None
    seen = set()
    for sample in json.loads(path.read_text(encoding='utf-8-sig')):
        t,q = sample['ticker'],sample['period']
        _check(sample['unit']=='USD millions', 'SEC 抽查单位')
        for side,sign in (('fy','1'),('first9','-1')):
            src = sample[side]
            for k in COLS:
                label = f'{t} {q} {k} {side}'
                _check(label not in seen,'SEC 抽查重复 '+label)
                seen.add(label)
                values = [x for x in grouped.get((t,q,k),()) if x['计算符号']==sign]
                _check(len(values)==1,'SEC 抽查值缺失 '+label)
                term,field = values[0],src['fields'][k]
                _check(src['url'].rsplit('/',1)[0]==term['SEC 文件'].rsplit('/',1)[0]
                       and field['verified'] is True and field['value']==int(term['原表值 百万美元']),
                       'SEC 本地摘录与明细不一致 '+label)
    return len(seen)

def _read(root):
    panel,details = _csv(root,PANEL),_csv(root,DETAIL)
    grouped = defaultdict(list)
    for v in details:
        grouped[v['公司'],v['自然季度'],v['指标']].append(v)
    panel_map = {}
    for r in panel:
        t,q = r['代码'],r['自然季度']
        _check(t in CIK and (t,q) not in panel_map,t+' '+q+' 公司未知或季度重复')
        _check(r['截止日期']==_period(q,t)[1].isoformat(),t+' '+q+' 季末不符')
        panel_map[t,q] = r
    target = {(t,q,k) for t,q in panel_map for k in COLS}
    _check(target==set(grouped),'明细与季度表的公司、季度或指标集合不一致')
    qs = sorted({q for t,q in panel_map})
    _check(len(qs)>HISTORY and len(panel_map)==len(qs)*len(CIK),'四家公司季度不齐或无测试期')
    for x,y in zip(qs,qs[1:]):
        _check(_period(x,'MSFT')[1]+timedelta(days=1)==_period(y,'MSFT')[0],
               x+' 与 '+y+' 之间缺季')
    banks = {t:[] for t in CIK}
    for t,rows in banks.items():
        for q in qs:
            r,label = panel_map[t,q],t+' '+q+' '
            a = {k:_metric(grouped[t,q,k],t,q,k,r) for k in COLS}
            cap,ocf,rev,op = (a[k][0] for k in ('cap','ocf','rev','op'))
            filed = max(v['申报日'] for k in COLS for v in grouped[t,q,k])
            _check(filed==r['四项齐备日'],label+'四项齐备日')
            _check(not rows or rows[-1]['asof']<filed,label+'披露顺序')
            _check(rev>0 and cap>=0,label+'收入或现金购建数值异常')
            _check(ocf-cap==int(r['经营现金流减购建支出 百万美元']),label+'现金差额')
            for n,col in ((op,'营业利润率 %'),(cap,'购建支出占收入 %')):
                _check(abs(100*n/rev-float(r[col]))<=.000050001,label+col)
            rows.append(dict(q=q,asof=filed,end=r['截止日期'],cash=cap,sales=rev,ocf=ocf,net=ocf-cap,
                             op=op,ratio=100*cap/rev,url=r['文件'],prevUrl=r['差额用前季文件'],
                             method=r['购建口径'],capMath=a['cap'][1],ocfMath=a['ocf'][1]))
    derived = sum(len(v)==2 for v in grouped.values())
    audit = dict(rows=len(panel),terms=len(details),values=len(grouped),direct=len(grouped)-derived,
                 derived=derived,capDerived=sum(k=='cap' and len(v)==2 for (_,_,k),v in grouped.items()),
                 secChecked=_spot_checks(root,grouped))
    return banks,qs,audit

def _up(a,b):
    """Strict increase using integer cross-products, never rounded table ratios."""
    return int(a['cash']*b['sales']>b['cash']*a['sales'])

def _trial(rows,i):
    # The same issuer's prior filing date is the cut for this prediction.
    current = rows[i]
    prior,before,same,last = (rows[i-d] for d in (1,2,4,5))
    _check(max(x['asof'] for x in (before,same,last))<=prior['asof']<current['asof'],
           current['q']+' 未来信息')
    return dict(cut=prior['asof'],actual=_up(current,prior),momentum=_up(prior,before),
                season=_up(same,last),always=1)

def _counts(trials):
    return dict(n=len(trials),up=sum(r['actual'] for r in trials),
                momentum=sum(r['actual']==r['momentum'] for r in trials),
                season=sum(r['actual']==r['season'] for r in trials))

def _rule(trials,key,name):
    up = sum(r['actual'] for r in trials)
    down,n = len(trials)-up,len(trials)
    tp = sum(r['actual']==r[key]==1 for r in trials)
    tn = sum(r['actual']==r[key]==0 for r in trials)
    # A class with no observed examples has undefined recall.
    return dict(key=key,name=name,n=n,hits=tp+tn,up=up,down=down,tp=tp,tn=tn,
                fp=down-tn,fn=up-tp,accuracy=100*(tp+tn)/n,
                balanced=50*(tp/up+tn/down) if up and down else None)

def _replay(banks,qs):
    trials,quarters = [],[]
    for i,q in enumerate(qs):
        rows = [bank[i] for bank in banks.values()]
        if i>=HISTORY:
            for bank in banks.values():
                bank[i].update(_trial(bank,i))
            trials.extend(rows)
        totals = {k:sum(r[k] for r in rows) for k in ('cash','sales','ocf','net')}
        quarters.append(dict(q=q,asof=max(r['asof'] for r in rows),negative=sum(r['net']<0 for r in rows),
                             ratio=100*totals['cash']/totals['sales'],**totals,
                             **_counts(rows if i>=HISTORY else [])))
    rules = [_rule(trials,k,label) for k,label in
             (('always','总猜上升'),('momentum','沿用上季'),('season','沿用去年同期'))]
    windows = []
    for i in range(5,len(qs)):
        # Compare nested test windows, changing only the first test quarter.
        if not qs[i].endswith('Q1') and i not in (5,HISTORY):
            continue
        extra = [_trial(b,j) for b in banks.values() for j in range(i,len(qs))]
        windows.append({'from':qs[i],'to':qs[-1],**_counts(extra)})
    return quarters,rules,windows

def compute(root):
    banks,qs,audit = _read(Path(root))
    quarters,rules,windows = _replay(banks,qs)
    a,b = quarters[-1],quarters[-5]
    latest = dict(a,priorQ=b['q'],priorRatio=b['ratio'],delta=a['ratio']-b['ratio'],
                 priorNet=b['net'],priorCash=b['cash'],priorSales=b['sales'],priorOcf=b['ocf'],
                 firstNegativeQ=next((q['q'] for q in quarters if q['net']<0),None),
                 cashGrowth=100*(a['cash']/b['cash']-1) if b['cash'] else None,
                 salesGrowth=100*(a['sales']/b['sales']-1),
                 cashDelta=a['cash']-b['cash'],ocfDelta=a['ocf']-b['ocf'],netDelta=a['net']-b['net'])
    companies = []
    for t,rows in banks.items():
        now,prev = rows[-1],rows[-5]
        d = now['cash']-prev['cash']
        companies.append(dict(ticker=t,priorRatio=prev['ratio'],delta=now['ratio']-prev['ratio'],
                          priorNet=prev['net'],priorUrl=prev['url'],priorCash=prev['cash'],cashDelta=d,
                          withoutNet=latest['net']-now['net'],
                          capContribution=100*d/latest['cashDelta'] if latest['cashDelta'] else None,
                          **_counts(rows[HISTORY:]),
                          **{k:now[k] for k in ('ratio','cash','sales','ocf','net','url','prevUrl',
                                               'capMath','ocfMath','method','asof')}))
    return dict(panel=banks,audit=audit,rules=rules,quarters=quarters,companies=companies,
                latest=latest,windows=windows)
