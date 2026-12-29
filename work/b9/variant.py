from pathlib import Path
r=Path('work/v9/radar')
p=r/'bge_data.py'
t=p.read_text(encoding='utf-8-sig')
t=t.replace('def fb(cache):','''def calendar_sec():
    # Display-only calendar descriptors from each individual fact. No labels or queries used.
    candidates,qs=sec()
    for x in candidates:
        y=int(x['end'][:4]);q=(int(x['end'][5:7])+2)//3
        a=int(x['start'][:4]);b=(int(x['start'][5:7])+2)//3
        span=(y-a)*4+q-b+1
        label='单季' if span==1 else f'累计{span}个季度'
        x['text']=f"{y} 年第{q}季度末，{label}。"+x['text']
    return candidates,qs
def fb(cache):''').replace("return {'sec':sec,","return {'sec':sec,'cal':calendar_sec,")
p.write_text(t,encoding='utf8')
p=r/'financebench.py'
t=p.read_text(encoding='utf-8-sig').replace("LANG={'sec':'zh',","LANG={'sec':'zh','cal':'zh',").replace("['sec','video','fb','fa']","['sec','cal','video','fb','fa']")
p.write_text(t,encoding='utf8')

