from assemble import *
from audio11 import stamp,to_srt
import csv
d=[rd(f'clips/{i:02}.json')for i in range(1,43)]
breaks={'1.1':'道格拉斯','3.7':'人工智能','6.6':'接下来','6.10':'说中了','9.7':'开源项目','9.10':'下周的','11.0':'想法，','11.3':'错题里','12.2':'人工智能','12.5':'一倍后','14.5':'每周挑一份财报，','14.7':'采用的','18.0':'补丁，','19.7':'忍住','20.7':'自己','21.4':'年报','22.4':'面粉钱','23.0':'失业了，','23.3':'表现出','24.0':'课题，','26.0':'财报表格','28.3':'那些','29.3':'衡量','29.4':'工具，','29.6':'误读，','31.4':'这招','32.7':'吓人，','33.5':'一个先说','33.8':'会不会','34.4':'对不上，'}
breaks.update({'35.3':'容错率','36.1':'许华哲','36.5':'一遍的坑，','36.7':'知道','40.3':'那些','41.5':'里的','42.8':'愿意'})
for n,x in enumerate(d,1):
 c=x['cues']
 if n==14:
  t=c[5][2].replace('\n','')+c[6][2].replace('\n','');a=t.index('让新人')
  c[5][2]=t[:a];c[6][2]=t[a:].replace('数字，','数字，\n');c[5][1]-=900;c[6][0]=c[5][1]
 for i,z in enumerate(c):
  t=z[2].replace('\n','')
  if (a:=breaks.get(f'{n}.{i}')):
   assert a in t,(n,t,a)
   k=t.index(a)+len(a);z[2]=t[:k]+'\n'+t[k:]
  if max(map(len,z[2].splitlines()))>15:print(n,i,z[2])
  assert z[1]-z[0]>900
 assert ''.join(z[2].replace('\n','') for z in c)==x['script']
 wt(v/x['srt'],to_srt(c))
 x['cover']=f"03_竖版封面/{n:02}-{x['key']}.png"
 x['name']=x['num']+'  '+x['title']+'？'
 if n<=34:x['post']=x['caption']+'\n'+' / '.join(z['person']+' · '+z['show'].split(' · ')[0]+' '+z['time'] for z in x['sources'])+'\n'+' '.join('#'+t for t in x['tags'].split())
 if n<=6 or n in [39,42]:x['film']=f"04_节奏样片/{n:02}-{x['key']}.mp4"
js(w/'ready.json',d)
with (v/'口播与出处.csv').open('w',newline='',encoding='utf-8-sig')as o:
 cw=csv.writer(o);cw.writerow(['序号','标题','试音时长秒','口播稿（含作者转述与评论）','发布简介','置顶问题','参考原片与时间','文字出处','字幕文件'])
 for a in d:cw.writerow([a['num'],a['title'],a['ms']/1000,a['script'],a['post'],a['comment'],' | '.join(s['link']for s in a['sources']),' | '.join(s['source']for s in a['sources']),a['srt']])
print('ready',len(d),len([z for a in d for z in a['cues']]))

