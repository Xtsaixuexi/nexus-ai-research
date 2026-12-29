from pathlib import Path
def edit(file,*args):
 p=Path('work/v5/radar')/file
 s=p.read_text(encoding='utf-8-sig')
 for a,b in args:
    if a in s:s=s.replace(a,b,1)
    else:print('missing',a)
 p.write_text(s,encoding='utf8')
edit('refresh.py',('    page=render(snap)','''    import valueboard
    page=render(snap)
    board=valueboard.render(snap)
    temp=valueboard.FILE.with_suffix('.writing.'+str(os.getpid()))
    temp.write_text(board,encoding='utf-8')'''),('    pending.replace(OUT)','''    pending.replace(OUT)
    temp.replace(valueboard.FILE)'''))
edit('verify.py',('    xs=d[\'items\']',"""    import valueboard
    require(valueboard.FILE.read_text(encoding='utf8')==valueboard.render(d),'交流榜与快照不同步')
    xs=d['items']"""),("'test_traces.cjs'):","'test_traces.cjs','test_value.cjs'):"),("跳过五项","跳过六项"))
edit('value_logic.js',("let i=u.searchParams.get('i');return host+u.pathname.replace(/\\/+$/,'')+(i?'?i='+i:'')","""if(host==='podcasts.apple.com'&&u.searchParams.has('i'))return host+'?i='+u.searchParams.get('i');
 for(let k of [...u.searchParams.keys()])if(/^(utm_|fbclid$|gclid$)/i.test(k))u.searchParams.delete(k);
 u.searchParams.sort();return host+u.pathname.replace(/\\/+$/,'')+u.search"""))
p=Path('work/release4.py')
Path('work/release5.py').write_text(p.read_text(encoding='utf-8-sig').replace('v4','v5'),encoding='utf8')

