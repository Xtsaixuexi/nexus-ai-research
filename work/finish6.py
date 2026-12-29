from pathlib import Path
import sys,json
p=Path('work/v6')
sys.path.insert(0,str(p/'radar'))
import refresh as r, interviews, valueboard
d=r.prior(r.OUT)
f=p/'radar/value_main.js'
s=f.read_text(encoding='utf8')
s=s.replace("ids.add(r.id);r.alt='';", """ids.add(r.id);r.alt='';r.videos=[];
 const link=new URL(r.url);
 const id=link.hostname==='youtu.be'?link.pathname.slice(1):['www.youtube.com','m.youtube.com','youtube.com'].includes(link.hostname)?link.searchParams.get('v'):'';
 if(id&&/^[-a-zA-Z0-9_]{11}$/.test(id)){
   let url='https://www.youtube.com/watch?v='+id,sec=Number((link.searchParams.get('t')||'0').replace(/s$/,''));
   if(!Number.isInteger(sec)||sec<0||sec>86400)sec=0;
   r.videos.push({url,start:url+(sec?'&t='+sec+'s':''),sec,site:'YouTube'})
 }else if(link.hostname==='www.bilibili.com'&&/^\\/video\\/BV\\w+\\/?$/.test(link.pathname))r.videos.push({url:r.url,start:r.url,sec:0,site:'哔哩哔哩'});
 r.lang='自录';""")
f.write_text(s,encoding='utf8')
f=p/'radar/history.js'
s=f.read_text(encoding='utf8').replace("['','中英文'],['中文','中文'],['英文','英文']","['','所有语言'],['中文','中文'],['英文','英文'],['自录','自录']")
s=s.replace("['video','访谈视频',vid.length+' 期原始视频'","['video','访谈视频',vid.length+' 期视频'").replace("['annual','跨年比较',yearList.length+' 年的跟踪记录'","['annual','跨年比较',yearList.length+' 年访谈'")
s=s.replace("['library','播客目录',D.programs.rows.length.toLocaleString()+' 条索引','8 路公开订阅 · 含未评分内容']","['library','播客目录',D.programs.rows.length.toLocaleString()+' 条索引',D.programs.stats.length+' 路公开订阅 · 含未评分内容']")
s=s.replace("原始目录保留订阅源中的各类长节目","${D.programs.stats.filter(s=>s[2]).length?'部分订阅获取失败，保留旧条目。':''}原始目录保留订阅源中的各类长节目")
f.write_text(s,encoding='utf8')
f=p/'项目说明.md'
s=f.read_text(encoding='utf8')
for a,b in [('21:25 的快照保留 500 条记录，其中 371 条出现在本轮。67 路','22:43 的快照保留 537 条记录，其中 377 条出现在本轮。68 路'),('30 条播客、45 条','35 条播客、45 条'),('合计 185 条','合计 199 条'),('其中 178 条','其中 192 条'),('34 期','131 期'),('前 34 行','表头后的前 131 行'),('李沐的校方访谈日期为 2025 年 5 月','李沐的校方访谈以 [2024 年 10 月 25 日原视频](https://www.bilibili.com/video/BV1zmymYHERs/) 为准'),('7 路播客各取最多 5 期','新线索从 8 路播客各取最多 5 期'),('88 个节点和 116 条','197 个节点和 246 条'),('近 30 个自然日找到四个跨仓账号、16 条记录。','界面显示近 30 个自然日的跨仓样本。'),('重新生成独立地图和 CSV，再运行手动更新','重新生成独立地图和 CSV，执行 `python -B -X utf8 radar/video_index.py` 校验并导出视频表，再运行手动更新')]:s=s.replace(a,b)
s=s.replace('### 三个值得区分的观察','''### 历年选编和视频

[跨年比较](AI交流Benchmark.html)　·　[访谈视频库](AI交流Benchmark.html#video)　·　[直接观看链接表](AI访谈视频清单.csv)　·　[播客目录](AI交流Benchmark.html#library)

按 2022 年至快照日的五个自然年整理。共 131 期，涵盖 31 个栏目或发布方。嘉宾去重后 121 人，主持与采访作者 37 人，身份可交叉。23 期中文。每月都有样本，各年选编密度不同，节目数量不用于估算行业讨论热度。

| 年份 | 已评对话 | 附视频 | 可检索的播客目录条目 |
|---|---:|---:|---:|
| 2022 | 16 | 13 | 217 |
| 2023 | 19 | 15 | 233 |
| 2024 | 21 | 19 | 271 |
| 2025 | 31 | 23 | 329 |
| 2026 至 12 月 21 日 | 44 | 36 | 338 |

视频表按单期去重，共 106 期、109 个链接，其中 104 个 YouTube 和 5 个哔哩哔哩。66 期提供可点击章节。章节依原页面、视频说明或文字稿对齐，广告与后期剪辑可能使时间偏离。102 个 YouTube 链接读到了平台返回的标题和频道，另两期 No Priors 的平台元数据接口未返回标题，已标需核对并列出音频入口。链接按原始页面和公开元数据整理，没有下载媒体，也没有逐个验证能否在每个地区播放。

跨年比较先要求至少两个自然年有样本，按年份覆盖数优先，其次对各年单期均分等权平均。没有样本的年份不按零分计。请同看单期等权分，区别高频出场和稳定跨年。各年评分是本次对旧资料的回看，不能当作过去实际发生的实时预测。对话另一方只纳入本期的明确角色。随口提及、同单位和同场不同环节均不建立直接对话关系。

六条对读路线分别聚焦读博选题、Meta 代码预测、世界模型、评测饱和、语音中断与研发交付。相关论文、演讲和工程记录单独列示。例如 [2025 年 Meta 对谈](https://www.dwarkesh.com/p/mark-zuckerberg-2) 里有关于 Llama 研发代码的时间判断。后来的 [Forum 工程实践](https://engineering.fb.com/2026/10/15/ml-applications/how-meta-built-forum-ai-native-engineering/) 对象不同，因此保留为证据不足。

播客目录按原始订阅可得范围整理，含其他领域和非访谈内容。排除可识别的预告、剪辑和不足十分钟的节目，未知时长保留，按单集 URL 合并。只有音频入口的也会注明。目录与已评对话可能相交，不得相加。选编优先使用原始单集公布日，目录使用北京时间。旧条目在源失效时保留。手动更新从同一批订阅数据重建目录与最近候选，不主动访问音视频链接。

### 三个值得区分的观察''')
f.write_text(s,encoding='utf8')
f=p/'使用说明.txt'
s=f.read_text(encoding='utf8').replace('34 期','131 期').replace('本版内置','''先看「跨年比较」。按嘉宾、主持与采访、技术方向切换。每行显示有样本的年份和各年均分，点开可沿时间查看原话出处。要查某一年，在人物、单期对话或技术观点的「选年份」中选择。各年份表示节目公开年份，未对全部历史访谈做穷尽收录。

「视频库」可以按年份、平台、语言和方向筛选。可点击时间跳到章节，或选择从头看。点「低算力读博」直达陈天奇讨论资源约束的片段。另存的 AI访谈视频清单.csv 可以在表格软件中筛选，含原始链接、关键章节、备用入口与验证问题。两个需要另行确认播放状态的链接附备用音频。视频只在点击后跳转到外部平台。

打开「播客目录」可搜索 2022 年以来的节目索引，包括未审核和非 AI 节目。目录来自 8 路公开订阅的可用档案，覆盖范围随订阅源而变。未评分条目不会进入人物或观点榜。手动录入 YouTube、哔哩哔哩的标准视频地址也会在本机视频库中出现。

本版内置''')
f.write_text(s,encoding='utf8')
r.OUT.write_text(r.render(d),encoding='utf8')
valueboard.write(d)
Path('work/release6.py').write_text(Path('work/release5.py').read_text(encoding='utf-8-sig').replace('v5','v6'),encoding='utf8')

