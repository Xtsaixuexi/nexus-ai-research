from pathlib import Path
d=Path('work/v2/radar')
p=d/'refresh.py'
s=p.read_text(encoding='utf-8-sig').replace("not x.get('title')","not str(x.get('title') or '').strip()").replace("r'/status/(\\d+)'","r'/status/(\\d+)(?:/|$)'")
s=s.replace("def render(data):","def render(data):\n    from window import analyze").replace("    template=template.replace('<title>", "    lib['window']=analyze(lib['bench']['rows'])\n    template=template.replace('<title>")
s=s.replace("assert 'nxStart()' in template","assert '\\nnxStart()\\n' in template and 'nxLibrary();' in template")
p.write_text(s,encoding='utf-8')
