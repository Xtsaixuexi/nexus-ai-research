import json,base64,csv, re, pathlib
from pathlib import Path
w=Path('work/x13')
out=Path('work/x13/release/观点帖工作室')
out.mkdir(exist_ok=True,parents=True)
def put(s):return json.dumps(s,ensure_ascii=False,separators=(',',':')).replace('</','<\\/')
def load(path):return json.loads(Path('work/'+path).read_text(encoding='utf-8-sig'))
rows=load('t11/both.json')['rows']
lookup={r['key']:r for r in rows}
ready=load('t11/ready.json')
frames={x['key']:x['shots'][0]['frame'] for x in load('t10/deck.json')}
frames.update(G05='G05_6',F02='F02_3',W05='W05_6')
def text(p):return (w/p).read_text(encoding='utf-8-sig')
def split(s): return s.replace('//','\n\n').strip()
post={};photos={};sources={}
modes=['单帖','对话','引用','串帖','投票','数字','配图']
for line in text('posts.txt').strip().splitlines():
 n,cat,title,body=line.strip().split('|')
 if n=='09':body='如果一周能靠 AI 省出半天，我想固定省在周三下午。//办点只有工作日能办的事。办完去看场电影，出来天还亮着。'
 if n=='27':body=body.replace('挑一个手快的先发了','随便挑一个就发了')
 if n=='05':body='假设显卡一月到货，机房四月通电，客户七月起租。//看这家公司的估值表，我会先拉到左边，看看一到六月的租金收入填了多少。'
 if n=='39':body='论文没中，周六的球局就更不能退了。'
 if n=='42':body='我不想把一个人花了二十年才想通的道理，转给一个刚收到拒信二十分钟的人。//「楼下吃面去？」//这句倒是现在就能发。'
 r=ready[int(n)-1]
 assert r['num']==n
 q=lookup[r['key']]
 sources[n]={k:q[k] for k in ['key','cn','person','lang','occasion','year','source','video','zh','level','anchor']}
 sources[n]['script']=r['script']
 dt=r['sources'][0]['date'].split('-')
 sources[n]['date']=dt[0]+'年'+(str(int(dt[1]))+'月'+str(int(dt[2]))+'日' if len(dt)==3 else '')
 sources[n]['kind']=r['sources'][0]['kind']
 sources[n]['show']=q['occasion'].split(' · ')[0] if 'TED' in q['occasion'] else q['occasion'].replace('In the Money with Amber Kanwar','In the Money').split(' · ')[0]
 if r['key'] in frames: photos[n]='data:image/jpeg;base64,'+base64.b64encode(Path('work/t10/'+frames[r['key']]+'.jpg').read_bytes()).decode()
 m=0;extra=''
 if n in ['06','11','14','18','25','30','31','38']:m=3
 if n in ['35','37','39','40','41']:m=2
 if n in ['07','08','13','28']:m=6
 if n=='02':m=5;extra='现金够用|12\n等到回款|18\n个月\n假设每月净支出不变，无其他进账'
 if n=='22':m=4;extra='续费，半小时很值钱\n先问问师傅自己的意见\n想办法把软件费谈下来';body=body+'//换你管这家店，明年还续费吗？'
 if n=='03':m=1;extra='对不起，我没问你就把聊天截图发群里了。\n抱歉，沟通方式欠妥。';body='要是 AI 把道歉短信从第一句润色成了第二句，我看完还得再气一回。'
 post[n]=dict(n=n,title=title,cat=cat,body=split(body),mode=m,extra=extra,ref=n)
alts=[
('反问也给满分',post['29']['body'],''),
('少说一句谢谢','这句反问，比「亲，您好」后面跟着八百字退货政策管用多了。','签收后七天内能退。今天还来得及吗？\n你哪天签收的？'),
('谁赢了','哈萨比斯讲的是几家实验室之间的竞争。//要是让我妈来排这个榜，估计第一轮就得刷掉几个。//谁能把她那张退货单看明白，谁再进下一轮。',''),
('这题该怎么判','给 AI 出一道退货题。签收后七天内能退，今天还赶得上吗？//先别告诉它哪天签收。要是它直接替我数起了日子，第一关就没过。//等它问了，再给日期。下一轮只改一个词，把「签收」改成「发货」。我想看它会不会重新问。',''),
('客服只能留一个','假设两款 AI 客服收费一样。//甲答一百单，错一单。//乙答九十单，全对。另外十单你自己接。//你开店，留哪个？','留甲，我接不了那么多单\n留乙，答错一单就很贵\n先给我看甲答错的那一单'),
('99 分和 97 分','拿两份假想成绩单选客服。甲高了两分，唯一错的那道，刚好是店里天天有人问的退货题。//我会先把那道题单独拎出来，多出二十个版本。','甲|99\n乙|97\n分\n假设各答 100 题，每题 1 分'),
('我想加个奖项','听哈萨比斯聊谁会赢下 AI 这场比赛，我想给排行榜加个奖。//最会把问题问回来奖。//比如退货这事，能先问我哪天签收，就比替我瞎猜一个截止日强。','')]
for m,(title,body,extra) in enumerate(alts[1:],1):
 post['29-'+str(m)]=dict(n='29',title=title,cat='同题七写',body=split(body),mode=m,extra=extra,ref='29')
post['29-1']['title']='先问签收日'
assert len(post)==48 and len(photos)==34
refs=[
['Andrej Karpathy','2025.02.02','先说你管它叫什么','他给一种写代码的习惯起了个名字，又讲自己怎么用语音改界面、怎么处理报错。先看得见动作，才记得住那个词。','我管这叫「____」。比如____。最离谱的一次是____。','https://x.com/karpathy/status/1886192184808149383','https://simonwillison.net/2025/feb/6/andrej-karpathy/','08'],
['Boris Cherny','2025.12.27','把前后两次放在一起','他把一年前经常写错的命令，和自己最近三十天的开发记录放在一起。读者知道这是一个人的工作记录。','一年前，____还得我亲手改。这____天，我记了下，____。最费时间的反倒是____。','https://x.com/bcherny/status/2004887829252317325','https://simonwillison.net/2025/Dec/27/boris-cherny/','14'],
['Jaana Dogan','2026.01.02','给惊人的结果补一条说明','她用开发耗时的落差开篇，后面交代输入了什么、原型做到了哪一步。读这种串帖，值得一起看后续澄清。','____花了我____。这次只用了____。\\n\\n补一下条件，我已经准备好了____。\\n\\n离真正交付还差____。','https://x.com/rakyll/status/2007239758158975130','https://simonwillison.net/2026/Jan/4/jaana-dogan/','29-3','https://x.com/rakyll/status/2007255015069778303'],
['Andrej Karpathy','2026.02.20','用一件小事切进一个行业','他从买电脑时和店员的对话写起，再讲自己对几种智能体工具的顾虑。一个生活场景足够把大话题引出来。','刚才在____，听人说____。我想起____。有一件事我还拿不准，____。','https://x.com/karpathy/status/2024987174077432126','https://simonwillison.net/2026/Feb/21/claws/','22'],
['Summer Yue','2026.02.23','把翻车时的动作写清楚','她讲的是助手误删邮件，自己得跑回电脑前阻止它。复盘时把当时的指令、实际动作和事后猜测分开。','我当时说的是____。它接着____。我只好____。\\n\\n目前能确定的是____。至于为什么，我还得查____。','https://x.com/summeryue0/status/2025836517831405980','https://simonwillison.net/2026/Feb/23/summer-yue/','27']]
for ref in refs:ref[4]=ref[4].replace('\\n','\n')
def plain(p):
 b=p['body'];s=sources[p['ref']];e=p['extra'].splitlines();m=p['mode']
 if m==1:b+='\n\n'+'\n'.join('「'+t+'」' for t in e)
 if m==2:b+='\n\n'+s['cn']+('（中译）' if s['lang']!='中文' else '（原文）')+'\n'+s['zh']+'\n'+s['source']
 if m==3:b='\n\n'.join(str(i+1)+'/'+str(len(b.split('\n\n')))+'  '+t for i,t in enumerate(b.split('\n\n')))
 if m==4:b+='\n\n'+'\n'.join('ABCD'[i]+'  '+t for i,t in enumerate(e))
 if m==5:b+='\n\n'+'\n'.join(t.replace('|','  ')+e[2] for t in e[:2])+'\n'+e[3]
 if m==6:b+='\n\n画面来自 '+s['person']+' · '+s['occasion']+' · '+s['anchor']+'\n'+s['video']
 return b
f=out/'48篇观点帖.txt'
f.write_text('再想一步  /  观点帖\n\n42 个选题。第 29 条另外写了六版。作者自己的举例和想法不代表嘉宾观点。\n\n'+'\n\n\n'.join('——  '+k+'   '+p['title']+'  ·  '+modes[p['mode']]+'  ——\n\n'+plain(p) for k,p in post.items()),encoding='utf-8-sig')
skeletons=['____这事，我有个偏心的标准。\\n\\n____。','我最怕____。\\n\\n「____」\\n「____」','读到这里，我想到____。\\n\\n____（作者、原出处、直引或翻译）','1/3  我以为____。\\n\\n2/3  试了一次，____。\\n\\n3/3  下次我想改掉____。','如果____，你会选哪一个？\\n\\nA  ____\\nB  ____\\nC  我得先知道____','假设____。\\n\\n甲  ____\\n乙  ____\\n\\n我最在意的是____。','这张图让我停下来的地方在____。\\n\\n____。\\n\\n画面来源和时间码____。']
skeletons=[s.replace('\\n','\n') for s in skeletons]
(out/'可复制的写作模板.txt').write_text('七种帖子\n\n'+'\n\n'.join(m+'  /  '+str(i+1)+'\n'+s for i,(m,s) in enumerate(zip(modes,skeletons)))+'\n\n\n从五条 X 帖子借来的写法\n\n'+'\n\n'.join(r[2]+'  ·  '+r[0]+'\n'+r[3]+'\n\n'+r[4]+'\n'+r[5]+('\n'+r[8] if len(r)>8 else '')+'\n'+r[6] for r in refs)+'\n\n括号和下划线处换成自己的事实。第一人称的经历、数字和时间都请核实。投票是排版示意，发布互动投票需在相应平台另行创建。',encoding='utf-8-sig')
def build():
 html=text('index.html').replace('/*STYLE*/',text('style.css')).replace('/*JS*/',text('draw.js')+chr(10)+text('x.js')+chr(10)+'\n'+text('ui.js')+chr(10)+text('end.js')).replace('/*POSTDATA*/','const POSTS='+put(post)+',SRC='+put(sources)+',PHOTOS='+put(photos)+',REFS='+put(refs)+',TIPS='+put(skeletons)+';')
 (out/'观点帖模板.html').write_text(html,encoding='utf-8')
if __name__=='__main__':build()
