const video=(id,s)=>'https://www.youtube.com/watch?v='+id+(s?'&t='+s+'s':'')
const X=(handle,id)=>'https://x.com/'+handle+(id?'/status/'+id:'')
const gh=p=>'https://github.com/'+p, paper=id=>'https://arxiv.org/abs/'+id
const bos='https://www.boson.ai/',pre='https://deepmind.google/blog/alphaevolve-a-gemini-powered-coding-agent-for-designing-advanced-algorithms/'
const topics=['李沐与 Meta','语音与产品','自动科研','视觉与工程','研究方法']
const maps=[
['一篇论文，两条不同的联系','read',
['李沐','动手学深度学习','Aston Zhang','Boson AI','Llama 3','AI at Meta','','Zuckerberg','Dwarkesh Patel'],
[[0,4,'精读','read'],[0,1,'合著','d2l'],[1,2,'合著','d2l'],[2,4,'贡献','aston'],[4,5,'团队','aston'],[0,3,'创办','bos'],[4,7,'讨论','zuck'],[7,8,'对谈','zuck']]],
['从研究者到语音产品和用户反馈','issue',
['Alex Smola','李沐','交大学生','Boson AI','V2 讨论 #104','nanonomad','Higgs Audio V2','Higgs TTS 3','Higgs TTS 3.1'],
[[1,4,'回应','issue'],[4,5,'提问','issue'],[3,4,'仓库','issue'],[0,3,'创办','bos'],[1,3,'创办','bos'],[1,2,'问答','career'],[3,6,'开源','issue'],[3,7,'发布','tts'],[7,8,'迭代','tts31']]],
['同一位主持人，两种自动实验方法','np',
['Karpathy','Sarah Guo','Kohli 与 Balog','autoresearch','No Priors','DeepMind','固定实验预算','','AlphaEvolve'],
[[1,2,'对谈','np'],[0,1,'对谈','kar'],[1,4,'主持','np'],[2,5,'来自','np'],[5,8,'发布','ae'],[0,3,'开发','kar'],[3,6,'采用','kar']]],
['从研究讨论到框架和应用','vision',
['Lex Fridman','Yann LeCun','V-JEPA 2','PyTorch 问答','Meta','DINOv3','Intel 工程师','树冠高度测绘','Transformers'],
[[4,5,'发布','vision'],[5,7,'应用','vision'],[5,8,'支持','vision'],[0,1,'访谈','world'],[1,2,'署名','world'],[2,4,'代码','world'],[3,4,'同场','qa'],[3,6,'同场','qa']]]
]
const feeds=[
['李沐 · Mu Li','个人','mu_li','mli65','论文精读、模型训练与语音产品。X 仅为第三方索引中的候选账号，尚未获本人主页确认。团队发布可查 @boson_ai。',gh('mli/paper-reading'),0],
['Boson AI','团队','','boson_ai','跟进团队的技术发布，再到开源项目找用户反馈。',bos+'about',1],
['AI at Meta','团队','AIatMeta','AIatMeta','追踪 Llama、视觉模型与研究演示，沿论文署名找到研究者。','https://ai.meta.com/research/',0],
['No Priors','访谈','NoPriorsPodcast','NoPriorsPod','一档节目连接 Karpathy 和 DeepMind 研究者，适合对照两种自动科研方法。',video('2Fs6VZpsiMQ'),2],
['Andrej Karpathy','个人','AndrejKarpathy','karpathy','把自动实验的思路迁移到小规模搜索和评测。','https://karpathy.ai/',2],
['Google DeepMind','团队','googledeepmind','GoogleDeepMind','看算法搜索、科学发现和自动评估，留意对实验条件的说明。',pre,2],
['PyTorch Foundation','团队','PyTorch','PyTorch','看版本直播问答，核查论文中的方法是否进入正式版本。','https://pytorch.org/',3],
['Aston Zhang','个人','','astonzhangAZ','连接《动手学深度学习》初版和 Llama 3 的研究者。','https://www.astonzhang.com/',0],
['Dwarkesh Patel','访谈','DwarkeshPatel','dwarkesh_sp','访谈含文字稿，适合研究开源决策和算力投入。','https://www.dwarkesh.com/p/mark-zuckerberg',0],
['Sarah Guo','个人','','saranormous','跟进 No Priors 访谈嘉宾及追问，从研究思路看到产品选择。',video('2Fs6VZpsiMQ'),2],
['Matej Balog','个人','','matejbalog','AlphaEvolve 的研究参与者，关注算法搜索与评估。',video('2Fs6VZpsiMQ'),2],
['Pushmeet Kohli','个人','','pushmeet','从科学问题出发，区分可自动打分的任务与需要专家判断的任务。',video('2Fs6VZpsiMQ'),2],
['Yann LeCun','个人','','ylecun','对照世界模型、视频预测与自监督学习的访谈和后续论文。','https://lexfridman.com/yann-lecun-3',3],
['Lex Fridman','访谈','lexfridman','lexfridman','看世界模型和语言模型的分歧，记录当时的假设。',video('5t1vTLU7s40'),3],
['OpenAI','团队','OpenAI','OpenAI','关注自动研究、验证机制和长时间任务。','https://openai.com/',4],
['Anthropic','团队','anthropic-ai','AnthropicAI','从团队圆桌进入模型可解释性、幻觉和自我报告问题。','https://www.anthropic.com/',4]
]
const events={}
function entry(id,topic,date,type,title,people,body,idea,links){events[id]={id,topic,date,type,title,people,body,idea,links}}
entry('read',0,'2024.07–09','公开解读','李沐如何拆解 Llama 3.1 论文？','李沐 → Meta 的 Llama 3 论文','精读目录从导言、预训练数据、模型讲到训练基础设施和训练过程。可以确认李沐讲过这篇论文，不能据此认定他和 Meta 团队有直接对话。','任选一期，把讲者的解释与论文原文对照，记录哪些是作者结论、哪些是讲者判断。',[['YouTube · 导言',video('-PztagF3wQE')],['五期目录',gh('mli/paper-reading')],['论文',paper('2407.21783')]])
entry('d2l',0,'2023','共同署名','一本书里的研究者网络','李沐、Aston Zhang、Zachary C. Lipton、Alex Smola','《动手学深度学习》初版列出这四位作者。这里用初版署名，避免把后续版本的作者信息混在一起。','沿作者主页追踪后续论文和开源项目，找可能相关的研究方向。',[['初版署名','https://classic.d2l.ai/'],['新版说明','https://d2l.ai/']])
entry('aston',0,'2024.07','共同署名','从合著者走到 Meta 论文','Aston Zhang → Llama 3','Aston Zhang 的个人主页将自己列为 Llama 3 核心贡献者，论文的作者列表也包含其姓名。可确认的是这项贡献，不能据此推断今天的职位。','研究选题时可以沿这条关系找论文与公开讲座，再核实作者当前研究兴趣。',[['个人主页','https://www.astonzhang.com/'],['论文署名',paper('2407.21783')]])
entry('zuck',0,'2024.04.18','直接交流','当时为什么讨论开源和算力？','Dwarkesh Patel ↔ Mark Zuckerberg','两人围绕 Llama 3、开放模型、定制芯片和能源限制展开讨论。节目早于 7 月的 Llama 3.1 论文，不能用后来的成果替代当时的观点。','找一项当时的预期，再用随后发布的技术资料检验，练习区分预测和已知事实。',[['YouTube · 访谈',video('bc6uFV9CJGg')],['节目文字稿','https://www.dwarkesh.com/p/mark-zuckerberg']])
entry('career',1,'2024.08.23','直接交流','读博、工作和创业怎么取舍？','李沐 ↔ 上海交大学生','校方报道记录了大模型技术、产品化和学生问答。讲座与视频上传日期不同，此处采用活动日期。','把你在意的一项取舍写下来，标注它依赖的资源和个人条件。',[['交大报道','https://news.sjtu.edu.cn/zhxw/20240902/201475.html'],['校方视频','https://www.bilibili.com/video/BV1dHWkewEWz/']])
entry('bos',1,'2023','共同创办','从书籍合著到共同创业','李沐、Alex Smola → Boson AI','公司介绍确认两人在 2023 年共同创办 Boson AI。合著和创业是两条不同的关系，各有独立证据。','从学术履历转向产品文档，找研究兴趣如何变成工程问题。',[['公司介绍',bos+'about'],['团队名单',bos+'about/team'],['初版作者','https://classic.d2l.ai/']])
entry('issue',1,'2025.08.05–06','直接交流','为什么读到拟声词时偶尔会多出音效？','nanonomad ↔ beckybyte、李沐（mli）','用户描述音效出现的条件，贡献者追问输入，用户补充提示词和参数，李沐在同一讨论中回应。这个案例提供了线索，尚不能说明发生频率或成因。','做一组仅改变拟声词的配对句子，固定其他参数，多次生成并盲听，记录额外音效的比例。',[['GitHub · 完整讨论',gh('boson-ai/higgs-audio/issues/104')],['mli 主页',gh('mli')],['X · V2 发布线索',X('boson_ai','1947738722629492780')],['X 链接出处','https://directory.libsyn.com/episode/index/show/eb8db28e-503a-471d-a9c6-2b39a3434c0d/id/37543550']])
entry('tts',1,'2026.06.04','团队发布','把语音演示和技术文档放在一起','跟李沐学 AI × Boson AI','李沐频道的 Higgs TTS 3 视频简介指向同日团队文章。文章贡献者中列有 Mu Li。这里记录产品展示，没有认定发生访谈。','选两类实际业务句子，把读错数字、停顿和语气偏差分开评分。',[['YouTube · 演示',video('i2PJeaywDew')],['团队原文',bos+'blog/higgs-audio-v3-tts']])
entry('tts31',1,'2026.12.02','团队发布','版本升级后，哪些指标还能比较？','Boson AI → Higgs TTS 3.1','团队在发布页交代了本轮统一评测方式与上一版报告的差异。两篇发布稿中的数字不能直接相减来估算提升。','为语音产品建立同一组回归测试。先向开发者展示一份误读清单，了解他们是否愿意为持续复测付费。',[['团队发布页',bos+'blog/higgs-tts-3-1'],['X · 团队线索',X('boson_ai','2128304268134199645')],['X 链接出处','https://hotwired.news/voiceai/weeks/2026-W49/']])
entry('np',2,'2025.06.26','直接交流','评估器如何决定 AI 能发现什么？','Sarah Guo ↔ Pushmeet Kohli、Matej Balog','No Priors 访谈的两位嘉宾来自 Google DeepMind。19:42 讨论自动评估的限制，25:21 讨论自我改进，31:50 转向人类科学家的角色。','把“找资料”改成可打分任务。限定检索次数，看 AI 能找出多少有一手证据的关系。',[['YouTube · 19:42',video('2Fs6VZpsiMQ',1182)],['25:21',video('2Fs6VZpsiMQ',1521)],['31:50',video('2Fs6VZpsiMQ',1910)],['团队原文',pre]])
entry('ae',2,'2025.05.14','团队发布','哪些发现可以由程序判分？','Google DeepMind → AlphaEvolve','研究团队将模型生成的候选程序交给自动评估器，再依据结果继续搜索。Matej Balog 的发布帖可从同期索引定位。','选择结果容易验证的小任务，如文献去重，避免只让另一个模型主观打分。',[['DeepMind 原文',pre],['X · 研究者线索',X('matejbalog','1922744035913130127')],['X 链接出处','https://www.techmeme.com/250515/h0725']])
entry('kar',2,'2026.03.20','直接交流','怎样让智能体连续做实验？','Sarah Guo ↔ Andrej Karpathy','No Priors 在 15:51 进入 AutoResearch，在 22:45 讨论 AI 时代的技能。仓库的原始训练实验需要一张 NVIDIA GPU。','只借用提出修改、固定预算评测、保留或撤销的流程。把训练换成普通电脑能运行的文本排序实验。',[['YouTube · 15:51',video('kwSVtQ7dziU',951)],['22:45',video('kwSVtQ7dziU',1365)],['项目仓库',gh('karpathy/autoresearch')],['X · 仓库引用 1',X('karpathy','2029701092347630069')],['X · 仓库引用 2',X('karpathy','2031135152349524125')]])
entry('qa',3,'2026.12.18','直接交流','工程团队在版本问答中关注什么？','PyTorch Foundation × Meta、Thinking Machines Lab、Intel','官方活动页列出 Meta 的 Kapil Sharma、Andrey Talman，Thinking Machines Lab 的 Nikita Shulga 和 Intel 的 Eikan Wang。节目议题包含服务预编译、Apple 芯片和混合专家模型。','把节目议题与版本记录逐项核实。共同参加活动只能说明同场答疑，无法说明商业合作。',[['YouTube · 问答',video('FollDsMrcsw')],['活动名单','https://pytorch.org/event/pytorch-2-16-release-live-qa/'],['版本记录',gh('pytorch/pytorch/releases/tag/v2.16.0')]])
entry('vision',3,'2025.08.14','团队发布','同一模型如何从发布走向应用？','AI at Meta、Maximilian Seitzer → DINOv3','论文署名与团队视频可以相互核实。团队和作者在 X 的同题发布可从索引定位，未核实相互回复。官方仓库随后记录了 Transformers 支持和树冠高度测绘应用。','用发布、框架支持、具体应用三个日期来记录技术扩散。进入框架并不能证明已经获得收入。',[['YouTube · 发布',video('-eOYWK6m3i8')],['论文',paper('2508.10104')],['应用及版本',gh('facebookresearch/dinov3')],['X · 团队线索',X('AIatMeta','1956027795051831584')],['X · 作者线索',X('maxseitzer','1956029421602623787')],['X 链接出处','https://ethanbholland.com/2025/08/15/multimodal-ai-news-week-ending-08-15-2025/']])
entry('world',3,'2024.03.07','直接交流','世界模型要学会预测什么？','Lex Fridman ↔ Yann LeCun','节目 38:51 进入 V-JEPA。后来发布的 V-JEPA 2 论文将 Yann LeCun 列为共同作者。访谈和续作对应不同时间、不同版本。','把访谈中提出的目标和后续论文的评价任务逐项对照，再找尚未覆盖的问题。',[['YouTube · 38:51',video('5t1vTLU7s40',2331)],['V-JEPA 2 论文',paper('2506.09985')],['开源代码',gh('facebookresearch/vjepa2')]])
entry('interp',4,'2025.08.15','直接交流','能相信模型对自身的解释吗？','Anthropic · Josh Batson、Emmanuel Ameisen、Jack Lindsey','团队讨论如何研究模型内部机制。20:39 转向模型自述是否可信，25:17 谈幻觉。','为同一答案找独立证据，比较回答正确率和引用能否支撑结论。',[['YouTube · 20:39',video('fGKNUvivvnc',1239)],['25:17',video('fGKNUvivvnc',1517)]])
entry('math',4,'2026.04.28','直接交流','如何区分文献搜索与原创研究？','Andrew Mayne ↔ Sébastien Bubeck、Ernest Ryu','OpenAI 播客讨论自动研究者和证明核验。21:26 转入自动研究，33:52 聚焦验证，36:00 讨论理解不足的风险。','把研究笔记中的陈述分成已有结论、新猜想、独立验证三类。',[['YouTube · 21:26',video('9-TVwv6wtGQ',1286)],['33:52',video('9-TVwv6wtGQ',2032)]])

