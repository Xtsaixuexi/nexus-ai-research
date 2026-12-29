# 从公开提案到版本发布，能看到多长的观察窗口？

2026 年 12 月 21 日的数据快照。用 GitHub 的 PR 创建、合并、版本发布三个时间回答一个具体问题。已在发布说明中出现、且有完整合并记录的 PR，通常在发布前多久开始留下记录？

**48 条完整记录中，45 条的创建时间早于发布至少一天。等到合并时再看，仍有 38 条保留了一天以上的观察窗口。** 如果研究资源有限，可以先关注已合并的候选项，把尚未合并的提案另列为待查线索。这一建议需要用未来的监测记录检验。

| 固定发行版 | 本仓引用数 | 抽样 | 三段完整 | 创建到发布中位数 | 合并到发布中位数 |
|---|---:|---:|---:|---:|---:|
| [Transformers v5.27.0](https://github.com/huggingface/transformers/releases/tag/v5.27.0) | 41 | 16 | 16 | 81.1 小时 | 13.1 小时 |
| [OpenAI Agents Python v0.28.0](https://github.com/openai/openai-agents-python/releases/tag/v0.28.0) | 71 | 16 | 16 | 168.5 小时 | 165.1 小时 |
| [vLLM v0.35.0](https://github.com/vllm-project/vllm/releases/tag/v0.35.0) | 535 | 16 | 16 | 759.8 小时 | 491.8 小时 |
| [PyTorch v2.16.0](https://github.com/pytorch/pytorch/releases/tag/v2.16.0) | 173 | 16 | 0 | 无数据 | 无数据 |
| 总计 | 820 | 64 | 48 | 179.5 小时 | 165.1 小时 |

每一列分别计算。逐条计算创建至合并，中位数为 19.6 小时。不能由表中两列中位数相减得到。

## 两条可以现场核查的记录

- [Transformers #51833](https://github.com/huggingface/transformers/pull/51833) 于 12 月 7 日 13:30 创建，14:12 合并，17:05 发布。按天翻阅有可能错过这段约 3.6 小时的窗口。
- [vLLM #58986](https://github.com/vllm-project/vllm/pull/58986) 于 9 月 28 日创建，11 月 11 日合并，12 月 8 日出现在本次选取的发布说明。创建到这条发布记录相隔约 71 天。这个时间差不能用来宣称功能首次上线时间。

## 证据和取样

对四个固定发行版的正文提取本仓库 PR 链接，包含 GitHub 标为 pull_request 的悬浮卡链接，按首次出现顺序去重。对长度 L 的列表取从 0 到 15 的整数 i，位置为 floor(i × (L − 1) / 15)，从零计数。样本包含首尾，不因为标题或延迟更换样本。

用公开 PR 页的 createdTime、mergedTime、state 和发布页 released this 的 UTC 时刻，要求状态为 MERGED 且三个时刻不倒序。所有结果统一用 UTC 记录。PyTorch 抽中的 16 条状态为 CLOSED，缺少 mergedTime，例如 [#203621](https://github.com/pytorch/pytorch/pull/203621)，全部剔除。无法由此推断相关代码被放弃。未用提交、标签或关闭时刻补值。

交叉核对覆盖全部四版的 [GitHub Release 接口](https://docs.github.com/en/rest/releases/releases) published_at 和 prerelease 字段，以及 [Pull Request 接口](https://docs.github.com/en/rest/pulls/pulls) 的六条抽查记录。抽查编号为 Transformers #51833、#51483，OpenAI Agents Python #6749，vLLM #59209、#68043 和 PyTorch #203621。时间与网页字段一致，四版均未标为预发布。

## 不能推出什么

这是固定发行版的事后条件样本。发布说明可能增删或引用早已上线的工作，PR 创建时是否已公开也没有完整历史证明。没有观察未发版项目的分母，无法估算命中率、误报率、市场回报或系统实际抢先了多久。不同仓库发布节奏差异很大，不能把 179.5 小时套到所有项目。实测价值需要保留本机首次收录时间，并跟踪未来确认、否定和仍未决的全部候选。

## 重做和检查

脚本使用 Python 3.10 或更高版本的标准库。在脚本所在目录运行下列命令。

- python benchmark.py 根据 benchmark.json 的 evidence 字段离线重新抽样、计算并逐项核对。离线检查能验证内部一致性，不能替代重新查源。
- python benchmark_tests.py 执行七项检查，包括时间倒序、错误补值、来源混入和导出。
- python benchmark.py --csv review.csv 导出完整样本，使用电子表格可打开的 UTF-8 编码。
- python benchmark.py --rebuild new.json 联网重读四个固定版本及 64 条 PR。目标文件必须尚不存在，以保护已冻结的基线。网页结构变化、访问限制或资料更新都可能导致失败或结果变化。脚本不下载源码，不执行仓库程序，不在后台运行。
