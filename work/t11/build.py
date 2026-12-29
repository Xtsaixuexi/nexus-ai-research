from assemble import *
import csv
d=rd('both.json');ds=rd('ready.json')
assert len({q['key'] for q in ds})==42
for a in ds:
 if a['num']=='37':a['title']='搜索之前，你会先写下答案吗'
 if a['num']=='41':a['title']='早上为什么起床，夜里为何能安睡'
 if a['num']=='38':a['title']='同学又发论文了，我今晚做什么'
 a['name']=a['num']+' '+a['title']+'？'
def raw(n):return (w/n).read_text(encoding='utf-8-sig')
html=raw('shell.html').replace('@@DATA@@',json.dumps(d|dict(stories=ds),ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c')).replace('@@REC@@',raw('record.js')).replace('@@APP@@',raw('main.js')+'\n'+raw('score.js'))
wt(v/'录音与寄语Benchmark.html',html)
with (v/'口播与出处.csv').open('w',newline='',encoding='utf-8-sig')as o:
 cw=csv.writer(o);cw.writerow(['序号','标题','试音时长秒','口播稿（含作者转述与评论）','发布简介','置顶问题','参考原片与时间','文字出处','字幕文件'])
 for a in ds:cw.writerow([a['num'],a['title']+'？',a['ms']/1000,a['script'],a['post'],a['comment'],' | '.join(s['link']for s in a['sources']),' | '.join(s['source']for s in a['sources']),a['srt']])
print(len(html),sum(len(x['cues']) for x in ds),min(a['ms']for a in ds),max(a['ms']for a in ds))
for i,x in enumerate(d['eval']):
 if x['rank']!=x['vRank']:print(x['q'],x['rank'],x['vRank'])
for x in d['rows']:
 if x['key']in ['N05','N06','N08','N24','N29']:print(x['source'],x['video'])
