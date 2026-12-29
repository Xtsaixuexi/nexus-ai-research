from assemble import *
from collections import Counter
import csv
cache=w.parent/'b9'
sys.path.insert(0,str(cache/'deps'));sys.path.insert(0,str(w.parent.parent/'outputs/radar'))
from financebench import Encoder
import numpy as np
names='哈萨比斯 埃丝特·佩雷尔 阿克拉姆·阿瓦德 吉娜·雷蒙多 李飞飞 马斯克 文希亚娜·博什内 萨尔曼·可汗 吴恩达 穆斯塔法·苏莱曼 约书亚·本吉奥 肖尔托·道格拉斯 皮查伊 贝索斯 迈克尔·莱文 哈萨比斯 弗朗索瓦·肖莱 理查德·萨顿 比尔·阿克曼 陶哲轩 迈克尔·尼尔森 伊利亚·苏茨克维 陶哲轩 黄仁勋 黄仁勋 诺姆·沙泽尔 扎克伯格 克利夫·阿斯内斯 纳德拉 玛丽·迈尔斯 黄仁勋 达里奥·阿莫代伊 迪伦·帕特尔 凯特琳·埃利奥特'.split()
ids={x['key']:x['num']for x in rd('ready.json')}
new=rd('newquotes.json');ds=rd('../t10/deck.json')
assert len(names)==len(ds)
for x in new:
 if x['key']=='N24':x['cn']='皮查伊'
 if x['key']=='N03':x['anchor']='要留时间给自己'
 if x['key']=='N04':x['anchor']='社会磁场'
 if x['key']=='N02':x['anchor']='把自我放低一点'
 if x['key']=='N01':x['anchor']='人生的容错率'
 x['level']='同场视频' if x['video'] else '仅文字'
 if x['key']=='N14':x['level']='段落入口'
 x['num']=ids.get(x['key'],'')
for d,cn in zip(ds,names):
 k=d['key'];theme='给年轻人的话' if k in ['E01','E05','E07','E04','W01']else '人生哲学' if k in ['P01','P02','W05','G05','F04','E08','E06','W02','W04','W06','W07','X02']else '共鸣与鼓励' if k in ['E02','E03','X01','W03']else '未来与选择'
 new.append(dict(key=k,person=d['person'],cn=cn,year=int(d['date'][:4]),occasion=d['show'],source=d['source'],video=d['link'],quote=d['en'],zh=d['zh'],ask=d['question'],context=d['headline'],theme=theme,lang='英文',anchor=d['time'],level='原话时段',num=ids.get(k,'')))
assert len(set(x['key']for x in new))==67
assert all(x['quote'] and x['source'].startswith('https://')and len(x['quote'].split())<=25 for x in new)
assert len(set(r['video'].split('&')[0] for r in new if r['video']))==63
print('people',len(set(x['person']for x in new)),Counter(x['year']for x in new),Counter(x['theme']for x in new))
keys=[x['key'] for x in new]
probes=rd('probes.json')
model=Encoder('zh',cache,4)
V=model.encode([x['zh']for x in new],False,False)[0]
Q=model.encode([x['q']for x in probes],True,False)[0]
S=Q@V.T;M=V@V.T
assert S.shape==(12,67)and M.shape==(67,67)
for i,x in enumerate(new):
 x['near']=[[keys[j],round(float(M[i,j]),4)]for j in np.argsort(-M[i],kind='stable') if new[j]['person']!=x['person']][:3]
def csvwrite(n,rows):
 with (v/n).open('w',encoding='utf-8-sig',newline='')as f:csv.writer(f).writerows(rows)
res=[['题号','类别','情境','事前参考','名次','编号','姓名','中文','BGE 余弦','符合参考','选取理由']]
for i,a in enumerate(probes):
 a['hits']=[[keys[j],round(float(S[i,j]),5)] for j in np.argsort(-S[i],kind='stable')]
 a['rank']=min(r+1 for r,(k,u)in enumerate(a['hits']) if k in a['targets'])
 for j,(k,score) in enumerate(a['hits'],1):
  x=new[keys.index(k)]
  res.append([i+1,a['theme'],a['q'],' '.join(a['targets']),j,k,x['cn'],x['zh'],score,k in a['targets'],a['why']])
print('ranks',[x['rank'] for x in probes])
cols='key theme cn person year occasion zh quote lang context ask level anchor video source num'.split()
csvwrite('寄语证据库.csv',[['编号','主题','中文名','姓名','年份','场合','中文原句或译文','原语节选','原语','语境或编辑标题','编辑追问','定位级别','文本定位词或时间','同场视频','文字出处','试音编号']]+[[a[x] for x in cols]for a in new])
csvwrite('寄语检索全量结果.csv',res)
js(w/'bench.json',{'rows':new,'eval':probes})
