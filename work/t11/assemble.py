from pathlib import Path
import json,re,sys
w=Path(__file__).parent.resolve();v=w.parent/'v11'/'抖音思考短片';v.mkdir(parents=True,exist_ok=True)
rd=lambda f:json.loads((w/f).read_text(encoding='utf-8-sig'))
def wt(path,s):path.parent.mkdir(parents=True,exist_ok=True);path.write_text(s,encoding='utf8')
def js(path,d):wt(path,json.dumps(d,ensure_ascii=False,indent=1))
lookup={a['key']:a for a in rd('../t10/deck.json')}
cards={r['key']:r for t in ['main','more','ideas','next'] for r in rd(t+'.json')}
order='E07 F05 P01 W04 F06 W01 G06 E03 G01 W03 E04 G02 F02 P02 E02 X01 G07 W06 F01 P03 F03 G03 W05 E01 E05 F04 G04 G05 W02 E06 E08 W07 X02 F07'.split()
assert set(order)==set(lookup)==set(cards) and len(cards)==34
def clean(r):
 s=r['script'].replace('资源更充裕时，人们能表现出','人们能表现出').replace('猜测写下来，先别公开。','猜测写下来。').replace('要我说，先把那三个错例摊开。','先把那三个错例摊开来看。').replace('像一个人','像一个人').replace('想象一下，走到楼梯口','想象一下，到了楼梯口').replace('下周那一小时','下周的那一小时').replace('她她','她')
 if r['key']=='P01':s=s.replace('如果有个聊天对象，你说错了话，随时都能让它重答。','跟机器聊天，回答不满意，可以让它重答。')
 if r['key']=='F05':s=s.replace('你能撑十二个月。','假如没有其他资金，你能撑十二个月。')
 if r['key']=='E07':s=s.replace('我想到一个人就能试的项目。','我想到一个点子，一个人就能试。').replace('先别看结果，写清楚什么才算兑现。','先把结果遮住，写清楚什么才算兑现。')
 if r['key']=='G02':s=s.replace('谁来判它对错','谁来验证').replace('绳长翻倍','绳子加长一倍')
 if r['key']=='E08':s=s.replace('理查德·萨顿觉得大有用处，主持人却更想知道人类有何独特之处。','理查德·萨顿和主持人聊到，研究动物能不能帮助我们理解人。')
 if r['key']=='X02':s=s.replace('一个先说“我想一个人静一静”，另一个先说','一个先说“我想一个人静一静”。另一个先说')
 if r['key']=='W06':s=s.replace('迈克尔·莱文担心，直接拿到答案，也许会错过自己探索时原本能发现的东西。','迈克尔·莱文问，亲自探索和发现的过程，我们愿意放弃多少？')
 if r['key']=='E01':s=s.replace('租卡','租显卡')
 return s
def assemble():
 out=[]
 for no,k in enumerate(order,1):
  x=cards[k];s=clean(x);x['script']=s
  d=lookup[k]
  x.update(num=f'{no:02}',topic=d['topic'],tags=x.get('tags',{'看向未来':'人工智能 未来思考 科技访谈','给自己打气':'科研日常 自我成长 人工智能','值得深思':'独立思考 人工智能 科技访谈','商业与选择':'AI商业 财报研究 创业思考'}[d['topic']]),sources=[{m:q[m]for m in 'key date person show link source time kind'.split()}for q in ([lookup['W04'],d]if k=='F05' else [d])])
  lines=re.findall(r'[^。！？，]*?(?:[。！？]|$)',s) if False else re.findall(r'[^。！？]+(?:[。！？]|$)',s)
  assert ''.join(lines)==s
  x['lines']=lines
  out.append(x)
 js(w/'story.json',out)
 return out
if __name__=='__main__':assemble()
