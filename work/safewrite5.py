from pathlib import Path
f=Path('work/v5/radar/refresh.py')
s=f.read_text(encoding='utf8')
start=s.index('    temp=valueboard.FILE')
end=s.index("    print('本次获取",start)
s=s[:start]+"""    temp=valueboard.FILE.with_suffix('.writing.'+str(os.getpid()))
    pending=OUT.with_suffix('.writing.'+str(os.getpid()))
    try:
        pending.write_text(page,encoding='utf-8')
        if len(prior(pending)['items'])!=len(snap['items']):raise RuntimeError('校验失败')
        temp.write_text(board,encoding='utf-8')
        if temp.read_text(encoding='utf-8')!=board:raise RuntimeError('交流榜校验失败')
        if prior(OUT).get('stamp')!=base.get('stamp'):raise RuntimeError('另一轮更新已完成，请稍后重试。')
        old=valueboard.FILE.read_bytes() if valueboard.FILE.exists() else None
        temp.replace(valueboard.FILE)
        try:pending.replace(OUT)
        except OSError:
            if old is not None:
                temp.write_bytes(old)
                temp.replace(valueboard.FILE)
            raise
    finally:
        for tmp in (pending,temp):
            try:tmp.unlink(missing_ok=True)
            except OSError:pass
"""+s[end:]
f.write_text(s,encoding='utf8')
for file in ('AI交流Benchmark.writing.46324','AI交流Benchmark.writing.78620'):
    p=Path('work/v5')/file
    if p.exists() and '<title>Nexus · AI 交流 Benchmark</title>' in p.read_text(encoding='utf8'):p.unlink()

