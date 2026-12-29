from pathlib import Path
base=Path('work/v9')
p=base/'AI金融研究笔记.md'
s=p.read_text(encoding='utf-8-sig')
s=s[:s.index('## 实验一')]+"""## 实验一　BGE 全量检索能否找齐当季证据

[交互检索](BGE全量检索.html)　·　[逐题复核](BGE逐题结果.csv)　·　[方法与模型](BGE检索说明.md)

固定四家公司 2022 年第一季度至 2026 年第三季度的 356 条财务记录，逐一计算 304 道问题与每条候选的 BGE 余弦相似度。以原始起止日期呈现时，前五名找到全部所需证据的有 107 题。将自然季度和累计季度数写入候选文本后，找齐 198 题。两次合计 216,448 个配对。

提高主要来自直接披露的单季指标。需要将两个累计值相减时，前五找齐数从 11/108 降至 5/108。季度标签可能把前一期的必要证据推远。要验证这一解释，可在独立公司的同类问题上固定问题模板、候选文本和前五判据，分别核对两条证据的名次。

另用 [FinanceBench](https://arxiv.org/abs/2311.11944) 的原始 150 题进行英文整页检索。前五命中任一标注页 122 题、找齐全部标注页 110 题。候选只含 168 个标注页。这里测量的是证据定位，未评估生成答案。

"""+s[s.index('## 实验二'):]
s=s[:s.index('## 手动复算')]+"""## 手动复算

BGE 模型、依赖、自由提问和完整复算命令见 [BGE 检索说明](BGE检索说明.md)。时点题评分与离线一致性检查可在完整包目录中直接运行，文件名换成实际填写的表格。

```powershell
python -B -X utf8 radar/filing_quiz.py 已填写的测试题.csv
python -B -X utf8 radar/verify.py
```

"""+s[s.index('若要独立复算财报面板'):]
p.write_text(s,encoding='utf8')
for file,line in [('使用说明.txt','打开「BGE全量检索.html」查看 2022 至 2026 年财报的逐题排名。双击「启动BGE检索.cmd」用自己的问题检索。当前工作区已备好模型，迁移到新设备时请看「BGE检索说明.md」。'),('项目说明.md','[BGE 全量检索](BGE全量检索.html)　·　[启动与复算](BGE检索说明.md)　·　[年度结果](BGE年度评测.csv)')]:
 f=base/file;s=f.read_text(encoding='utf-8-sig')
 a,b=s.split('\n',1)
 if line not in b:f.write_text(a+'\n\n'+line+'\n'+b,encoding='utf-8-sig' if f.suffix=='.txt' else 'utf8')

