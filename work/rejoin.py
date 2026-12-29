from pathlib import Path
p=Path('work/v2/radar/refresh.py')
s=p.read_text(encoding='utf-8-sig').split('def key(row)')[0].replace('import ghfeed,webfeed,researchfeed,extra','import ghfeed,webfeed,researchfeed,extra,evidence')
s=s.replace("HOSTS={'github.com'","HOSTS={'api.github.com','github.com'")
p.write_text(s+Path('work/reader-tail.txt').read_text(encoding='utf8'),encoding='utf8')
