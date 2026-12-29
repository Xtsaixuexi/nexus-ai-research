"""Build the local finance desk and auditable exports from frozen public data."""
from pathlib import Path
import csv,io,json,math
import refresh as r
from paper_lab import csvout
ROOT=Path(__file__).resolve().parent.parent
FILE=ROOT/'AI金融访谈研究台.html'
def payload():
    a=r.load('interviews.json')
    names=lambda ids:'、'.join(a['names'][n] for n in ids)
    gaps={x['id']:x for x in r.load('gaps.json')}
    rows=[]
    for t in a['entries']:
        vs=t['videos'];g=gaps.get(t['id'],{})
        rows.append(dict(id=t['id'],guests=names(t['guests']),host=names(t['hosts']),date=t['date'],show=t['show'],title=t['q'],cue=t['cue'],angle=t['ask'],
            source=t['url'],type=t['kind'],note=g.get('note',vs[0]['check'] if vs else '暂未核到原片'),proof=g.get('source',''),finance=False,
            start=vs[0]['start'] if vs else '',sec=vs[0]['sec'] if vs else None,
            links=[(v['site'],v['url']) for v in vs]))
    for i,t in enumerate(r.load('videos.json')):
        rows.append(dict(id='fin'+str(i),guests=t['guests'],host='',date=t['date'],show=t['show'],title=t['title'],cue=t['cue'],angle=t['angle'],source=t['source'],type=t['type'],note=t['limit'],proof='',finance=True,
            start=t['url']+('&t='+str(t['start'])+'s' if t['start'] else ''),sec=t['start'],links=[('YouTube',t['url'])]))
    rows.sort(key=lambda t:t['date'],reverse=True)
    return dict(episodes=rows,cards=r.load('cards8.json'),studies=r.load('studies.json'),panel=r.load('panel8.json'),lab=r.load('financebench.json'),quotes=r.load('quotes_yt.json'))
def exports(d):
    result={}
    def output(filename,rows):
        result[ROOT/(filename+'.csv')]=csvout(rows)
    output('访谈视频总索引',[['节目日期','专题','嘉宾','主持或采访','节目','类型','标题或研究问题','优先观看','YouTube','哔哩哔哩','章节线索','原站或相关材料','核对补充','核查情况或边界','可验证问题','编号']]+[
        [t['date'],'金融专题' if t['finance'] else '原访谈库',t['guests'],t['host'],t['show'],t['type'],t['title'],t['start'],dict(t['links']).get('YouTube'),dict(t['links']).get('哔哩哔哩'),t['cue'],t['source'],t['proof'],t['note'],t['angle'],t['id']] for t in sorted(d['episodes'],key=lambda x:0 if x['finance'] else 1)])
    output('双语叠屏出处',[['海报','嘉宾','节目日期','位置','性质','中文','英文','原片','对话章节或片头','文字出处','截图读取起点秒','截图读取终点秒','帧附近视频','研究限定']]+[
        [c['file'],c['person'],c['date'],i+1,'原文节选与翻译' if c['pure'] or not i else '编者研究笔记',*z['caption'],c['url'],c['url']+('&t='+str(c['sec'])+'s' if c['sec'] else ''),c['source'],z['fromSec'],z['toSec'],c['url']+'&t='+str(math.floor(z['fromSec']))+'s',c['note']] for c in d['cards'] for i,z in enumerate(c['shots'])])
    output('金融论文与报告',[['日期','来源','方向','标题','来源链接','披露口径','局限','小实验']]+[[t[k] for k in ('date','org','category','title','url','data','limit','test')] for t in d['studies']])
    output('四家公司季度财报',[['代码','自然季度','截止日期','四项齐备日','收入 百万美元','营业利润 百万美元','经营现金流 百万美元','现金购建支出 百万美元','经营现金流减购建支出 百万美元','营业利润率 %','购建支出占收入 %','文件','购建支出标签','购建口径','差额用前季文件']]+[
        [t['ticker'],t['period'],t['end'],t['filed'],t['rev'],t['op'],t['ocf'],t['cap'],t['ocf']-t['cap'],round(t['op']*100/t['rev'],4),round(t['cap']*100/t['rev'],4),t['refs']['cap'][0]['url'],t['refs']['cap'][0]['tag'],'直接' if len(t['refs']['cap'])==1 else '累计值相减',t['refs']['cap'][1]['url'] if len(t['refs']['cap'])>1 else ''] for t in d['panel']])
    output('财报取数明细',[['公司','自然季度','指标','结果 百万美元','计算符号','原表值 百万美元','期间起','期间止','申报日','类型','XBRL 标签','文件编号','SEC 文件']]+[
        [t['ticker'],t['period'],field,t[field],1 if not i else -1,x['v'],x['start'],x['end'],x['filed'],x['form'],x['tag'],x['acc'],x['url']]for t in d['panel'] for field,xs in t['refs'].items() for i,x in enumerate(xs)])
    return result
def render(d):
    return r.read('finance.html').replace('@@CSS@@',r.read('finance.css')).replace('@@JS@@',r.read('finance.js')).replace('@@DATA@@',r.pack(d))
def save():
    d=payload()
    for p,b in exports(d).items():p.write_bytes(b)
    FILE.write_text(render(d),encoding='utf8')
    print(len(d['episodes']),sum(bool(t['links']) for t in d['episodes']),sum(len(t['links']) for t in d['episodes']))
if __name__=='__main__':save()

