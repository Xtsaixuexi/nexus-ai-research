from assemble import *
from generate import make,loc,raw,np
china=[]
for k,cn,person,year,oc,url,quote,ctx,ask,theme in [
('N01','施一公','Shi Yigong',2026,'清华经管学院毕业典礼','https://sem.tsinghua.edu.cn/info/1021/37971.htm','人生的容错率远高于我们的想象。','他回顾人生中的选择，谈到人常常高估一次决定能造成的永久影响。','如果半年之后可以重选，你还会因为害怕选错而停在原地吗？','未来与选择'),
('N02','许华哲','Huazhe Xu',2026,'清华电子系毕业典礼','https://www.ee.tsinghua.edu.cn/info/1076/5278.htm','把自我放低一点，不要把注意力过度放在“别人怎么看我”上，反而能看见更大的世界。','他对学弟学妹说，有些事情即使没有人知道是谁做的，自己也觉得值得。','如果作品上不能署名，你最愿意留下哪个功能？','人生哲学'),
('N03','姚期智','Andrew Yao',2025,'上海科技大学信息学院毕业颁证仪式','https://sist.shanghaitech.edu.cn/2025/0701/c2858a1112390/page.htm','要留时间给自己，独立思考。','他担心，手机和互联网挤掉了专心读书和形成独立判断的时间。','打开搜索框之前，能不能先写下自己的第一个判断？','给年轻人的话'),
('N04','薛其坤','Xue Qikun',2025,'上海科技大学毕业典礼','https://www.shanghaitech.edu.cn/2025/0628/c1001a1112291/page.htm','越是在竞争激烈的“社会磁场”中，越需要专注当下、排除干扰、减少内耗','他借自己研究的物理现象作比，鼓励毕业生把注意力转回要解决的问题。','这周你最嫉妒别人的那项成果，能不能拆成一个今晚做得完的小实验？','共鸣与鼓励')]:
 china.append(dict(key=k,cn=cn,person=person,year=year,occasion=oc,source=url,quote=quote,zh=quote,video='',context=ctx,ask=ask,theme=theme,anchor=quote[:9],lang='中文'))
extra=rd('life.json')+rd('science.json')+rd('business.json')
for r in extra:r['lang']='英文'
group=china+[next(x for x in extra if n in x['cn'])for n in ['费德勒','苏姿丰','哈里森·福特','卡里科']]
for i,r in enumerate(group):r['key']=f'N{i+1:02}'
for r in extra:
 if 'key' not in r:r['key']=f'N{len(group)+1:02}';group.append(r)
assert len(group)==33
js(w/'newquotes.json',group)
lines=[
('选错一次，会耽误一辈子吗','选研究方向的时候，你会不会觉得，填错一格，后面十年都完了？施一公在毕业典礼上说，人生的容错率比我们想象的高得多。我想给这句话加一个做法。把选方向改成试一个月。第一周读论文，第二周跑一遍最简单的实验。月底问自己，最难熬的那个下午，问题没解开，我还想再试一次吗？','把一次压得人喘不过气的选择，改成一个有截止日期的尝试。'),
('没人知道是你做的，你还做吗','有些项目，一旦不能写进简历，你还想做吗？许华哲在给学弟学妹的寄语里，提到一种很自由的状态。即使没人知道是谁做的，你还是觉得值得。我想到一个很小的例子。把实验室里人人都要踩一遍的坑，写进安装说明。明年新生顺利跑通了程序，他甚至不知道你替他省了一个晚上。这件事，你愿意做吗？','有些工作的价值，藏在别人没有遇到的麻烦里。'),
('把自己的答案写在搜索之前','你上一次带着自己的答案去查资料，是什么时候？姚期智给毕业生的一个建议，是给自己留下独立思考的时间。我想试一个十分钟的办法。看到一篇新论文，先把摘要遮住，只读标题。拿纸写下我会怎么做，最怕哪里出错。再去看作者的做法。如果两边不一样，我想在那个地方多停一会儿。你呢？','每天留十分钟，先想再搜。把分歧留下来，它可能是下一次研究的起点。'),
('同学发了论文，我今晚做什么','同学又发论文了。我替他高兴，可心里还是一沉。两种感觉，可以同时有。薛其坤给毕业生的建议，是把精力收回到眼下的问题上。要是今晚只剩一小时，我会先关掉消息，打开那张一直对不上的表。只查一列，把差异从哪一行开始写下来。明天坐回桌前，至少知道从哪里接着走。你桌上那一列，是什么？','羡慕别人的时候，给明天的自己留一个能接着做的起点。'),
('如果拿掉成绩，你还剩下什么','要是明天起，别人再也不问你发了几篇论文，你会松口气，还是有点空？费德勒说，网球让他看见世界，但网球不能成为他的整个世界。那句话让我想起，小时候约朋友出门，根本用不着先交一份成绩单。今晚给一个老朋友打个电话，试着不聊工作。你们最先笑出来的，会是哪件事？','你珍惜的那件事，可以很重要，也可以给生活留出别的位置。'),
('信心从哪一次实验里长出来','总觉得自己做不了研究的人，能不能先别急着给自己下结论？苏姿丰提到，慢慢地，你会开始相信，自己能解决那些曾经觉得无解的问题。下次实验结束，除了记今天的分数，再给自己留一行字。上个月遇到这个报错，我得找人帮忙。今天，我知道该先看哪儿了。最近有哪件小事，你已经能独自解决了？','把进步记得具体一点，下次怀疑自己的时候就有东西可查。'),
('早上想起床，夜里能睡着','有件事让你兴奋得早上五点就醒了，到了晚上，你却有点不安。哈里森·福特把热情和目标分开来讲。一个让人愿意起床，一个让人能睡得踏实。我想给自己出道题。把项目介绍里的新技术全删掉，试着说清楚，谁明天会因为它轻松一点？如果暂时答不上来，我想先去见见那个人。','试着用一句没有技术名词的话，告诉朋友你为什么在做这个项目。'),
('收到拒信以后，先做什么','刚收到拒信那天，你可能一点也不想听别人说，失败是好事。卡里科回望自己的经历时说，没有那些挫折，她就不会站在那里。可那是许多年后，回过头才说得出的话。今天可以先难过。明天再打开邮件，找一条能改的意见。如果里面连一句理由都没有，就去找个愿意认真读你作品的人。你会先发给谁？','不必今天就给挫折找到意义。先让自己缓一缓。')]
def build():
 bs=[]
 for i,(r,(title,script,caption))in enumerate(zip(group,lines),35):
  name=str(i);a=dict(num=name,key=r['key'],title=title,topic=r['theme'],name=name+'  '+title+'？',tags='毕业寄语 人生思考 成长',caption=caption,comment=r['ask'],script=script,lines=re.findall(r'[^。！？]+(?:[。！？]|$)',script),cover=f'03_竖版封面/{i}-{r["key"]}.png',post=caption+'\n'+r['cn']+' · '+str(r['year'])+' '+r['occasion']+'\n#毕业寄语 #人生思考 #成长',sources=[dict(key=r['key'],date=str(r['year']),person=r['cn'],show=r['occasion'],link=r['video'],source=r['source'],time='',kind='演讲')])
  bs.append(a)
 js(w/'bonus-story.json',bs)
 return bs
if __name__=='__main__':
 bs=build()
 if 'meta'in sys.argv:raise SystemExit()
 t=make()
 from audio11 import makeaudio
 for a in bs:
  for s in a['lines']:
   p=loc(s,58,1.04)
   if not p.is_file():np.save(p,np.asarray(t.generate(raw(s),sid=58,speed=1.04).samples,np.float32))
  makeaudio(a)
