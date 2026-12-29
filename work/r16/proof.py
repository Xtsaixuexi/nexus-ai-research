from pathlib import Path
import json,re,html,math
w=Path(__file__).resolve().parent;p=w/'stage/热点选题'
items=json.loads((p/'选题数据.json').read_text(encoding='utf8'))
facts={
'x1':'Noam Brown 回忆，过去几乎放弃的扑克程序思路，后来借助新工具在一个周末有了进展。',
'x2':'Neel Nanda 谈起离开谷歌时，同时提到了研究的进步和自己对进展速度的担忧。',
'x3':'50 次自动调优，38 次有进步。其余情况允许退回原模型，负增益按零处理。',
'x4':'两款模型同时发布。拿一份改过五遍的周报，先把同事当年的批注藏起来。',
'x5':'把会议最后那句“取消上线”藏在一大段讨论里，再问助手明天该做什么。',
'x6':'让模型最多自审三轮之后，给它一个没见过的用例。付款键连按两下，会扣几次钱？',
'x7':'OpenAI 展示过两天做出的 JavaScript 引擎原型。项目仓库也标明了实验状态。',
'x8':'同一台 DGX Spark，同一组长度设置。两款模型在这次测试里相差约二十秒。',
'f1':'2026 年第三季，四家公司经营现金流减现金购建支出合计 −264.26 亿美元。剔除亚马逊后为 +84.11 亿。',
'f2':'FY2027 第二季，甲骨文公告附表里的负 244.18 亿美元，转述时成了约负 240 亿。',
'f3':'Meta 本季公布的自由现金流还扣了 9.64 亿美元的融资租赁本金。',
'f4':'负 348.37 亿美元是单季经营现金流减现金购建支出。负 423.57 亿是另一个口径的全年滚动数。',
'f5':'美光两个部门合计贡献约 65.7% 的收入，其中还包括固态硬盘等产品。',
'f6':'英伟达当季数据中心收入同比增长 110%。同型号、同交付期的租赁报价要另外查。',
't1':'英文网页中断测试。两款助手停声中位时间只差 0.02 秒，停下操作的成功率分别为 86.7% 和 13.3%。',
't2':'在一道材料题里，智能体找到了更低能的磁性状态。研究人员复算后修改了参考答案。',
't3':'拿 110 种语言测试十款模型。其中一款音色相似度排第二，文字准确性却排第九。',
't4':'给一份有 16 条信息的档案连改三次，再逐条核对那些本来不用改的内容。',
't5':'Anthropic 内部统计中，研究人员一天最忙时并行运行的智能体中位数，从约 3 个变成了约 10 个。',
't6':'300 亿参数的同一款模型，主权重文件从约 59.6 GB 到约 17.4 GB。运行时还需要缓存。',
't7':'推荐算法对照研究里，考虑调参预算后，原有的 12 项领先结论只剩 4 项成立。',
't8':'Meta 的 37 个模拟场景中，一款模型五次至少成功一次的占比为 51.4%，五次全过的只有 5.4%。',
'r1':'四家公司共 28 次预测。总猜购建支出占收入比例上升，猜中 24 次，漏掉全部 4 次未上升。',
'r2':'十刊等权、三个完整跨年窗口。按访谈频次预测次年方向排名，三次都落后于照搬上年论文排名。',
'r3':'访谈比论文上线早 363 天。再往前 112 天，团队已经公布了竞赛表现。',
'r4':'同样的 12 道模糊问题，把候选从 301 条增至 1,002 条，指定材料排第一的次数从 9 次降到 7 次。',
'r5':'本轮新增浏览过万的 7 条帖子，按浏览增量和每千新增浏览净收藏排序，前三名没有重合。',
'r6':'同一批 301 条材料，原来 12 题全中。删减提示后，只剩 9 题把指定出处排在第一。',
'r7':'小模型成本方向从 31 篇增到 43 篇，十刊等权占比从 0.94% 变成 0.72%。2026 年为截至 12 月 22 日的快照。',
'r8':'五套智能体，先冻结代码，再逐月预测 12 个月。两项任务的综合分点估计都低于各自基线。'}
def units(x):
 return sum(.45 if c.isascii()and c.isalnum()else .12 if c==' 'else .7 if c in '，。！？、：'else 1 for c in x)
def cues(x):
 s=re.sub(r'(?<=[A-Za-z0-9]) (?=[\u4e00-\u9fff])|(?<=[\u4e00-\u9fff]) (?=[A-Za-z0-9])','',x)
 parts=re.findall(r'.+?(?:[，。！？、：；…]+[”’]?|$)',s)
 acc='';out=[]
 for part in parts:
  if acc and (units(acc+part)>15.5 or (acc[-1]in '。！？' and units(acc)>=6)):
   out.append(acc);acc=''
  acc+=part
 if acc:out.append(acc)
 segments=[]
 for t in out:
  tokens=re.findall(r'[A-Za-z0-9]+(?:[.\-][A-Za-z0-9]+)*%?|.',t)
  if units(t)>17:
   best=[];pos=0
   while units(''.join(tokens[pos:]))>17:
    length=units(''.join(tokens[pos:]));goal=length/math.ceil(length/16)
    picks=[]
    for cut in range(pos+1,len(tokens)):
     pre=''.join(tokens[pos:cut]);post=''.join(tokens[cut:])
     if units(pre)>17:break
     if units(pre)<5 or units(post)<4 or post[0]in '，。？！％%、”'or pre[-1]in '“':continue
     score=abs(units(pre)-goal)-(4 if pre[-1]in '，。！、？' else 1.8 if re.match('在|当|这|明明|如果|让|但|再|可以|把|能|一个|每|还|是|就|拿|你|我|先|它|却|才|只有|从|然后|有|不|也|到底|[0-9]',post) or pre[-1]in '的了后和' else 0)
     picks.append((score,cut))
    if not picks:break
    new=min(picks)[1];best.append(''.join(tokens[pos:new]));pos=new
   segments.extend(best+[''.join(tokens[pos:])])
  else:segments.append(t)
 return [s.strip()for s in segments if s.strip()]
def timestamp(n):
 ms=round(n*1000);return f'{ms//3600000:02d}:{ms//60000%60:02d}:{ms//1000%60:02d},{ms%1000:03d}'
def timed(v):
 rows=[];a=0
 for i,t in enumerate(cues(v['hook'])+cues(v['body']),1):
  b=a+max(1.08,units(t)/4.4+(.27 if t[-1]in '。？！'else .11))
  rows.append(f'{i}\n{timestamp(a)} --> {timestamp(b)}\n{t}\n');a=b+.045
 return '\n'.join(rows),round(a)
for n in ['字幕','口播','观点图']:(p/n).mkdir(exist_ok=True)
index=['# 再想一步　|　30 期选题与口播','','[打开选题台](热点选题台.html)　·　[回到数据分析](../AI前沿总览.html#analysis)','',
'前六期按编辑推荐排序。标题与观点均为中文原创稿，未作为受访者原话。X 计数只对应 12 月 22 日的观测间隔。研究手记沿用 12 月 23 日这次复算，部分原材料更早。字幕按普通语速估时，录音后请按实际停顿校对。','']
for v in items:
 v['fact']=facts[v['id']];n=v['no'];sb,sec=timed(v);v['sec']=sec
 (p/'字幕'/f'{n}.srt').write_text(sb,encoding='utf-8-sig')
 (p/'口播'/f'{n}.txt').write_text(v['hook']+'\n\n'+v['body']+'\n',encoding='utf-8-sig')
 index+=['## '+n+'　'+v['title'],'',v['lane']+'　·　'+v['date']+'　·　约 '+str(sec)+' 秒','',f"[观点图](观点图/{n}.png)　·　[口播](口播/{n}.txt)　·　[估时字幕](字幕/{n}.srt)",'',v['hook'],'',v['body'],'','**观点短帖**　'+v['thought'],'','**核对提醒**　'+v['caveat'],'','　·　'.join('['+r['title']+']('+r['url']+')'for r in v['sources']),'']
(p/'30期文案与证据.md').write_text('\n'.join(index),encoding='utf8')
(p/'选题数据.json').write_text(json.dumps(items,ensure_ascii=False,indent=1),encoding='utf8')
print(min(x['sec']for x in items),max(x['sec']for x in items))

