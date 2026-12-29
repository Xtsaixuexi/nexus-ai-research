from pathlib import Path
import sys,copy,json,runpy
w=Path(__file__).resolve().parent
s=w/'stage'
h=s/'radar'
sys.path.insert(0,str(h))
runpy.run_path(str(w/'lib.py'))
import front,refresh
def change(f,orig,new):
    t=f.read_text(encoding='utf-8-sig')
    if new in t:return
    assert orig in t,orig
    f.write_text(t.replace(orig,new,1),encoding='utf8')
change(h/'top.html','<section id="nx"','<div class="nxwrap" style="font-size:13px;display:flex;gap:24px;padding-top:14px"><a href="AI前沿总览.html">← 前沿总览</a><a href="AI前沿总览.html#topic">研究专题</a><a href="X热帖Benchmark/X热帖Benchmark.html">X 热帖</a><a href="AI前沿总览.html#search">跨库检索</a></div>\n<section id="nx"')
change(h/'valueboard.html','href="AI情报工作台.html" class="brand"','href="AI前沿总览.html" title="返回前沿总览" class="brand"')
change(s/'X热帖Benchmark/X热帖Benchmark.html','<p id="lead"></p>','<p id="lead"></p><div style="margin-top:10px;font-size:14px"><a href="../AI前沿总览.html" style="color:#1985c4;text-decoration:none">← 前沿总览</a>　<a href="../AI前沿总览.html#pulse" style="color:#1985c4;text-decoration:none">近期互动变化 ↗</a></div>')
change(s/'更新情报.cmd','if /I "%~1"=="--check" set "launch="','if /I "%~1"=="--check" (\n  popd\n  "%~dp0离线自检.cmd" --check\n)\nif /I "%~1"=="--no-open" set "launch="')
base=refresh.prior(refresh.OUT)
snap=copy.deepcopy(base)
snap['pulse']=json.loads((w/'pulse.json').read_text(encoding='utf-8-sig'))
a=front.data(snap)
print([(r['source'],r['title'][:50]) for r in a['picks']])
print([(k,sum(i['actual']==i['season']for i in v[12:]),sum(i['actual']==i['momentum']for i in v[12:]))for k,v in a['panel'].items()])
print(len(a['lib']['extra']),len(set(x['key']for x in a['items'])),sum(i['recent'] and i['change']=='新增'for i in a['items']))
refresh.publish(snap,base)
print('published')

