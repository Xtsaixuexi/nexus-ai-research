import requests,concurrent.futures as con
from pathlib import Path
root=Path('work/r9/')
u='https://huggingface.co/datasets/finagent-benchmark/finagent-benchmark/resolve/b048668cdd21bf8e7f9a6fec4b770ec44bdb8440/'
def go(s):
 r=requests.get(u+s,timeout=10);r.raise_for_status()
 (root/s).write_bytes(r.content)
 print(s,len(r.content),r.text[:1300] if s.startswith('benchmark') else r.text[:80])
with con.ThreadPoolExecutor(3) as t:list(t.map(go,['benchmark_questions.json','README.md','DATASHEET.md']))
