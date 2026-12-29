from more import *
def enc(v):return json.dumps(v,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c').replace('&','\\u0026')
template='\n'.join((w/file).read_text(encoding='utf-8-sig') for file in ['comedy.html','app.js','end.js'])
template=template.replace('cur=v;variant=','$(".right").hidden=false;cur=v;variant=').replace('if(location.hash===',"""$('#search').value='';if(location.hash===""")
template=template.replace('@@DATA@@',enc(entries)).replace('@@QUOTES@@',enc(qs))
(p/'喜剧选题台.html').write_text(template.replace('@@PORTABLE@@','false'),encoding='utf8')
(w/'portable.html').write_text(template.replace('@@PORTABLE@@','true'),encoding='utf8')
f=studio/'热点选题台.html'
t=f.read_text(encoding='utf8')
if 'const JOKES='in t:
 j={v['no']:[v['setup'],v['punch']]for v in entries[:30]}
 t=t[:t.index('const JOKES=')]+'const JOKES='+enc(j)+'\n'+t[t.index('const sections='):]
 f.write_text(t,encoding='utf8')
if 'const JOKES='not in t:
 j={v['no']:[v['setup'],v['punch']]for v in entries[:30]}
 t=t.replace('<nav><a','<nav><a href="喜剧版/喜剧选题台.html" style="color:#b7410c;font-weight:bold">下班版 · 48 条</a><a',1).replace('const sections=', 'const JOKES='+enc(j)+'\nconst sections=',1)
 t=t.replace('${esc(t.title)}</h1>', '''${esc(t.title)}</h1>
 <div style="background:#fff4e9;padding:16px 20px;border:1px solid #f5ddc7;border-radius:12px;margin:17px 0"><div class="row separate" style="margin:0;font-size:13px;color:#a8380b"><b>换个讲法　·　原创段子</b><a style="font-weight:bold;color:inherit" href="喜剧版/喜剧选题台.html#${t.no}">看图和口播 →</a></div><p style="color:#171717;white-space:pre-line;font-size:16px;line-height:1.8;margin:8px 0 0">${esc(JOKES[t.no][0])}<br><b>${esc(JOKES[t.no][1])}</b></p></div>''',1)
 assert 'JOKES[t.no]'in t
 f.write_text(t,encoding='utf8')
f=stage/'radar/front.js'
t=f.read_text(encoding='utf-8-sig')
if '喜剧选题台' not in t:
 a='${local("热点选题/热点选题台.html","30 期选题与口播","btn full dark")}'
 t=t.replace(a,a+'${local("热点选题/喜剧版/喜剧选题台.html","下班版 · 48 条原创段子","btn full")}')
 b="${local('热点选题/热点选题台.html','30 期选题台')}"
 t=t.replace(b,b+'　${local("热点选题/喜剧版/喜剧选题台.html","喜剧选题台")}')
 assert '喜剧选题台' in t
 f.write_text(t,encoding='utf8')
f=stage/'使用说明.txt'
t=f.read_text(encoding='utf-8-sig')
if '喜剧选题台'not in t:
 f.write_text(t.replace('\n\n','\n\n想先读段子，打开 热点选题/喜剧版/喜剧选题台.html。前 30 条可对照原研究，另有 18 条番外。仿写与原话分列，录音后请按实际节奏调整字幕。\n\n',1),encoding='utf-8-sig')
print('Studio ready')
