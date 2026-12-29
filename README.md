# Nexus 前沿研究台

围绕 AI 访谈、论文和企业披露，追踪一个想法什么时候被提出、何时出现可核查的证据，以及它在当时有多少预测价值。

## 打开系统

从 GitHub 下载 ZIP 后完整解压，或克隆仓库。用浏览器打开 [outputs/AI前沿总览.html](outputs/AI前沿总览.html)。GitHub 文件页只显示源码。请保留 outputs 下的相对目录。

- [使用说明](outputs/使用说明.txt) 和 [项目说明](outputs/项目说明.md) 介绍模块、数据口径和限制。
- [分析报告](outputs/AI数据分析报告.md) 汇总企业现金流、访谈预测、X 互动和检索评测。
- [访谈长图](outputs/访谈原话长图.html) 配有[双语原话与视频定位](outputs/访谈原话与视频.csv)。[论文研究方法](outputs/论文研究方法.md) 说明样本覆盖。
- [热点选题](outputs/热点选题/热点选题台.html)、[喜剧版](outputs/热点选题/喜剧版/喜剧选题台.html) 和 [观点帖工作室](outputs/观点帖工作室/观点帖模板.html) 可以离线选稿、排版与出图。
- [试音与寄语](outputs/抖音思考短片/录音与寄语Benchmark.html) 带有旁白、字幕、封面和节奏样片。

![访谈双语叠屏预览](outputs/访谈原话预览.png)

## 自检与手动更新

浏览快照无需服务器和 GPU。更新和自检使用 Python 3.10 以上，完整运行前端测试还需要 Node.js。以下命令在仓库根目录执行。

~~~sh
python -B -X utf8 outputs/radar/verify.py
~~~

在 Windows 上也可以运行 outputs 下的「离线自检.cmd」。使用「更新情报.cmd」会联网抓取并改写最新快照。固定评测、编辑稿和历史图片保留原日期。项目不自动发帖。个人笔记和选择存于浏览器，迁移前请从页面导出备份。

自由提问和重新计算向量需要额外模型和依赖。按 [BGE 检索说明](outputs/BGE检索说明.md) 配置，在 outputs 下运行「启动跨库检索.cmd」。对所有候选逐条计算相似度，预计算结果可直接离线查看。

## 文件布局

| 位置 | 内容 |
| --- | --- |
| [outputs](outputs/) | 可单独复制使用的系统，含静态页面、数据、媒体和命令入口 |
| [outputs/radar](outputs/radar/) | 更新、评测、报告生成、页面模板与测试源码 |
| [work/t10](work/t10/) | 双语叠屏渲染脚本、选帧清单和采用的原始帧 |
| [work/t11](work/t11/) | 录音、字幕、旁白和短片制作脚本 |
| [work/x13](work/x13/) 与 [work/x14](work/x14/) | 观点帖排版和 X 观察样本制作 |
| [work/r16](work/r16/) 与 [work/r17](work/r17/) | 研究选题与喜剧版文案、模板和出图脚本 |

## 重新制作内容

以下命令从仓库根目录运行。出图需要 Node.js、Chrome 和本机中文字体。Windows 下先安装锁定的浏览器依赖。

~~~sh
npm ci --prefix work
node work/t10/render.cjs
python -B -X utf8 work/x13/make.py
python -B -X utf8 work/x14/build.py
python -B -X utf8 work/r17/prep.py
python -B -X utf8 work/r17/merge.py
node work/r17/render.cjs
~~~

访谈图生成到 work/v10，观点帖页面在 work/x13/release，X 数据在 work/x14/stage，喜剧版在 work/r17/stage。制作目录与 outputs 分开，请检查后再同步选中的成品。work 只跟踪选用的制作文件，新素材需要使用 git add -f 明确添加。日常研究系统的源码与测试在 outputs/radar。

未包含运行缓存、模型权重、本地包依赖、重复压缩包及淘汰的调试脚本。媒体制作可能另需配音模型、FFmpeg 与相关 Python 依赖。浏览已有作品不需要安装制作工具。

原话与翻译、编辑解读、虚构段子分别标注。公开来源与画面沿用原有权利归属。第三方素材如需对外使用，请先核实许可范围。
