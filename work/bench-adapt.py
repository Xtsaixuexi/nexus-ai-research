from pathlib import Path
p=Path('work/bench-fetch.py')
s=p.read_text(encoding='utf-8-sig')
s=s.replace(" ids=re.findall(' href=", " ids=re.findall(' (?:href|data-hovercard-url)=").replace('(?:[#?][^"]*)?', '(?:/hovercard|[#?][^"]*)?')
p.write_text(s,encoding='utf8')
