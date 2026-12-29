from assemble import *
def patch(file,a,b):
 p=w/file;s=p.read_text(encoding='utf-8-sig');assert a in s,a;wt(p,s.replace(a,b))
patch('edit.py','range(1,35)','range(1,43)')
patch('edit.py','for n,x in enumerate(d,1):',"""breaks.update({'35.3':'容错率','36.1':'许华哲','36.5':'一遍的坑，','36.7':'知道','40.3':'那些','41.5':'里的','42.8':'愿意'})
for n,x in enumerate(d,1):""")
patch('edit.py'," x['post']=x['caption']"," if n<=34:x['post']=x['caption']")
patch('edit.py','if n<=6:',"if n<=6 or n in [39,42]:")
patch('design.cjs'," }else return extra(", " }else if(k.startsWith('N'))return require('./bonus-art.cjs')(k,0,I,A,B);else return extra(")
patch('design.cjs','function design(r,s,cue=-1){',"""heads.push('选错了一次|耽误一辈子？','不署你的名|你还会做吗？','先别搜|你怎么想？','同学又发论文|我今晚做什么','拿掉成绩|还剩下什么？','信心是从|哪里来的？','早上为何起床|夜里为何安睡','收到拒信|先做什么？')
function design(r,s,cue=-1){""")
patch('design.cjs','/ 34','/ 42')
patch('shots.cjs','d.slice(0,6)){','d.filter(c=>c.film)){')
patch('shots.cjs','[0,1,5,6]','[38,41,34,0]')

