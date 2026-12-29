from pathlib import Path
p=Path('work/v7/radar')
f=p/'journal_fetch.py'
s=f.read_text(encoding='utf-8-sig').replace("if (root.with_suffix('.json')).exists():return","""if root.with_suffix('.json').exists():
        old=read(root.with_suffix('.json'))
        if old.get('end')==end:
            fixed=repair(old)
            if len(fixed['pages'])>len(old['pages']):write(root.with_suffix('.json'),fixed)
            return""").replace("    write(root.with_suffix('.json'),row)","    write(root.with_suffix('.json'),repair(row))")
s=s.replace('def get(cut,code,issn,yr,cache):',"""def repair(row):
    unique={x['DOI'].lower():x for x in row['items']}
    expected=row['pages'][0][1]
    if len(unique)==expected:return row
    root=row['pages'][0][0].split('&rows=')[0]
    extra=[]
    for start in range(0,expected,1000):
        url=root+f'&rows=1000&offset={start}&sort=published&order=desc'
        msg=fetch(url);more=msg['items'];extra.append([url,msg['total-results'],len(more)])
        unique.update({x['DOI'].lower():x for x in more})
        if len(unique)==expected:break
    print('复查',row['code'],row['year'],len(unique),expected,flush=True)
    return dict(row,items=list(unique.values()),pages=row['pages']+extra,asof=datetime.now(TZ).isoformat(timespec='seconds'))
def get(cut,code,issn,yr,cache):""")
f.write_text(s,encoding='utf-8')
f=p/'paper_lab.py'
s=f.read_text(encoding='utf-8-sig').replace("if not tags and not GENERIC.search(nt):","if not GENERIC.search(nt) and not re.search(r'\\b(?:world models?|robotic manipulation|robot learning|robotic grasping|text to video|video generation|text to speech|speech recognition|speech translation|language agents?|vision language|theorem proving|machine translation|deepmind|gpt [345]|computer programs?|program synthesis|language processing|graph networks?|data driven discovery|computer code|reinforcement learning)\\b',nt):")
f.write_text(s,encoding='utf8')

