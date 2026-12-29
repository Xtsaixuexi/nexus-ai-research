from pathlib import Path
import sys,json
sys.path.insert(0,'work/v5/radar')
import refresh as r, interviews
f=json.loads(Path('work/latest5.json').read_text(encoding='utf-8-sig'))
a=r.load('interviews.json');v=r.load('value.json')
if 'lex507' not in v['ratings']:
    a['names'].update(f['names']);a['entries']=f['entries']+a['entries'];v['ratings'].update(f['ratings']);v['proof']+=f['proof']
    v['ideas']['tool'][5]='lex507'
    for name,d in [('interviews',a),('value',v)]:
        (r.ROOT/(name+'.json')).write_text(json.dumps(d,ensure_ascii=False,indent=1),encoding='utf-8')
interviews.export()
import valueboard
s=valueboard.dataset(r.prior(r.OUT))
Path('work/data5.json').write_text(r.pack(s),encoding='utf8')
print([(x['title'][:12],x['match']) for x in s['casts'][:4]])

