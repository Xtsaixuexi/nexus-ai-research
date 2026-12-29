from pathlib import Path
src=Path("work/layout.html").read_text(encoding='utf-8-sig')
data=Path('work/network-data.js').read_text(encoding='utf-8-sig')
Path('outputs/AI研究者与团队-关注清单和关系图.html').write_text(src.replace('/*DATA*/',data),encoding='utf-8')
