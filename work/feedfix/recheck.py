from pathlib import Path
p=Path('work/feedfix/realcheck.py')
s=p.read_text(encoding='utf-8-sig').replace("print('old new topics'", "print('removed',[(r['title'],r['topic']) for r in oldrows if r['title'] not in [x['title'] for x in rows]])\nprint('old new topics'")
exec(compile(s,str(p),'exec'),{'__file__':str(p)})
