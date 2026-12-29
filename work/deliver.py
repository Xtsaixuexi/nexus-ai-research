from pathlib import Path
import shutil, json, refresh
out=Path('outputs'); target=out/'radar'
target.mkdir(exist_ok=True)
for fname in ('panel.html','cases.json','network.html','repos.json','webfeeds.json','researchfeeds.json','ghfeed.py','researchfeed.py','webfeed.py','extra.py','refresh.py'):
    shutil.copyfile(Path('work')/fname,target/fname)
shutil.copyfile('work/start.cmd',out/'更新情报.cmd')
if not (out/'AI情报工作台.html').exists():
    (out/'AI情报工作台.html').write_text(refresh.render(json.loads(Path('work/first.json').read_text(encoding='utf8'))),encoding='utf8')
p=out/'AI情报工作台.html'
snap=refresh.prior(p)
p.write_text(refresh.render(snap),encoding='utf8')
