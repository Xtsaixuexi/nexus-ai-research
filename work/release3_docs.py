from pathlib import Path
base=Path('work/v3')
p=base/'项目说明.md'
s=p.read_text(encoding='utf-8-sig')
a=s.index('## 一条真实线索')
s=s[:a]+'''## 从哪里开始

[打开离线研究台](AI情报工作台.html)　·　[使用说明](使用说明.txt)　·　[日志可辨识性实验](日志实验.md)　·　[关注清单](AI关注清单.csv)　·　[公开交流记录](公开交流记录.csv)

2026 年 12 月 21 日北京时间 18:51 的快照保留 431 条记录，其中 346 条出现在本轮。60 路来源本轮均未报告采集错误。采集范围和内容覆盖率仍受各平台限制。本轮包含 45 条视频、39 条 X 引用线索。X 的日期和标题来自引用文章，视频说明也可能省略了重要条件。历史库与本轮合计 156 条带额外出处、署名或摘要，其中 147 条有文字摘录。

| 想查清的事 | 在哪里操作 | 怎样核对 |
|---|---|---|
| 李沐和 Meta 之间能确认哪些联系 | 关系探索 → 李沐 × Meta | 点每段关系查看原文，再切换「仅直接交流与共事」 |
| 哪些不同课题可能共享作者 | 交叉阅读 → 论文署名交集 | 看完整姓名，打开两篇原文并核对署名与单位 |
| 一条信息是否被重复计数 | 同账号跨仓记录、X 引用归组 | 比较账号、首次收录时间、引用文章及原页 |
| 读完一篇论文如何设计对照 | 深度拆解 → 17 篇研究笔记 | 分开读作者结果、编辑解读和反例，再写下验证办法 |
| 如何展示一项低成本研究 | 首页 → 运行实验 | 改变可见日志字段，在浏览器复算，或批量比较 16 个字段子集 |

## 两条会改变判断的关系

**李沐与 Meta。** [李沐的精读目录](https://github.com/mli/paper-reading)收录了 Llama 3.1 相关内容，对应 [Meta 的公开发布](https://ai.meta.com/blog/meta-llama-3-1/)。另一条路径经过《动手学深度学习》的合著者 [Aston Zhang](https://www.astonzhang.com/)，他的个人主页列出了对 Llama 的贡献。可以确认作品和作者之间的联系。现有资料不足以确认李沐与 Meta 有直接合作。

**三维重建的两种路线。** [Delta3R](https://arxiv.org/abs/2612.31363) 和 [WorldMirror 3](https://arxiv.org/abs/2612.30758) 在当前索引内有 9 个相同署名。前者研究流式更新，后者研究多视角前馈重建。比较效率应先对齐允许看到的帧和首帧延迟。相同署名无法证明身份或代码复用。

## 如何得到这些关系

公开关系网络包含 41 个节点和 52 条人工整理的关系，每条记录保留原文和陈述方向。查找路径可双向遍历，按步数优先、路径内不重复节点，最多展示六步以内的六条。相邻虚线提示其他可查关系。限定条件下找不到路径，只能说明当前收录的证据不足。

动态关系每次手动更新时重算。本次有 15 个主题可做跨来源、跨类型对读。署名比较先按 arXiv 编号去重，对每篇前 12 位署名的多词姓名统一大小写、空白和字符宽度。至少两个名字相同才提示。跳过在超过 40 篇论文里出现的姓名，最多保留 30 组。此次有两组命中。GitHub 的跨仓记录独立按登录名和仓库编号核对，排除常见机器人账号。近 30 个自然日找到四个跨仓账号、16 条记录。三种自动匹配都不会写入人工关系网络。

'''+s[a:]
a=s.index('**可以继续做的课题')
b=s.index('若要尝试商业化',a)
s=s[:a]+'''**已完成的本地实验关注日志可辨识性。** 三类结果各造 10 条，回复文字复用。按可见字段把完全相同的记录归为一组。在每组里，即使事后知道所有标签，固定给出同一个判断最多也只能判对其中人数最多的一类。只看回复和错误标记时最多判对 20 条，增加是否实际进入工具后可以区分全部 30 条。条件熵由 0.667 bit 降到 0。示例只验证信息缺失的机制，尚未复测真实 SDK 或测量生产发生率。详见[公式与独立留出验证设计](日志实验.md)。

'''+s[b:]
s=s.replace('## 三个现场可复算的结果','## 另外四个现场可复算的结果')
s=s.replace('实验一受 [OpenEvolve','''| 每轮模型费下降就省钱吗 | 试算器假设每轮单价从 0.10 元降到 0.06 元，轮数从 5 次变 15 次 | 整通模型费从 0.50 元升到 0.90 元。继续调整转人工、回拨和解决率可比较每次解决成本 |

试算器的相对比例取自[三国市场的客服研究预印本](https://arxiv.org/abs/2612.30628)。示例中的绝对金额与业务参数都是为计算而设的假设。

实验一受 [OpenEvolve''').replace('179.5 小时 |\\n\\n| 每轮','179.5 小时 |\\n| 每轮')
s=s.replace('50 个 Python 测试','84 个 Python 测试').replace('两组 JavaScript 测试','五组 JavaScript 测试')
s=s.replace('python -B -X utf8 radar/window.py','python -B -X utf8 radar/window.py\nnode radar/trace_audit.cjs')
s=s.replace('这里有一个输入隔离实验，改变运行顺序就会改变排名。','我把两条相似报告转成一项日志实验，同一份记录背后可能有两种真相。我可以算出这种记录至少会导致多少次错判，也能用自己的脱敏数据测试哪些字段有帮助。')
p.write_text(s,encoding='utf-8-sig')
r=Path('work/release2.py').read_text(encoding='utf-8-sig').replace('v2','v3')
a=r.index('files=[Path(f)')
b=r.index('assert all((v3/f).is_file()',a)
r=r[:a]+'''files=[f.relative_to(v3) for f in sorted(v3.rglob('*')) if f.is_file() and '__pycache__' not in f.parts and f.suffix not in ('.zip','.pyc')]
assert all(f.suffix in {'.txt','.md','.html','.cmd','.csv','.py','.cjs','.js','.json','.css'} for f in files)
assert set(f for f in (out/'radar').iterdir() if f.is_file() and not (v3/'radar'/f.name).exists())==set()
'''+r[b:]
Path('work/release3.py').write_text(r,encoding='utf-8')

