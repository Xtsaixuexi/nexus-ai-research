"""CPU BGE search over five published CSVs. Import and audit need only the standard library."""
import argparse
import csv
import datetime
import functools
import hashlib
import json
from pathlib import Path
import re
import sys
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parent.parent
FILE = Path(__file__).with_suffix(".json")
SOURCES = {
    "访谈": "访谈视频总索引.csv",
    "X 精读": "X热帖Benchmark/01_精读36.csv",
    "金融论文": "金融论文与报告.csv",
    "季度财报": "四家公司季度财报.csv",
    "访谈原话": "访谈原话与视频.csv",
}
COMPANIES = {"MSFT": "微软 Microsoft", "AMZN": "亚马逊 Amazon",
             "META": "Meta", "GOOGL": "谷歌母公司 Alphabet"}

# Fixed before the first model run. One expected source per question, no post-hoc relabeling.
PROBES = (
    ("想找李沐回母校聊自己为什么做研究的那次访谈。", "video:li"),
    ("电话里我插了句嘴，语音机器人该先让哪个模块停下来？想听访谈。", "video:tw1"),
    ("想看在 Excel 里删掉预测公式，再让 AI 把财务三表搭回去的演示。", "video:fin7"),
    ("只有 8GB 显存，靠硬盘和内存分担训练要付出什么代价？", "x:2131392441144205573"),
    ("哪条消息给出了 Boson 跨一百多种语言测试语音克隆的公开基准？", "x:2128319561967550897"),
    ("有没有让个人助理在模拟生活里连续几个月追踪目标的评测？", "x:2131450635992412449"),
    ("预测公司每股收益时，模型报出的八成置信区间真的够准吗？想找实证论文。", "paper:2610.38293"),
    ("有没有用同一家公司别的季度当干扰项，考模型能否找对财报的研究？", "paper:2608.07400"),
    ("亚马逊 2026 年第三季度，经营产生的钱够不够支付购建资产的现金支出？", "sec:AMZN:2026Q3"),
    ("微软 2023 年自然年第一季度的营业收入和营业利润是多少？", "sec:MSFT:2023Q1"),
    ("想找那句提醒量化研究员小心把模型做得过于复杂、贴合历史样本的原话。", "quote:F01"),
    ("实验和直觉冲突时，什么能让研究者继续追下去？想回看说这句话的片段。", "quote:E03"),
)

# Paired rewrites fixed after the original test but before any scores for these
# rewrites. Retain the original target even when several sources become plausible.
STRESS = (
    "想找一段国内高校的访谈，聊一个人为什么愿意长期投入一件事。",
    "聊天时两边同时开口，怎么让机器及时把说话的机会让给人？",
    "有没有现场演示把表格里的公式擦掉，再让助手把利润、资产负债和现金流的预测连起来？",
    "训练模型时显卡装不下，借用电脑的内存和硬盘到底要付出多大的速度代价？",
    "想找一条公开测试的消息，看看复刻同一个人的嗓音，换到很多小语种还准不准。",
    "怎样考察一个助手能否在虚拟生活中照管几个月的日常琐事？",
    "预测企业下一季能赚多少钱时，算法给的上下限有多大把握能包住实际结果？",
    "考查系统找财务证据时，能不能故意混进同一家企业别的报告期的相似段落？",
    "美国那家做电商也做云服务的巨头，2026 年七到九月日常业务流入的净现金够不够添置固定资产？",
    "做操作系统和办公软件的那家企业，2023 年头三个月的营收和经营利润是多少？",
    "做交易时，历史行情里看起来很灵的复杂算法可能掉进什么陷阱？我想听当事人的原话。",
    "想回看一位科学家谈坚持的片段，试出来的结果和预想相反时，还有什么能支撑他？",
)

def _csv(label):
    with (ROOT / SOURCES[label]).open(encoding="utf-8-sig", newline="") as fh:
        yield from csv.DictReader(fh)

def _clean(s):
    return " ".join(s.split())

def _url(url):
    u = urlsplit(url)
    if (u.scheme != "https" or not u.hostname or "." not in u.hostname or u.username
            or u.password or re.search(r'[\x00-\x20\s\\<>"]', url)):
        raise ValueError("无效来源链接 " + url)
    return url

def rows():
    """Use the published source order. Independent artifacts may share an original video."""
    out = []
    def add(key, label, date, url, title, *parts):
        datetime.date.fromisoformat(date)
        title = _clean(title)
        text = " · ".join(_clean(x) for x in (title, *parts) if x.strip())
        if not title or not key.split(":")[-1]:
            raise ValueError("缺少标题或编号 " + key)
        out.append(dict(id=key, title=title, text=text, url=_url(url), type=label, date=date))

    for t in _csv("访谈"):
        link = t["优先观看"] or t["YouTube"] or t["哔哩哔哩"] or t["原站或相关材料"]
        add("video:" + t["编号"], "访谈", t["节目日期"], link,
            t["嘉宾"] + "｜" + t["标题或研究问题"], t["类型"], t["节目"],
            t["主持或采访"], t["章节线索"], t["可验证问题"])
    for t in _csv("X 精读"):
        link = t["原帖"]
        sid = urlsplit(link).path.split("/")[-1]
        if not sid.isdecimal():
            raise ValueError("X 编号异常 " + link)
        add("x:" + sid, "X 精读", t["发帖 UTC"][:10], link, t["标题"],
            t["显示名"], "@" + t["账号"], t["方向"], t["作者观点与核对结果"],
            "待检验：" + t["下一步检验"])
    for t in _csv("金融论文"):
        link = t["来源链接"]
        slug = urlsplit(link).path.rstrip("/").split("/")[-1]
        add("paper:" + slug, "金融论文", t["日期"], link,
            t["方向"] + "｜" + t["标题"], t["来源"], t["披露口径"], t["局限"])
    for t in _csv("季度财报"):
        ticker, period = t["代码"], t["自然季度"]
        company = COMPANIES[ticker]
        title = f"{company}（{ticker}）{period[:4]} 年自然年 第{'一二三四'[int(period[-1])-1]}季度 {period}"
        expr = "、".join(k.split(" ")[0] + " " + t[k] for k in t if k.endswith(" 百万美元"))
        add(f"sec:{ticker}:{period}", "季度财报", t["四项齐备日"], t["文件"], title,
            "单位为百万美元，" + expr, "营业利润率 " + t["营业利润率 %"] + "%",
            "现金购建支出占收入 " + t["购建支出占收入 %"] + "%",
            "购建支出口径：" + t["购建口径"], "披露资料齐备日 " + t["四项齐备日"])
    for t in _csv("访谈原话"):
        add("quote:" + t["编号"], "访谈原话", t["日期"], t["原片定位（前留3秒）"],
            t["发言人"] + "｜" + t["标题（编者）"], t["中文翻译"], t["节目或演讲"],
            "约 " + t["原话约始"], t["英文连续节选"])
    if not out or len({r["id"] for r in out}) != len(out):
        raise ValueError("候选为空或存在重复编号")
    return out

def _digest(x):
    return hashlib.sha256(json.dumps(x, ensure_ascii=False, separators=(",", ":")).encode("utf8")).hexdigest()

def _compact(parts):
    """Drop empty, repeated and contained fragments within a single record only."""
    out = []
    for value, limit in parts:
        part = _clean(value or "")[:limit].strip()
        if not part:
            continue
        if any(part.casefold() in old.casefold() for old in out):
            continue
        out.append(part)
    return " · ".join(out)

def _snapshot(data=None):
    if data is None:
        import refresh
        data = refresh.prior(refresh.OUT)
    if not data.get("items"):
        raise ValueError("未读取到本地情报快照，请先检查 AI情报工作台.html")
    result, occurrences = [], {}
    for item in data["items"]:
        # A title may occur under different sources. The URL, not the text,
        # identifies a record. Even repeated URLs retain separate positions.
        url = _url(item["url"])
        uid = _digest(url)[:24]
        occurrences[uid] = n = occurrences.get(uid, 0) + 1
        key = "feed:" + uid + (f":{n}" if n > 1 else "")
        title = _clean(item["title"])
        kind = _clean(item.get("kind") or "动态")
        date = datetime.date.fromisoformat(item["date"][:10]).isoformat()
        if not title:
            raise ValueError("快照记录标题为空 " + key)
        # note and extra often contain template instructions or collection metadata.
        summary = (item.get("extract") or {}).get("summary", "")
        if _clean(summary or "").casefold().startswith(title.casefold()):
            summary = _clean(summary or "")[len(title):].lstrip(" .·-:｜：。")
        text = _compact(((title, 200), (item.get("source"), 90),
                         (item.get("topic"), 44), (summary, 190)))
        result.append(dict(id=key, title=title, text=text, url=url,
                           type="快照 · " + kind, date=date))
    return result

def _refs(data=None):
    if data is None:
        data = json.loads((ROOT / "radar/front_library.json").read_text(encoding="utf-8-sig"))
    result = []
    for ref in data["refs"]:
        title = _clean(ref["title"])
        if not title or not ref["id"]:
            raise ValueError("参考资料缺少编号或标题")
        text = _compact(((title, 160), (ref.get("summary"), 200),
                         (ref.get("check"), 176), (ref.get("locator"), 126)))
        result.append(dict(id="ref:" + ref["id"], title=title, text=text, url=_url(ref["url"]),
                           type="参考资料", date=datetime.date.fromisoformat(ref["date"][:10]).isoformat()))
    if not result or len({r["id"] for r in result}) != len(result):
        raise ValueError("参考资料为空或编号重复")
    return result

def latest_rows():
    """Published candidates plus every snapshot item and reference, in source order."""
    return rows() + _snapshot() + _refs()

def _backend(cache):
    for path in (Path(__file__).parent, Path(cache) / "deps"):
        if path.is_dir() and str(path) not in sys.path:
            sys.path.insert(0, str(path))
    import financebench
    return financebench

@functools.lru_cache(maxsize=1)
def _encoder(cache):
    return _backend(cache).Encoder("zh", Path(cache), 4)

@functools.lru_cache(maxsize=1)
def _documents(enc, texts):
    return enc.encode(list(texts), False, cacheable=False)

# Each source has its own latest value. Keys include the complete ordered texts
# and encoder. A changed snapshot replaces its vectors without evicting the
# shared fixed pool. No snapshot, reference or query vectors are written to disk.
_snapshot_vectors = functools.lru_cache(maxsize=1)(_documents.__wrapped__)
_ref_vectors = functools.lru_cache(maxsize=1)(_documents.__wrapped__)

class _Memory:
    """Cache only the document vectors in RAM. Never persist a user query."""
    def __init__(self, enc, cuts=None):
        if enc.lang != "zh":
            raise ValueError("跨库检索需要中文 BGE 编码器")
        self.enc = enc
        self.cuts = cuts

    def encode(self, texts, isquery, cacheable=True):
        if isquery:
            return self.enc.encode(texts, True, cacheable=False)
        if self.cuts is not None:
            import numpy as np
            i, j = self.cuts
            if not 0 <= i <= j <= len(texts) or not texts:
                raise ValueError("候选为空或分段边界无效")
            vectors, offsets, start = [], [], 0
            for encoder, section in ((_documents, texts[:i]), (_snapshot_vectors, texts[i:j]),
                                     (_ref_vectors, texts[j:])):
                if not section:
                    continue
                matrix, starts = encoder(self.enc, tuple(section))
                vectors.append(matrix)
                offsets.append(starts + start)
                start += len(matrix)
            return np.concatenate(vectors), np.concatenate(offsets)
        return _documents(self.enc, tuple(texts))

def _score(questions, bank, cache, enc, cuts=None):
    fb = _backend(cache)
    encoder = _Memory(enc if enc is not None else _encoder(Path(cache).resolve()), cuts)
    return fb.exact(encoder, questions, [r["text"] for r in bank], cache_queries=False)

def _order(scores):
    return sorted(range(len(scores)), key=lambda i: -scores[i])

def _search(query, cache, enc, latest):
    """Return all results sorted by descending cosine, preserving CSV order on ties."""
    if not isinstance(query, str) or not 0 < len(query.strip()) <= 500:
        raise ValueError("问题限 1 至 500 字")
    bank = rows()
    cuts = None
    if latest:
        n = len(bank)
        bank.extend(_snapshot())
        cuts = (n, len(bank))
        bank.extend(_refs())
    scores = _score([query.strip()], bank, cache, enc, cuts)[0][0].tolist()
    return [dict(bank[j], rank=i, score=scores[j]) for i, j in enumerate(_order(scores), 1)]

def search(query, cache, enc=None):
    return _search(query, cache, enc, False)

def search_latest(query, cache, enc=None):
    return _search(query, cache, enc, True)

def _trial(bank, pairs, cache, enc):
    texts = [q for q, _ in pairs]
    ids = [r["id"] for r in bank]
    if len(set(texts)) != len(pairs) or any(g not in ids for _, g in pairs):
        raise ValueError("测试题重复或参考文献不存在")
    scores, stats = _score(texts, bank, cache, enc)
    queries = []
    for (q, gold), arr in zip(pairs, scores.tolist()):
        rank = _order(arr).index(ids.index(gold)) + 1
        queries.append(dict(text=q, gold=gold, scores=arr, rank=rank))
    ranks = [q["rank"] for q in queries]
    stats.update(n=len(queries), candidates=len(bank), hit1=ranks.count(1),
                 hit5=sum(n <= 5 for n in ranks), mrr=sum(1/r for r in ranks) / len(ranks),
                 counts={k: sum(r["type"] == k for r in bank) for k in SOURCES})
    return queries, stats

def build(cache, enc=None):
    bank = rows()
    if len(STRESS) != len(PROBES):
        raise ValueError("低线索对照须与原题逐项配对")
    rewrites = tuple((q, pair[1]) for q, pair in zip(STRESS, PROBES))
    queries, stats = _trial(bank, PROBES, cache, enc)
    stress, stress_stats = _trial(bank, rewrites, cache, enc)
    repo, rev, model_sha, tok_sha, prompt = _backend(cache).MODELS["zh"]
    return dict(rows=bank, queries=queries, model=repo, revision=rev, modelsha=model_sha,
                tokenizersha=tok_sha, prompt=prompt, sources=SOURCES, stats=stats,
                corpus_hash=_digest(bank), query_hash=_digest(PROBES),
                stress=stress, stress_stats=stress_stats, stress_hash=_digest(rewrites),
                stress_method="首轮之后、对照计算之前固定十二条低线索改写，沿用原题目标。删减线索可能产生多个合理答案，此处仅衡量原材料的排名变化。",
                method="CPU ONNX，中文 BGE 全量余弦，长文取最高分片段，同分按原始顺序。测试为查阅库后、检索前固定的单目标选题，仅用于小样本自检。",
                dates="X 用发帖 UTC 日期，财报用四项数据齐备日，其他沿用原表。")

if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--cache", type=Path, required=True)
    args = ap.parse_args()
    data = build(args.cache)
    FILE.write_text(json.dumps(data, ensure_ascii=False, allow_nan=False, separators=(",", ":")), encoding="utf8")
    for trial, stat in (("queries", "stats"), ("stress", "stress_stats")):
        print(trial, {k: v for k, v in data[stat].items() if k != "chunk_counts"})
        for r in data[trial]:
            print(r["rank"], r["gold"], r["text"])
