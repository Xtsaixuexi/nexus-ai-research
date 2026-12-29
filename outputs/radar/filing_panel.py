"""Rebuild first-filed amounts from previously retrieved SEC companyfacts JSON.
Run python filing_panel.py CACHE_PATH. Emits panel8.json in that folder.
"""
import datetime as dt
import json,calendar,sys
from pathlib import Path
from collections import Counter
IDS={'MSFT':'0000789019','META':'0001326801','GOOGL':'0001652044','AMZN':'0001018724'}
def iso(y,m,last=False):
    return dt.date(y,m,calendar.monthrange(y,m)[1] if last else 1).isoformat()
def build(folder):
    out=[]
    for ticker,cik in IDS.items():
        raw=json.loads((folder/(ticker+'.json')).read_text(encoding='utf-8-sig'))
        assert int(raw['cik'])==int(cik)
        facts=raw['facts']['us-gaap']
        fields=dict(cap=['PaymentsToAcquirePropertyPlantAndEquipment'] if ticker!='AMZN' else ['PaymentsToAcquireProductiveAssets'],ocf=['NetCashProvidedByUsedInOperatingActivities'],rev=['RevenueFromContractWithCustomerExcludingAssessedTax','Revenues'],op=['OperatingIncomeLoss'])
        def entries(tags,a,b):
            for k in tags:
                for r in facts.get(k,{}).get('units',{}).get('USD',[]):
                    if r.get('start')==a and r.get('end')==b and r['form'] in ['10-Q','10-K'] and b<=r['filed']<='2026-12-22' and (dt.date.fromisoformat(r['filed'])-dt.date.fromisoformat(b)).days<91:
                        assert r['val']%1000000==0
                        yield dict(start=a,end=b,tag=k,v=r['val']//1000000,filed=r['filed'],form=r['form'],acc=r['accn'],url='https://www.sec.gov/Archives/edgar/data/'+str(int(cik))+'/'+r['accn'].replace('-','')+'/'+r['accn']+'-index.html')
        for n in range(19):
            y=2022+n//4;q=n%4+1;m=q*3
            a=iso(y,m-2);b=iso(y,m,True)
            fy=iso(y-int(m<7),7) if ticker=='MSFT' else iso(y,1)
            prev=(dt.date.fromisoformat(a)-dt.timedelta(days=1)).isoformat()
            refs={};values={}
            for field,tags in fields.items():
                candidates=[[r] for r in entries(tags,a,b)]
                if a!=fy:
                    for full in entries(tags,fy,b):
                        for part in entries(tags,fy,prev):
                            if full['filed']>=part['filed']:candidates.append([full,part])
                if not candidates:
                    print('MISSING',ticker,y,q,field);continue
                candidates.sort(key=lambda rr:(rr[0]['filed'],len(rr),rr[-1]['filed']))
                def value(rr):return rr[0]['v']-(rr[1]['v'] if len(rr)>1 else 0)
                if len(set(value(rr) for rr in candidates))>1:print('review',ticker,y,q,field,[(rr[0]['tag'],value(rr)) for rr in candidates])
                refs[field]=candidates[0];values[field]=value(candidates[0])
            if len(values)<4:continue
            filing=max(a['filed'] for chain in refs.values() for a in chain)
            out.append(dict(ticker=ticker,cik=cik,period=f'{y}Q{q}',end=b,filed=filing,**values,refs=refs))
    return out
if __name__=='__main__':
    path=Path(sys.argv[1]);data=build(path)
    print('n',len(data))
    for r in data:
        if r['period'].endswith('Q3'): print(r['ticker'],r['period'],r['filed'],r['cap'],r['ocf'],r['rev'],r['op'])
    (path/'panel8.json').write_text(json.dumps(data,ensure_ascii=False),encoding='utf8')

