"""Offline export and integrity checks for the reviewed episode index."""
import csv, io, re
from pathlib import Path
from collections import Counter
from datetime import date
from urllib.parse import urlsplit
import interviews,refresh
FILE=Path(__file__).resolve().parent.parent/'AI访谈视频清单.csv'
def text(t):
    h,r=divmod(t,3600)
    return (str(h)+':' if h else '')+f'{r//60:02}:{r%60:02}' if t else ''
def csv_string(a=None):
    a=a or interviews.data()
    v=refresh.load('value.json')
    f=io.StringIO(newline='')
    writer=csv.writer(f,lineterminator='\r\n')
    writer.writerow(['日期','语言','访谈节目','主持或采访','嘉宾','主题','问题','章节提示','首选定位','直接观看','YouTube 正片','哔哩哔哩视频','原始出处','核对线索','视频标题','频道','核对状态','音频备用','可动手验证的问题','档案编号'])
    names=lambda ids:'、'.join(a['names'][k] for k in ids)
    for t in a['entries']:
        if not t['videos']:continue
        m={x['site']:x['url'] for x in t['videos']}
        first=t['videos'][0]
        writer.writerow([t['date'],t['lang'],t['show'],names(t['hosts']),names(t['guests']),v['ideas'][v['ratings'][t['id']][0]][0],
           t['q'],t['cue'],text(first['sec']),first['start'],m.get('YouTube',''),m.get('哔哩哔哩',''),t['url'],first['via'],next((x.get('title','') for x in t['videos'] if x.get('title')),''),next((x.get('channel','') for x in t['videos'] if x.get('channel')),''),' / '.join(x['check'] for x in t['videos']),first.get('fallback',''),t['ask'],t['id']])
    return f.getvalue()
def validate():
    a=interviews.data();used=set()
    for t in a['entries']:
        for v in t['videos']:
            u=v['url'];s=v['sec']
            if u in used or not re.fullmatch(r'https://www\.(?:youtube\.com/watch\?v=[\w-]{11}|bilibili\.com/video/BV[\w]+/?)',u):raise ValueError(u)
            if s<0 or v['start']!=u+('&t='+str(s)+'s' if s else ''):raise ValueError(t['id'])
            used.add(u)
    keys={x['id'] for x in a['entries']}
    for name,lead,tag,note,q,ids,dt,url,txt,verdict in refresh.load('history.json'):
        if not (lead in ids.split() and set(ids.split())<=keys and refresh.safeurl(url)):raise ValueError(name)
        actual=[next(x['date'] for x in a['entries'] if x['id']==j) for j in ids.split()]
        if actual!=sorted(actual):raise ValueError('对读时间线异常 '+name)
    if FILE.read_bytes()!=csv_string().encode('utf-8-sig'):raise ValueError('视频清单没有同步')
    print('访谈',len(keys),'期，视频覆盖',sum(bool(t['videos']) for t in a['entries']),'期，视频入口',len(used),'个')
if __name__=='__main__':
    FILE.write_bytes(csv_string().encode('utf-8-sig'))
    validate()

