import json
from pathlib import Path
w=Path(__file__).parent
orig=json.loads(Path('outputs/radar/cards8.json').read_text(encoding='utf-8-sig'))
spans=[(2055,"the worry about modern models, about ML in particular, is that you’re overcomplicating it and overfitting the data."),(1269,"Does all the value migrate just to the model? Or does it get split between the scaffolding and the model?"),(480,"That number needs to be correct irrespective of who asked the model, where in the world."),(2785,"This is a philosophy of the company, and I think it’s wise. We should do as much as needed, as little as possible."),(2895,"We know it’s coming, but with the way you buy these data centers, if you’re off by a couple years, that can be ruinous."),(124,"A portion of that CapEx was actually spent the prior year."),(340,"In today's world, taking nine months to test and validate would be impossible. We'd always be behind.")]
data=[]
for i,(t,en) in enumerate(spans):
 o=orig[i];data.append({k:o[k] for k in ['person','show','url','date','source','org']}|dict(key='F0'+str(i+1),start=t,focus=t,end=t+10,en=en))
(w/'base.json').write_text(json.dumps(data,ensure_ascii=False,indent=1),encoding='utf8')

