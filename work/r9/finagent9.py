"""Prepare query to evidence retrieval pairs from the public FinAgent test split (MIT).
Anonymous, FinAgent Benchmark, https://huggingface.co/datasets/finagent-benchmark/finagent-benchmark
Data are used only for the local experiment. Publish this loader and aggregate scores, not third-party evidence text.
The target year comes from a question, NOT the filing or information availability date.
"""
from pathlib import Path
import hashlib,json,re,sys,urllib.request
COMMIT='b048668cdd21bf8e7f9a6fec4b770ec44bdb8440'
SOURCE='https://huggingface.co/datasets/finagent-benchmark/finagent-benchmark/resolve/'+COMMIT+'/benchmark_questions.json'
SHA256='d3488d49c31b7e71ea90f3faefe7810e68b8a06fce9f518239cf7945820a7cd3'
def build(raw=None):
    if raw is None:
        with urllib.request.urlopen(SOURCE,timeout=30) as f:raw=f.read()
    if hashlib.sha256(raw).hexdigest()!=SHA256:raise ValueError('FinAgent snapshot mismatch')
    rows=json.loads(raw)
    out=[]
    for r in rows:
        if r['type']!='fact_extraction' or r['id']=='FE_032':continue
        # FE_032 is a "not separately disclosed" explanation, not a financial table excerpt.
        assert len(r['source_companies'])==1 and re.findall(r'20[0-9]{2}',r['question'])==['2024']
        out.append(dict(id=r['id'],question=r['question'],evidence=' '.join(r['gold_evidence'].split()),year=2024,company=r['source_companies'][0]))
    assert len(rows)==133 and len(out)==34==len({r['evidence'] for r in out})
    return out
if __name__=='__main__':
    rows=build(Path(sys.argv[1]).read_bytes() if len(sys.argv)>1 else None)
    print(len(rows),len(set(r['company'] for r in rows)),max(len(r['evidence'])for r in rows))
    if len(sys.argv)>2:Path(sys.argv[2]).write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf8')
