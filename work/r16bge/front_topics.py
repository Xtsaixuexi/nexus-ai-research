"""Manual CPU BGE scan of all locally saved news items for seven research topics."""
import argparse
import json
import os
import tempfile
from pathlib import Path

import bge_live
import front_bge
import refresh

FILE = Path(__file__).with_suffix(".json")
QUESTIONS = {
    "audit": "怎样验证财报问答的数字、单位和报告期与原始表格一致？Financial statement QA, SEC filings, numerical table reasoning, evidence attribution and factual verification.",
    "quant": "冻结模型后，量化策略的预测力能否经受样本外检验？Financial time series forecasting, out-of-sample backtesting, look-ahead bias, overfitting and data leakage.",
    "capex": "云厂商扩建数据中心时，GPU 租赁价格、利用率和现金流如何变化？AI infrastructure investment, GPU cloud rental prices, data center capex, utilization and free cash flow.",
    "budget": "单卡本地部署小模型时，量化和长上下文如何影响峰值显存与推理延迟？Local LLM inference on a single GPU, low-bit quantization, KV cache memory and decoding latency.",
    "memory": "长期智能体怎样更新过时事实而保留其他记忆？Long-horizon AI agents, multi-session memory editing, selective forgetting, retrieval and consistency evaluation.",
    "science": "固定实验次数和算力预算后，自动科研智能体还能提高成功率吗？Autonomous scientific research agents, hypothesis generation, reproducible experiments and compute-matched evaluation.",
    "voice": "李沐团队 Boson AI 的语音助手怎样识别用户打断并及时停止播报或操作？Real-time full-duplex voice agents, streaming TTS, barge-in detection and interruption latency.",
}

def build(cache):
    library = json.loads((FILE.parent / "front_library.json").read_text(encoding="utf-8-sig"))
    ids = [t["id"] for t in library["topics"]]
    if len(ids) != len(QUESTIONS) or set(ids) != set(QUESTIONS):
        raise ValueError("专题列表已变化，请先同步研究问题。")
    snapshot = refresh.prior(refresh.OUT)
    items = snapshot["items"]
    bank = front_bge._snapshot(snapshot)
    if ([x["url"] for x in items] != [x["url"] for x in bank]
            or refresh.prior(refresh.OUT)["stamp"] != snapshot["stamp"]):
        raise RuntimeError("读取过程中快照改变，请重试。")
    queries = [QUESTIONS[key] for key in ids]
    matrix, stats = front_bge._score(queries, bank, cache, None)
    if matrix.shape != (len(queries), len(items)):
        raise RuntimeError("全量分数矩阵维度不符")
    print("items", len(items), "pairs", stats["pairs"], "dots", stats["dots"], flush=True)
    rows = []
    for key, query, scores in zip(ids, queries, matrix.tolist()):
        hits = []
        for i in front_bge._order(scores)[:10]:
            hit = {k: items[i][k] for k in ("url", "title", "kind", "date", "source")}
            hit["score"] = scores[i]
            hits.append(hit)
        rows.append(dict(id=key, query=query, hits=hits))
    return dict(stamp=snapshot["stamp"], n=len(items), rows=rows)

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--cache", type=Path, default=bge_live.default_cache())
    cache = ap.parse_args().cache.resolve()
    result = build(cache)
    raw = json.dumps(result, ensure_ascii=False, allow_nan=False, separators=(",", ":"))
    if refresh.prior(refresh.OUT)["stamp"] != result["stamp"]:
        raise RuntimeError("计算期间快照更新，请重新运行。")
    # Prevent partial JSON when the job stops mid-write or another process reads the file.
    fd, path = tempfile.mkstemp(prefix=FILE.name + ".", suffix=".tmp", dir=FILE.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf8") as f:
            f.write(raw)
        if json.loads(Path(path).read_text(encoding="utf8")) != result:
            raise ValueError("专题结果写入校验失败")
        if refresh.prior(refresh.OUT)["stamp"] != result["stamp"]:
            raise RuntimeError("写入期间快照更新，请重新运行。")
        os.replace(path, FILE)
    finally:
        Path(path).unlink(missing_ok=True)
    print(result["stamp"], len(result["rows"]), FILE.name)

if __name__ == "__main__":
    main()
