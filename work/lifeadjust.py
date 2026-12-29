import json
from datetime import datetime,timedelta,timezone
from pathlib import Path
p=Path('work/life-seed.json')
data=json.loads(p.read_text(encoding='utf8'))
for r in data['records']:
 if r['tracked']:r['trackUntil']=(datetime.fromisoformat(r['checked'].replace('Z','+00:00'))+timedelta(days=31)).isoformat(timespec='seconds').replace('+00:00','Z')
p.write_text(json.dumps(data,ensure_ascii=False,indent=1),encoding='utf8')
