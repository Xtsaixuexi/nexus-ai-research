"""Discover shared byline strings across separate arXiv IDs. No identity resolution."""
from collections import defaultdict
from itertools import combinations
from unicodedata import normalize
import re
from urllib.parse import urlsplit

def paper_id(x):
    if x.get('kind')!='论文':return ''
    u=urlsplit(x.get('url',''))
    if u.hostname not in ('huggingface.co','arxiv.org','www.arxiv.org'):return ''
    m=re.fullmatch(r'/(?:abs|pdf|papers)/(\d{4}\.\d{4,5})(?:v\d+)?(?:\.pdf)?/?',u.path)
    return m[1] if m else ''

def overlaps(items):
    index=defaultdict(set);ids={};display={}
    for i,x in enumerate(items):
        pid=paper_id(x)
        if not pid or pid in ids:continue
        authors=x.get('extract',{}).get('authors',[])
        if not authors:continue
        ids[pid]=i
        for name in authors[:12]:
            if not isinstance(name,str):continue
            full=' '.join(normalize('NFKC',name).split())
            if len(full.split())<2 or full.casefold() in ('et al','et al.','unknown author','anonymous author'):continue
            key=full.casefold()
            display.setdefault(key,full)
            index[key].add(pid)
    pairs=defaultdict(list)
    for key,ps in index.items():
        if 2<=len(ps)<=40:
            for pair in combinations(sorted(ps),2):pairs[pair].append(display[key])
    out=[dict(a=ids[a],b=ids[b],papers=[a,b],names=names) for (a,b),names in pairs.items() if len(names)>=2]
    return sorted(out,key=lambda x:(-len(x['names']),min(x['a'],x['b']),x['papers']))[:30]

