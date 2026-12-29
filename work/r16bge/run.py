from pathlib import Path
import json, sys, time, hashlib
w=Path(__file__).resolve().parent
h=w.parents[1]/'outputs/radar'
sys.path.insert(0,str(h))
import front_bge as b, refresh, front_topics as t, bge_live
cache=bge_live.default_cache()
f=b._backend(cache)
for filename,sha in zip(('model.onnx','tokenizer.json'),f.MODELS['zh'][2:4]):
    assert hashlib.sha256((cache/'zh'/filename).read_bytes()).hexdigest()==sha
snapshot=refresh.prior(refresh.OUT)
base=b.rows()
feed=b._snapshot()
refs=b._refs()
bank=base+feed+refs
questions=[q[0]for q in b.PROBES]+list(b.STRESS)+list(t.QUESTIONS.values())
print('computing',len(bank),len(questions),snapshot['stamp'],cache,flush=True)
start=time.monotonic()
matrix,stats=b._score(questions,bank,cache,None,(len(base),len(base)+len(feed)))
data=dict(stamp=snapshot['stamp'],rows=bank,base=len(base),feed=len(feed),q=questions,stats=stats,scores=matrix.tolist(),elapsed=round(time.monotonic()-start,1))
(w/'raw.json').write_text(json.dumps(data,ensure_ascii=False,allow_nan=False),encoding='utf8')
print('done',data['elapsed'],stats['pairs'],stats['err'])
