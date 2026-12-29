from pathlib import Path
import json,re,sys,math,hashlib
w=Path(__file__).resolve().parent
stage=w/'stage'
studio=stage/'热点选题'
p=studio/'喜剧版'
for folder in ['观点图','自录口播','估时字幕','两页反转']: (p/folder).mkdir(parents=True,exist_ok=True)
def load(f):return json.loads(f.read_text(encoding='utf-8-sig'))
def lines(f):return (w/f).read_text(encoding='utf-8-sig').strip().splitlines()
def save(f,data):(p/f).write_text(json.dumps(data,ensure_ascii=False,indent=1),encoding='utf8')
original=load(studio/'选题数据.json')
entries=[]
def add(no,lane,title,setup,punch,voice,cue):
 key=f'{int(no):02}'
 old=original[int(no)-1] if int(no)<31 else None
 entries.append(dict(no=key,lane=lane,title=title,setup=setup.replace('\\n','\n'),punch=punch.replace('\\n','\n'),voice=voice.split('/'),cue=cue,old=old['title'] if old else None,
 fact=old['fact'] if old else None,sources=[x for x in old['sources']if x['url'].startswith('https://')]if old else []))
for line in lines('copy.txt'):add(*line.split('|'))
more=[
('上班','没去开会的好处','我让 AI 替我听周会，\\n只记跟我有关的。\\n10:06　王总问，小陈没来？','10:07　李总关上了门。\\n「没来正好。」','右手慢慢做关门的动作。门关上，声音也压低。'),
('上班','工作群下沉实验','领导看了 AI 给我润色的周报。\\n「低价值信息逐级下沉，\\n这个做法好！给大伙演示一下。」','我把手机投到大屏幕上，\\n长按这个群，取消置顶。','提前做张虚构群聊图。指尖往下划，最后别看领导。'),
('上班','带 AI 客服去度假','AI 客服一天接两千个电话。\\n我看着都累，偷偷给它开了五分钟免打扰。\\n今天一早它小声问我，','「咱俩什么时候还能去一趟\\n昨天那个地方？」','把音量压低，像同事在偷偷约你溜出去晒太阳。'),
('上班','现场证明我的缺点','面试官问我最大的缺点。\\n我说，不太会拒绝别人。\\n他让我举个最近的例子。','「您刚才把工资都说完了。\\n我还坐在这儿。」','视线先往门口飘一下，再把简历默默收回来。'),
('读博','答辩第一题就超纲','答辩前让 AI 扮演五位教授，轮流拷打我三百道题。\\n答辩当天，第一题就没押中。','「把致谢那页翻回来。\\n我跟老吴，谁先来的这个系？」','摘下眼镜，眯起眼看屏幕。最后一句要真诚地疑惑。'),
('读博','二审为什么等了半年','匿名审稿人建议我读一位教授的五篇文章。我懂，五篇全引了。\\n二审等了半年，今天回信了。','「修改得很好。\\n但在此期间，该学者又发表了两篇。」','念回信前先做出终于能毕业的表情。'),
('读博','我妈比作者还急','我妈拍着桌子骂，\\n「谁啊，一篇论文压手里三个月，\\n不给人家审！」','「妈，消消气。\\n我这就上楼给人家审。」','两个人的视线错开，第二个角色说完放下筷子。'),
('读博','导师教我写论文','论文里写「搞不懂为啥」，导师让我学术一点。\\n我改成「其内在机制尚待深入研究」。\\n导师把这行字圈了起来。','「你看，博士课题这不就有了？」','手里拿支红笔，慢慢画圈，最后连人带椅子挪近。'),
('读博','填志愿那年','我读博第一年，导师儿子拿着高考志愿表问我，哪个专业好找工作。\\n昨天他请我吃饭。','「哥，这回轮到我帮你了。\\n你把简历发来，我走内推。」','先演填志愿的学生，再把领口整理好，换成打工人。'),
('钱袋','自动止损第一天','折腾了三个月，全自动止损系统终于上线了。\\n第一秒，它就替我省下 299 块。','「您的高级行情会员\\n已取消自动续费。」','说完金额立刻低头，按系统通知的语气念后半句。'),
('钱袋','交易机器人学会了长线','给 AI 一万块模拟炒股，组合叫「短线奇兵」。\\n亏了八百，它没买也没卖。\\n后台显示，完成一笔操作。','组合已更名为\\n「给闺女的成人礼」。','刻意把后台通知逐字念清。最后停在新名字上。'),
('钱袋','机器人的风险偏好','量化机器人问我，最多能承受亏多少？\\n我说，百分之十。\\n它犹豫了半天。','「这个额度，每天零点刷新吗？」','用认真做客服的语气询问额度。'),
('钱袋','我的优质资产','AI 分析了我五年的流水，发现每年春节都有笔钱，雷打不动。\\n我说，那是我妈给的压岁钱。','「您去年结婚了。\\n这会影响阿姨今年的分红政策吗？」','一边敲计算器一边问，像在开业绩说明会。'),
('日常','教 AI 冒充我回微信','教 AI 用我的语气回我妈。\\n连那只翻白眼的猫都发对了。\\n我妈一眼认出不是我。','「我语音五十六秒。\\n你十二秒就听完了，\\n还回答了最后一个问题？」','先得意地发个表情包，切到妈妈时眯眼看时间。'),
('日常','相亲对象没看上我','相亲，我俩都偷偷用 AI 回微信。\\n聊了半个月，难舍难分。\\n一见面，十分钟就散了。\\n回家，AI 忸怩了半天。','「你俩不成，\\n能把她那个推给我吗？」','把手机按到胸口，最后那句念出一点不好意思。'),
('日常','婚礼誓词背熟了','哥们儿让 AI 帮写婚礼誓词，怕忘词，背了整整一晚。\\n婚礼上他握着新娘的手，哽咽着说，','「当然可以。以下是一版\\n更像你本人说的话。」','前半段越深情越好。到「当然可以」一秒切换成客服腔。')]
room=load(w.parent/'r17comic.json')
for i,(lane,title,start,end,cue) in enumerate(more):
 t=room[i]['long'].replace('\n','/').replace('连夜一字不落背了下来','连夜一字不落背了下来').replace('我周报上就写了六个字，整理工作群聊。','我周报上就写了六个字，整理工作群聊。')
 add(i+31,lane,title,start,end,t,cue)
add(47,'日常','孩子的优点随谁','家长会上，老师夸孩子随我，\\n特别擅长独立思考。\\n我问，您是怎么看出来的？','「我讲我的。\\n他想他的。」','家长会上，老师把我单独留下了。她说，您家孩子跟您一模一样，很有独立思考的能力。/我一听就来劲了，老师您能具体说说吗？/她说，您看，刚才我在台上讲，您在台下想别的。他上课也这样。','上半段认真等表扬。后半段示范老师讲课时自己走神。')
add(48,'写代码','我在团队的核心竞争力','合伙人问，这个项目代码是 AI 写的，测试是 AI 跑的，文档也是 AI 出的。\\n「那你到底负责什么？」','我把电脑转过去。\\n「你来，你说自行车后轮\\n压线那格算不算？」','合伙人说，写代码是 AI，跑测试是 AI，连周报都是 AI 写的，那你在团队里到底负责什么？/正好，这时候登录页弹了个九宫格。我把电脑往他那边一转。/来，张总，您来。自行车后轮压线那一格，勾不勾？','手指在半空犹豫两次，认真等观众替你决定。')
alternate={'01':'实验室最便宜的一块显卡，会自己下楼吃饭。','02':'别看它答应得有多快，听最后那一声。','03':'我刚教会我妈看财报，就发现自己是个亏损部门。','04':'那四次它猜错的日子，恰好是我花钱买预报的原因。','05':'想知道一个 AI 有没有当过领导，给它看五个版本就够了。','06':'小学那年，我也差点改写人类的知识边界。','07':'我花三年，终于把拖延症做成了一个软件。','14':'我女朋友就问了一个问题，我就知道她能干算法岗。','16':'我们公司现在最缺的技术，是定向清除记忆。','17':'搬家以后，我发现这套房子的口味跟我不太一样。','21':'升职第一天，我就开始怀念当人的日子。','24':'我谈过最安静的一次三角恋，持续了二十秒。','26':'导师用一句话，让我同时理解了统计学和北京的房租。','29':'他要求公平竞争，我提议把人脸识别的照片也加进来。','31':'我花了两小时的算力，买回来七个字。','33':'给 AI 放了五分钟假，今天它又偷偷来找我了。','36':'我今天才知道，参考文献也会自己长。','40':'我的第一个赚钱项目，第一天就被自己的程序关掉了。','41':'我的 AI 从短线投机到价值投资，只花了八百块。','45':'我们相亲没成。现在我有点担心，它俩成了。','48':'我现在靠认自行车，保住了程序员的工作。'}
alternate['31']='缺席了一次周会，AI 给我整理了两句跟我有关的话。'
alternate['40']='花了三个月做投资软件，第一笔省下的钱跟股票一点关系也没有。'
alternate['45']='那半个月，它每天晚上都催我回微信。'
# Every take is a fictional sketch. Original background material, if any, is kept separate.
entries[0]['voice'][-1]='然后他把开题报告翻回第一页，勾了个，实验条件已具备。'
entries[4]['voice'][-1]='我当场就选了第二个。/这位带过团队。'
entries[4]['voice']=('/'.join(entries[4]['voice'])).split('/')
entries[7]['voice'][0]=entries[7]['voice'][0].replace('甲骨文一季的','甲骨文二〇二七财年第二季度的')
entries[11]['punch']='我把鼠标递给财务。\\n「来，你也点一下。」'.replace('\\n','\n')
entries[30]['voice'][-1]='十点零七分，李总把门关上，说，没来正好。'
entries[38]['voice'][-1]='你把简历发来，我走内推。'
entries[45]['voice']=['我哥们儿让 AI 改了十几遍婚礼誓词，最后那版给我都看哭了。他怕上台忘词，连夜一字不落背了下来。','第二天音乐一响，他拉起新娘的手，哽咽着说。','当然可以。以下是一版更像你本人说的话。']
entries[43]['voice'][0]=entries[43]['voice'][0].replace('我把三年的聊天记录喂给 AI，','我用自己写的几段话，')
order=['05','17','02','36','45','26','03','30','31','24','29','40']
a=(w.parent/'r16/proof.py').read_text(encoding='utf-8-sig')
exec(a[a.index('def units('):a.index('def timed(')])
def subtitle(v):
 count=0;time=.18;out=[];pauses=[]
 for i,part in enumerate(v['voice']):
  if i>0:time+=.62 if i==len(v['voice'])-1 else .19
  pauses.append(round(time,2))
  for seg in cues(part):
   length=max(.95,units(seg)/4.65+.1)
   end=time+length;count+=1
   out.append(f'{count}\n{timestamp(time)} --> {timestamp(end)}\n{seg}\n')
   time=end+.065
 return '\n'.join(out),round(end,2),pauses
for obj in entries:
 key=obj['no'];obj['alt']=alternate.get(key,'')
 obj['pick']=order.index(key)+1 if key in order else 0
 srt,sec,pauses=subtitle(obj);obj['sec']=sec;obj['beats']=pauses
 (p/'估时字幕'/f'{key}.srt').write_text(srt,encoding='utf-8-sig')
 (p/'自录口播'/f'{key}.txt').write_text('\n\n'.join(obj['voice'])+'\n',encoding='utf-8-sig')
assert len(entries)==48
save('喜剧文案.json',entries)
print(len(entries),min(x['sec']for x in entries),max(x['sec']for x in entries),len(alternate))
