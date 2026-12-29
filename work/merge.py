import json
from pathlib import Path
def read(n):return json.loads(Path('work/'+n+'.json').read_text(encoding='utf-8-sig'))
cases=read('more')+read('cases')
cases=list({x['title']:x for x in cases}.values())
Path('work/cases.json').write_text(json.dumps(sorted(cases,key=lambda c:c['date'],reverse=True),ensure_ascii=False,indent=1),encoding='utf8')
