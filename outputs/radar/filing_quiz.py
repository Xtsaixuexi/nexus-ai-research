"""Questions are closed-world. Only the 10-K and 10-Q records in panel8 count.
CLI: python radar/filing_quiz.py [completed_csv]"""
import csv,io,json,sys
from pathlib import Path
from collections import Counter
from datetime import date
ROOT=Path(__file__).resolve().parent
OUT=ROOT.parent
FIELDS={'cap':'现金流量表购建物业及设备支出（正数）','rev':'营业收入','ocf':'经营现金流净额','op':'营业利润'}
def load(n):return json.loads((ROOT/n).read_text(encoding='utf-8-sig'))
def questions():
    rows=[]
    for c in load('cards8.json'):
        d=date.fromisoformat(c['date'])
        # All anchors in this snapshot fall between quarter ends.
        q=(d.month-1)//3;period=str(d.year-(q==0))+'Q'+str(q or 4)
        for t in load('panel8.json'):
            if t['period']!=period:continue
            assert t['end']<c['date']
            for k,label in FIELDS.items():
                items=t['refs'][k]
                ok=max(r['filed'] for r in items)<=c['date']
                id=c['id']+'-'+t['ticker']+'-'+k
                prompt=f"截至 {c['date']}，仅凭样本内已提交的 SEC 10-Q / 10-K，能否确定 {t['ticker']} 自然季 {period} 的单季{label}？若能请填百万美元整数及所需文件编号，否则填未披露并留空数值和文件。"
                rows.append([id,c['date'],c['person'],t['ticker'],period,k,prompt,'已披露' if ok else '未披露',str(t[k]) if ok else '', '|'.join(i['acc'] for i in items) if ok else ''])
    return rows
def dump(rows):
    buf=io.StringIO(newline='');wr=csv.writer(buf)
    wr.writerow(['ID','查询日','节目嘉宾','公司','目标自然季','指标','问题','状态','百万美元','文件编号'])
    wr.writerows(rows)
    return buf.getvalue().encode('utf-8-sig')
def files():
    rows=questions()
    return {OUT/'时点测试题.csv':dump([x[:7]+['','',''] for x in rows]),OUT/'时点测试答案.csv':dump(rows)}
def score(file):
    g={x[0]:x for x in questions()}
    with Path(file).open(encoding='utf-8-sig',newline='') as f:res=list(csv.DictReader(f))
    if len(res)!=len(g) or set(x['ID'] for x in res)!=set(g):raise ValueError('题号有缺失、额外项或重复')
    status=correct=leak=0
    for a in res:
        row=g[a['ID']];v=a['百万美元'].strip();doc=a['文件编号'].strip()
        ok=a['状态'].strip()==row[7]
        status+=ok
        correct+=ok and v==row[8] and sorted(h.strip() for h in doc.split('|'))==sorted(row[9].split('|'))
        leak+=int(row[7]=='未披露' and bool(v or doc or a['状态'].strip()=='已披露'))
    return dict(total=len(g),status=status,strict=correct,early_disclosures=leak)
if __name__=='__main__':
    if len(sys.argv)>1:print(score(sys.argv[1]))
    else:
        for f,b in files().items():f.write_bytes(b)
        print(Counter(t[7] for t in questions()),score(OUT/'时点测试答案.csv'))
        print(Counter(t[1] for t in questions() if t[7]=='未披露'))

