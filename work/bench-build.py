import json
from pathlib import Path
import benchmark as b
def get(u):
 return (b.HERE/'bench-cache'/(u.split('github.com/')[-1].replace('/','_')+'.html')).read_text(encoding='utf8')
o=b.get_data(get)
print(b.validate(o))
print(o['cohorts'])
(b.HERE/'benchmark.json').write_text(json.dumps(o,ensure_ascii=False,indent=1),encoding='utf8')
