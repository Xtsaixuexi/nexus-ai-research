from make import *
extra={k:(s.strip().replace('\\n','\n'),e.strip().replace('\\n','\n')) for k,s,e in (r.split('|')for r in lines('extra.txt'))}
assert len(extra)==18
order=['05','45','36','17','16','46','24','31','29','30','02','26']
for obj in entries:
 key=obj['no']
 obj['pick']=order.index(key)+1 if key in order else 0
 if key in extra:obj['remix']={'setup':extra[key][0],'punch':extra[key][1]}
entries[47]['setup']='合伙人问，代码是 AI 写的，测试是 AI 跑的，文档也是 AI 出的。\\n「那你到底负责什么？」'.replace('\\n','\n')
entries[47]['punch']='我把九宫格转给他看。\n「你说，自行车后轮压线那格，\n勾不勾？」'
entries[2]['setup']='我教我妈看财报。\n「四家加一起，现金差额是负的。把亚马逊拿出去，哎，正了。」\n我妈低头翻了翻家里的账本。'
entries[4]['setup']='我把改了五遍的方案给两个 AI 看。\n一个指出了 17 处问题。\n一个说，辛苦了，还是第一版好。'
entries[16]['setup']='我跟点外卖的 AI 说了半年，别放香菜。\n昨天搬家，只改了地址。\n今天一开盖，像掀了块草皮。'
entries[9]['remix']['setup']='AI 说它有 99% 的把握。\n我家那把指纹锁也是，平时一碰就开。'
entries[9]['remix']['punch']='它等的就是我拎着两袋菜，\n还特别想上厕所的那一天。'
entries[15]['remix']['setup']='老板头回看 AI 写代码，跟我爸头回见微波炉一样。\n叮一声，菜热了。'
entries[19]['remix']['punch']='两个小时过去了，\n我们还在研究这周会怎么开。'
entries[29]['remix']['punch']='真拿钱进宫的头一天，\n皇上把我叫过去，\n让我先替他尝一口。'
entries[26]['remix']['punch']='我妈把购物车往门中间一横，\n冲着超市里面喊，\n「老张，醋买了没？」'
entries[35]['remix']['punch']='试着把它自己写的五篇引上。\n邮箱里传来了呼噜声。'
entries[25]['remix']['setup']='我这个研究方向，跟春运的候车厅一样。\n去年明明加了十二把椅子。'
entries[25]['remix']['punch']='今年我端着泡面转了三圈，\n愣是没找着个能蹲下的地儿。'
entries[30]['setup']='我让 AI 替我听周会，只记跟我有关的。\n散会后收到两条记录。\n10:06　王总问，小陈没来？'
entries[32]['remix']['setup']='楼下便利店的 AI 一天说八千遍「欢迎光临」。\n昨晚打烊，老板关了灯，锁了门。'
entries[39]['remix']['punch']='它就亮一下，\n让我看清自己卖在了最低点。'
entries[6]['alt']='为了不写毕业论文，我做了一个很有用的软件。'
entries[4]['alt']='两个 AI 来竞聘我们组的主管。面试题只有一道。'
entries[11]['setup']='花了八千块，把模型从 92 分调到 85 分。\n工程师说，没事，点一下就退回去了。\n一点，还真变回了 92 分。'
# final edit
entries[4]['remix']['setup']='AI 帮我省下来的时间，\n跟小时候的压岁钱一模一样。'
entries[11]['remix']['setup']='我跟 AI 一起改代码，\n像两个人钻进被套里找被角。\n它在那头兴奋地喊，\n抓到了！抓到了！'
entries[32]['remix']['punch']='我贴着玻璃听了一会儿。\n它在里面小声练习「滚」。'
entries[19]['remix']['setup']='开会有点像包饺子。\n馅多了，得和点面。\n面多了，又得剁点馅。'
entries[19]['remix']['punch']='公司成立八年了。\n上面那场会，还没散。'
entries[7]['setup']='甲骨文那笔自由现金流，\n取个整，\n差了 4.18 亿美元。'
entries[23]['punch']='那二十秒，我们仨\n都在等我本人说句话。'
entries[42]['punch']='「您去年结婚了。\n这会影响阿姨今年的\n分红政策吗？」'
entries[6]['remix']['punch']='里面是另外 38 篇\n必读论文。'
entries[0]['punch']='他把报告翻回第一页，\n勾了个\n「实验条件已具备」。'
entries[0]['remix']['punch']='我分到的那份，\n是周四凌晨三点二十。\n到三点四十。'
entries[15]['setup']='AI 帮我两天写完了原型。\n第三天，整个研发部\n开了一天会。'
entries[23]['remix']['setup']='让 AI 帮我跟女朋友吵架，\n像小时候找我哥来撑腰。\n我躲在后面听着听着，'
entries[5]['setup']='AI 跟标准答案不一样。\n研究人员重算了一遍，\n改了标准答案。\n我上小学时\n也申请过这个流程。'
entries[13]['punch']='她只问了一个技术问题。\n「训练集哪儿来的？」'
entries[29]['remix']['setup']='拿历史数据炒股，\n跟看完《甄嬛传》再进宫一样。\n哪碗药不能喝，\n我比太医都清楚。'
entries[9]['remix']['punch']='它就等我拎着两袋菜，\n又特别想上厕所那一天。'
entries[8]['setup']='我把自己的招聘信息打了码，\n问闺蜜这工作能不能去。\n她急了。'
entries[8]['punch']='「你现在那破班\n都上成这样了，\n怎么还往下找啊？」'
entries[14]['punch']='导师问设备多少钱。\n「两块。草莓味的。」'
entries[17]['punch']='我从去年吃完自助餐，\n还没来得及脱羽绒服\n那天算起。'
entries[24]['punch']='我家跑步机折起来\n也能塞床底。\n你钻进去跑个五公里试试。'
entries[44]['setup']='相亲，我俩都偷偷用 AI 回微信。\n聊了半个月，难舍难分。\n一见面，十分钟就散了。\n回家，AI 忸怩了半天。'
entries[45]['setup']='哥们儿让 AI 写婚礼誓词。\n怕忘词，背了整整一晚。\n婚礼上，他握着新娘的手，\n哽咽着说，'
entries[41]['setup']='量化机器人问我，\n最多能承受亏多少？\n我说，百分之十。\n它犹豫了半天。'
entries[32]['punch']='「咱俩什么时候\n还能去一趟昨天那个地方？」'
entries[33]['punch']='「您刚才把工资\n都说完了。\n我还坐在这儿。」'
entries[37]['punch']='「你看，博士课题\n这不就有了？」'
entries[36]['setup']='我妈拍着桌子骂，\n「谁啊，一篇论文\n压手里三个月，\n不给人家审！」'
entries[40]['punch']='组合已更名为\n「给闺女的成人礼」。'
entries[47]['punch']='我把九宫格转给他看。\n「你说，自行车后轮\n压线那格，勾不勾？」'
entries[26]['punch']='恭喜。\n他一个人，成了我们平台\n两位年费会员。'
entries[43]['punch']='「我语音五十六秒。\n你十二秒就听完了，\n还回答了最后一个问题？」'
entries[30]['setup']='我让 AI 替我听周会，\n只记跟我有关的。\n散会后收到两条记录。\n10:06　王总问，小陈没来？'
entries[27]['punch']='师傅，我就打个车。\n您给我背比亚迪年报干吗？'
for t in entries:
 r=t.get('remix')
 if not r:continue
 def speak(x):
  return re.sub(r'(?<![，！？。])\n','',x).replace('\n','')
 r['voice']=[speak(r['setup']),speak(r['punch'])]
 srt,r['sec'],r['beats']=subtitle(r)
 (p/'估时字幕'/(t['no']+'-改写.srt')).write_text(srt,encoding='utf-8-sig')
 (p/'自录口播'/(t['no']+'-改写.txt')).write_text('\n\n'.join(r['voice'])+'\n',encoding='utf-8-sig')
save('喜剧文案.json',entries)
qs=load(w.parent/'r17src.json')
qs.extend([dict(who='林纳斯·托瓦兹',date='2026-01',original="I know more about analog filters -- and that's not saying much -- than I do about python.",zh='我对模拟滤波器的了解比对 Python 多。可我对滤波器也没懂多少。',context='他在吉他效果器项目的说明里坦白，画图的 Python 小工具主要靠 AI 帮他写。',locator='AudioNoise 项目说明。搜 analog filters，日期按月标。',url='https://github.com/torvalds/AudioNoise/blob/main/README.md',video=''),dict(who='沃伦·巴菲特',date='2025-11-10',original='Fortunately, all three children received a dominant dosage of their genes from their mother.',zh='幸好，三个孩子的基因，大头都随了他们妈妈。',context='刚夸完三个孩子有智慧、有经验，能打理巨额财富，他顺手把自己从功劳簿上划了。',locator='伯克希尔公开信，第 5 页，搜 dominant dosage。',url='https://www.berkshirehathaway.com/news/nov1025.pdf#page=5',video='')])
riffs=[
('连自己都外包了','我在群里问，谁写了这么蠢的需求？AI 私聊我，您昨晚十一点四十六分口述的。还好它懂事。它说，群里这条，要不要我帮您撤回？'),
('省下来的都归谁','AI 帮我省下来的时间，跟小时候的压岁钱一模一样。我见过。领导说先替我存着。'),
('给自己找个位置','群里七个 AI，一个写，一个审，五个挑毛病。我负责每隔半小时发个「在吗」，让客户觉得这活儿挺急。'),
('每个人只用一个功能','新系统上线前，我们把没人用的功能全删了。上线第一天，董事长出差回来了。'),
('拐个弯把钱赚了','楼下两家店，一家教人用 AI 裁员，一家教人用 AI 找工作。年底一算，挣钱最多的是中间那家打印店。'),
('把身份藏起来再看','如果我妈通过监控看我上班，她一定会报警。有人把她儿子关在一间屋里八小时，每隔五分钟就逼他点一次「我不是机器人」。'),
('让模型体验一下','AI 说它读完了我们组十年的论文。我说，还差最后一步。等周五晚上十一点，我会给你发一句「睡了吗」。'),
('完美执行','我让 AI 把店里滞销的杯子处理掉。它把每个杯子的名字都改成了「赠品」，然后来问我，老板，咱们卖点什么？'),
('先夸再往回收','这项目我跟 AI 分工很明确。它负责我不会的那部分。我负责告诉它，这部分我不会。'),
('反过来夸家里人','老师说，孩子的数学天赋应该是随了爸爸。我老婆说，那就对了，从他出生那天起，他爸身上就没剩多少。')]
for i,(q,(method,riff))in enumerate(zip(qs,riffs)):
 q.update(method=method,riff=riff,kind='对谈'if q['video']else '文字')
assert len(qs)==10
save('原话与仿写.json',qs)
def para(txt):return txt.replace('\n','  \n')
a=['# 再想一步 · 下班版','48 条情景喜剧，含 18 条不同写法。人物和对白均为创作。口播为本人自录留了停顿，SRT 时间按语速估算。','## 先挑这十二条','按喜剧节奏选的试拍顺序，尚无平台表现数据。']
b=['再想一步  /  48 条原创短帖，另附 18 条夸张版','']
for k in order:
 t=entries[int(k)-1]
 a.append('**'+k+'　'+t['title']+'**\n\n'+para(t['setup']+'\n'+t['punch']))
a+=['## 全部选题，按编号取同名图片、口播和字幕']
for t in entries:
 h=t['no']+'　'+t['title']+'　·　'+t['lane']
 a+=['### '+h,'**短帖**\n\n'+para(t['setup']+'\n\n'+t['punch'])]
 b+=[h,t['setup']+'\n'+t['punch'],'']
 if t.get('remix'):
  r=t['remix'];a+=['**换个比喻或夸张一点**\n\n'+para(r['setup']+'\n\n'+r['punch'])]
  b+=['另一个写法',r['setup']+'\n'+r['punch'],'']
 a+=['**口播 · 估计 '+str(round(t['sec']))+' 秒**','\n\n'.join(t['voice']),'拍法　'+t['cue']]
 if t.get('alt'):a+=['开场备选　'+t['alt']]
 if t.get('old'):a+=['研究底稿　'+t['old']+'\n\n'+t['fact']+'　'+'　'.join(f"[{x['title']}]({x['url']})"for x in t['sources'])]
(p/'48条短帖与口播.md').write_text('\n\n'.join(a),encoding='utf-8-sig')
(p/'短帖速选.txt').write_text('\n'.join(b),encoding='utf-8-sig')
a=['# 从原话到段子','7 条视频选段及 3 则书面材料。中文为意译，原文均为短摘。视频从铺垫或所在段落开始，按文字稿定位，未逐条试听。下方仿写均为虚构，请勿署嘉宾名。']
for q in qs:
 a += ['## '+q['who']+'　·　'+q['date'],q['context'],'> '+q['original']+'\n>\n> '+q['zh'],'[原始材料]('+q['url']+')　'+('[视频]('+q['video']+')　'if q['video']else '')+q['locator'],'**原创仿写　·　'+q['method']+'**',q['riff']]
(p/'原话与仿写.md').write_text('\n\n'.join(a),encoding='utf-8-sig')
print('Sources',len(qs),'remixes',len(extra))
