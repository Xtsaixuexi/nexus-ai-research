from get import *
import glob
p=sorted((W/'fx').glob('*.json'),reverse=True)
rows=[]
for f in p:
 d=json.loads(f.read_text(encoding='utf8')).get('tweet')
 if not d:continue
 a=d['author']['screen_name'];k=f.stem;l=d['text'].replace('\n',' ')
 rows.append((k,a,d.get('likes'),d.get('views'),str(d.get('replying_to_status')or (d.get('quote')or{}).get('id')or'')[-5:] or '-',l,d))
for i,(k,a,b,v,r,t,d)in enumerate(rows):
 if len(sys.argv)<2:print(k[-6:],a,b,v,r,t[:65])
 elif k[-6:] in sys.argv:print(k,a,b,v,r,t[:1000],'\n',d.get('article',{}).get('title',''))
