from list import *
import re,datetime as dt,csv,math,collections
import gallery
v=w.parent/'v10'
def norm(t):
 return re.sub(r'[^a-z0-9]','',t.lower())
def tm(t):
 t=int(t);return f'{t//3600:02}:{(t//60)%60:02}:{t%60:02}'
def loadstr(f):return f.read_text(encoding="utf-8-sig")
def put(f,s):f.write_text(s,encoding='utf8')
def texts(f):return loadstr(w/(f+'.txt')).strip().split('\n\n')
def newlines(sec,ix,cn):
 return [cn[n]+'/'+x.split('/')[1] for n,x in enumerate(sec)]
correction={
'G02':('1356','''一旦通用人工智能诞生，/Once AGI is built,
我想用它做的，/what I’d like to use it for
是试着去理解/is to try and use it to understand
现实世界的本质。/the fundamental nature of reality.'''),
'G01':('0136','''更该问的是，/But rather,
我们会选择成为什么样的人？/what do we choose to become
当我们不必再工作/when we no longer have to work
来维持生计的时候。/just to survive?'''),
'W04':('2345','''有些问题，你真的能解决，/You can literally solve problems
只要你把眼光放长远。/if you think long-term,
这些问题，原本根本无解，/that are impossible to solve
如果你只看眼前的话。/if you think short-term.'''),
'W06':('0246','''可从长远看，/But in the long run,
亲自探索和发现的过程，/the process of discovering it yourself,
我们究竟愿意/how much of that
放弃其中的多少？/are we willing to give up?'''),
'E01':('0246','''你得时刻留意，/You always have to keep
看看有没有机会，/an eye on opportunities
让你去做那些/for things that you
过去做不到的事。/wouldn’t be able to do before.'''),
'E02':('0246','''说来也怪，/Funnily enough,
卡在难题上的那段时间，/spending time stuck
竟然至关重要。/is incredibly important.
以前我只觉得这事烦人。/That used to just be annoying.'''),
'E08':('1356','''我们没在争论。/We’re not arguing.
我们只是在试着/We’re trying to share
把各自不同的思路/our different ways of thinking
分享给对方。/with each other.'''),
'X01':('0246','''卓越源于品格。/Greatness comes from character.
品格不是靠聪明/And character isn’t formed
就能塑造出来的。/out of smart people.
它是人在苦难中磨出来的。/It’s formed out of people who suffered.'''),
'W02':('1356','''我觉得，用输赢/I think winning
来看这件事，角度就错了。/is the wrong way to look at it
毕竟，我们正在做的事/given how important and consequential
如此重要，影响如此深远。/what it is we’re building.'''),
'W07':('0136','''正因如此，/And as a result,
很多投资其实是投机，/many investments are speculations
因为实在很难/because it’s really very difficult
预测未来。/to predict the future.'''),
'X02':('01346','''我认为，我们需要理解智能，/I think we need to understand intelligence,
理解意识。/understand consciousness.
我的意思是，有些问题很根本。/I mean there are some fundamental questions
什么是思想？/of what is thought,
什么是情感？/what is emotion?''')}
def rows():
 ds=[]
 for block in texts('text')+texts('plus')+texts('fin'):
  h,*lines=block.splitlines()
  k,topic,title,idx,q=h.split('|')
  if k in correction:
   idx,txt=correction[k];lines=txt.splitlines()
  if k=='W04':
   lines=newlines(lines,idx,['有些问题，你的确能解决，','只要你把眼光放长远。','同样的问题，若只看短期，','就根本无解。'])
  if k=='G01':
   lines=newlines(lines,idx,['更该问的是，','我们会选择成为什么样的人，','当我们不再需要','为了生存而工作时？'])
  if k=='P02':lines[4]='人若没有一份有意义的工作，/Without purposeful work,'
  if k=='E03':
   q='什么样的实验结果会让你继续排查代码，什么样的结果会让你放弃假设？'
   lines=newlines(lines,idx,['从全局出发形成的信念，','会支撑你走下去，','哪怕实验结果','与你的判断相悖。'])
  if k=='X01':q='Welltower 在年报中引用了这段话。把挫折写成成长经历时，哪些实际改变能支撑这种说法？'
  if k=='E04':lines=newlines(lines,idx,['这些尝试大多会失败。','但如果你试上一百种办法，','一千种，甚至一百万种，','说不定就能做出','了不起的发现。'])
  if k=='W01':lines=newlines(lines,idx,['一个人没走过','我走的那条路，','并不意味着','他就成不了优秀的数学家。'])
  if k=='W03':lines=newlines(lines,idx,['我们的人生阅历，','承受痛苦的能力，','还有我们的决心，','这些和智力','是不同的概念。'])
  if k=='G07':lines=newlines(lines,idx,['也许最有诗意的用法，','就是借助人工智能，','去增进人的智慧，','也就是所谓的 HI，','去激发人的潜能，','让人更清楚自己为何努力。'])
  if k=='G03':lines=newlines(lines,idx,['只有让人人','都能用上人工智能，','我们才能确保','这份财富惠及','社会的每一个角落。'])
  if k=='E07':lines=newlines(lines,idx,['哪些难题、哪些领域，','忽然有了突破口？','你要为这样的世界','做好准备。'])
  d=read(w/(k+'.json'))
  z=[x.split('/') for x in lines]
  assert all(len(x)==2 for x in z) and len(idx)==len(z),(k,idx,z)
  zh=''.join(x[0] for x in z);en=' '.join(x[1] for x in z)
  assert norm(en) in norm(d['en']),(k,en,d['en'])
  assert len(en.split())<=25,(k,len(en.split()))
  assert len(set(idx))==len(idx) and sorted(idx)==list(idx),k
  fr={f['jpg'].split('_')[1][0]:f for f in d['frames']}
  if k in ['G06','P01','P03']:
   extra=read(w/(k+'a.json'))['frames']
   if k=='G06':fr={str(i):r for i,r in enumerate(extra)};idx='24678'
   if k=='P03':fr={str(i):r for i,r in enumerate(extra)};idx='02478'
   if k=='P01':fr['0']=extra[4]
  if k=='E02':idx='1246'
  if k=='E06':idx='2346'
  if k=='F04':idx='2456'
  if k=='P03':
   extra=read(w/'P03b.json')['frames'];fr={str(i):r for i,r in enumerate(extra)};idx='12456'
  choices=read(w/'choices.json')
  if k in choices:
   extra=read(w/(k+'h.json'))['frames']
   fr={chr(48+int(f['jpg'].split('_')[1].split('.')[0])):f for f in extra};idx=choices[k]
   assert len(idx)==len(z)
  a=d['align']
  t=a['begin'] if k!='X01' else 2281
  sec=int(t)-3
  shots=[]
  for n,j in enumerate(idx):
   f=fr[j]
   assert t-0.55<=f['at']<=a['end']+0.6 and f['stop']-f['at']<2,(k,f)
   shots.append({'frame':f['jpg'][:-4],'fromSec':f['at'],'toSec':f['stop'],'caption':z[n]})
  person=d['person'];show=d['show'];kind='演讲' if '演讲' in show else '访谈'
  show=show.replace('TED 演讲','TED').replace('TED 对谈','TED').replace('Intersections 对谈','Intersections')
  src=d['source']
  if k=='X01':src='https://www.sec.gov/Archives/edgar/data/766704/000119312524093934/d795825dars.pdf#page=4'
  if k[0]=='F':file=read(v/'radar/cards8.json')[int(k[-1])-1]['file'];folder='金融访谈叠屏'
  else:file=k+'-'+re.sub('[^a-zA-Z]','',person.replace('ç','c'))+'.png';folder='双语访谈叠屏'
  link=d['url'].split('&')[0]+'&t='+str(sec)+'s'
  ds.append(dict(key=k,topic=topic,headline=title,person=person,show=show,date=d['date'],link=link,url=d['url'],source=src,src=folder+'/'+file,en=en,zh=zh,time=tm(t),end=tm(math.ceil(a['end'])),sec=sec,question=q,kind=kind,lines=z,shots=shots,program=d['title'].removesuffix(' - YouTube')))
 priority=['G02','P01','G01','P02','G06','X02','P03','G07','G03','G05','G04','E07','W05','W04','W06','W02','E06','E08','W07','W01','E02','E03','E01','X01','W03','E04','E05']
 ds.sort(key=lambda r:priority.index(r['key']) if r['key'] in priority else 80)
 assert len(ds)==len(set(x['url'] for x in ds))==34
 return ds
def export(rs):
 new('deck.json',rs)
 print(len(rs),'videos',len(set(r['person'] for r in rs)),'people',sum(len(r['shots']) for r in rs),'shots',collections.Counter(r['topic'] for r in rs))
 with (v/'访谈原话与视频.csv').open('w',encoding='utf-8-sig',newline='')as file:
  wr=csv.writer(file);wr.writerow(['编号','主题','标题（编者）','发言人','形式','节目或演讲','日期','视频标题','原话约始','原话约止','原片定位（前留3秒）','原视频','文字稿或引文出处','英文连续节选','中文翻译','延伸问题（编者）','画面读取时间（秒）','长图路径'])
  for r in rs:wr.writerow([r[y] for y in 'key topic headline person kind show date program time end link url source en zh question'.split()]+[' / '.join(str(s['fromSec']) for s in r['shots']),r['src']])
 gallery.build(v,rs)
if __name__=='__main__':export(rows())
