from prepare import *
old=v.parent.parent/'outputs'
srcdir=v/'radar'
def update():
 rs=rows();export(rs)
 p=v/'访谈原话长图.html'
 aliases={'G02':'哈萨比斯 德米斯 谷歌 DeepMind 科学','W02':'哈萨比斯 德米斯 谷歌 DeepMind 竞赛','X02':'马斯克 埃隆 特斯拉','P01':'埃丝特 佩雷尔 埃斯特 爱','P02':'吉娜 雷蒙多 美国','P03':'博谢纳 工作','G06':'李飞飞 空间智能','G03':'吴恩达','G04':'约书亚 本吉奥 安全','W05':'皮查伊 谷歌 桑达尔','G01':'阿克拉姆 阿瓦德','G05':'苏莱曼 穆斯塔法 微软','G07':'可汗 萨尔 可汗学院 教育','E07':'肖尔托 道格拉斯','W04':'贝索斯 亚马逊 杰夫','W06':'列文 莱文 迈克尔','E06':'肖莱 弗朗索瓦','E08':'萨顿 理查德 强化学习','W07':'阿克曼 比尔 投资','W01':'陶哲轩 数学','E01':'陶哲轩 数学','E02':'迈克尔 尼尔森','E03':'伊利亚 苏茨克维 OpenAI','X01':'黄仁勋 英伟达 NVIDIA 斯坦福 Welltower','W03':'黄仁勋 英伟达 NVIDIA','E04':'沙泽尔 诺姆 谷歌','E05':'扎克伯格 Meta 脸书','F01':'阿斯内斯 量化 AQR','F02':'微软 纳德拉 萨提亚','F03':'迈尔斯 惠普 HPE 财务','F04':'黄仁勋 英伟达 NVIDIA','F05':'阿莫代伊 达里奥 Anthropic','F06':'迪伦 帕特尔 SemiAnalysis','F07':'凯特琳 摩根士丹利'}
 assert set(aliases)==set(r['key'] for r in rs)
 s=loadstr(p).replace("let topic='全部'",'const aliases='+json.dumps(aliases,ensure_ascii=False)+";\nlet topic='全部'").replace('[r.key,r.topic,','[r.key,aliases[r.key],r.topic,').replace("$('count').textContent", """$('source').textContent=r.key==='X01'?'查看年报引文 · 第 4 页 ↗':'查看文字稿 ↗';
 $('count').textContent""").replace("英文原句取自节目文字稿或字幕，中文为译文。","英文按节目文字稿或字幕连续摘录，个别口头重复依文字稿省略，中文为译文。").replace('原片链接预留几秒','原片链接预留约三秒')
 put(p,s)
 cs=read(old/'radar/cards8.json')
 finan=[r for r in rs if r['key'][0]=='F']
 for c,r in zip(cs,finan):
  assert c['id']==r['key'] and c['url']==r['url']
  c.update(pure=True,lines=r['lines'],shots=r['shots'],sec=r['sec'],title=r['headline']+'？')
  if c['id']=='F07':c.update(note='她在回顾一次历时九个月的应用试点，讨论今天的验证速度。原片保留了更多口语细节，此处按视频字幕节选。不能据单个案例推断整个行业的部署周期。')
  if c['id']=='F04':c.update(note='主持人问英伟达为什么不自己做大型云服务商。黄仁勋接着谈到，有些基础平台工作如果他们不做，就很难有人去做。这段讨论的是企业分工。',check='选一个模型部署场景，比较自建设施和租用算力的交付时间、现金需求与闲置风险。将合同里查不到的折扣和利用率单列为假设。')
  if c['id']=='F02':c.update(note='这里的 scaffolding 指围绕模型构建的工具、流程和运行环境。微软的整体营业利润率无法直接拆出模型与应用各自的利润。节目稿与视频时钟有差异，链接按播放器定位。')
 nf=sum(len(c['shots']) for c in cs)
 put(srcdir/'cards8.json',json.dumps(cs,ensure_ascii=False,indent=2))
 def rd(f):return loadstr(old/f)
 put(srcdir/'finance.js',rd('radar/finance.js').replace('z=c.lines.slice(0,c.pure?5:1)','z=c.lines').replace('追到一笔账</h1>','追到一笔账</h1><a href="访谈原话长图.html">全部 34 张双语长图 ↗</a>').replace('35 张原片截图　/　2024–2026',str(nf)+' 张原片截图　/　2025–2026').replace('下载 35 帧出处与字幕','下载逐帧出处与字幕').replace("截图来自同一节目，按主题编排。","截图选自原话所在时段，按发言顺序排版。").replace("视频总库</h1>","视频总库</h1><a href=\"访谈原话长图.html\">原话长图与视频 ↗</a>"))
 put(srcdir/'test_finance.py',rd('radar/test_finance.py').replace('self.assertEqual(len(x[\'shots\']),5)',"""self.assertTrue(3<=len(x['shots'])<=6)
            self.assertTrue(x['pure'])
            self.assertTrue(all(x['sec']<=z['fromSec']<=z['toSec']<=x['sec']+30 for z in x['shots']))
            self.assertEqual(len(set(z['frame'] for z in x['shots'])),len(x['shots']))"""))
 head='新图集「访谈原话长图.html」收录 34 段英文原话和中文翻译。请保留「双语访谈叠屏」「金融访谈叠屏」两个同级图片目录。「访谈对读.csv」列出 17 组对读。「访谈原话与视频.csv」列出原片、起止位置、文字出处及延伸问题。'
 put(v/'使用说明.txt',rd('使用说明.txt').replace('打开「BGE全量',head+'\n\n打开「BGE全量').replace('先看「AI金融','金融专题可看「AI金融'))
 put(v/'项目说明.md',rd('项目说明.md').replace('[BGE 全量检索]', '[34 张双语访谈长图](访谈原话长图.html)　·　[逐条原话和视频](访谈原话与视频.csv)\n\n[BGE 全量检索]'))
 s=rd('AI金融研究笔记.md')
 a,b=s.index('| [Cliff Asness'),s.index('继续看 [Fieldguide')
 s=s[:a]+'\n'.join('| ['+r['person']+'，约 '+r['time']+']('+r['link']+') | '+r['headline']+' | '+r['question']+' |' for r in finan)+'\n\n'+s[b:]
 s=s[:s.index('[35 帧中英')] + f'[金融专题的 {nf} 帧中英字幕和出处](双语叠屏出处.csv)对应七段访谈。画面选自同一段发言，英文按节目稿或字幕节选，中文为译文。播放器读数用来定位画面，无法表示逐字口型。点击原片会提前约三秒开始播放。另可查看[完整的 34 张图集](访谈原话长图.html)和[视频定位清单](访谈原话与视频.csv)。'+s[s.index('原库还有 17 期'):]
 put(v/'AI金融研究笔记.md',s)
 print('finance frames',nf)
if __name__=='__main__':update()
