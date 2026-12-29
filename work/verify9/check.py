import json,calendar
from pathlib import Path
from datetime import date,timedelta
from collections import Counter
d=json.load(open('outputs/radar/panel8.json',encoding='utf-8-sig'))
raw={k:json.load(open('work/f8/'+k+'.json'))['facts']['us-gaap'] for k in ('MSFT','META','GOOGL','AMZN')}
counts=Counter();checks=[]
for t in d:
    k=t['ticker']; end=date.fromisoformat(t['end'])
    assert t['period']==str(end.year)+'Q'+str(end.month//3)
    assert end.month%3==0
    assert end.day==calendar.monthrange(end.year,end.month)[-1]
    start=date(end.year,end.month-2,1)
    fy_start=date(end.year-(k=='MSFT' and end.month<=6),7 if k=='MSFT' else 1,1)
    fy_q=(end.month//3 +1)%4+1 if k=='MSFT' else end.month//3
    for v,ch in t['refs'].items():
        assert ch[0]['end']==end.isoformat()
        if len(ch)==1:
            assert ch[0]['start']==start.isoformat()
        else:
            assert len(ch)==2
            assert ch[0]['start']==ch[1]['start']==fy_start.isoformat()
            assert ch[1]['end']==(start-timedelta(1)).isoformat()
            assert ch[1]['filed']<ch[0]['filed']
        if fy_q==4:assert ch[0]['form']=='10-K'
        else:assert ch[0]['form']=='10-Q'
        counts[f"{k} {len(ch)}"]+=1
        assert ch[0]['v']-sum(e['v'] for e in ch[1:])==t[v]
        for x in ch:
            assert any(x['acc']==r['accn'] and x['v']*1000000==r['val'] and all(x[z]==r[z] for z in ('start','end','filed','form')) for r in raw[k][x['tag']]['units']['USD'])
        checks.append((k,t['period'],v,[x['v'] for x in ch],t[v]))
print('Amounts',len(checks),'refs',sum(len(t[3]) for t in checks),counts)
Path('work/verify9/checked.json').write_text(json.dumps(checks),encoding='utf8')
