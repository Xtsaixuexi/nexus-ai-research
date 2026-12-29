"""Extract cross-repository near-duplicates without inferring independent confirmation."""
from collections import defaultdict
from datetime import datetime, timedelta
import re
import unicodedata
from urllib.parse import urlsplit

def terms(s):
    s=unicodedata.normalize('NFKC',s).casefold()
    s=re.sub(r'\bv?\d+(?:\.\d+){1,5}\b',' ',s)
    return set(re.findall(r'[^\W_]{2,}',s))

def find(data):
    # Block by identity and event type, then compare within a sliding day.
    buckets=defaultdict(list)
    stamp=datetime.fromisoformat(data['stamp'])
    pairs=[]
    for i,x in enumerate(data['items']):
        if x.get('kind') not in ('PR','议题'):continue
        author=x.get('extra','').strip()
        if not re.fullmatch(r'[A-Za-z0-9-]{1,39}',author):continue
        u=urlsplit(x['url'])
        if u.hostname!='github.com':continue
        m=re.fullmatch(r'/([\w.-]+/[\w.-]+)/(?:issues|pull)/\d+/?',u.path)
        if not m:continue
        at=datetime.fromisoformat(x['date'].replace('Z','+00:00'))
        if not at.tzinfo or not timedelta(0)<=stamp-at<timedelta(days=30):continue
        buckets[(author.casefold(),x['kind'])].append((at,i,m[1].casefold(),terms(x['title'])))
    for rows in buckets.values():
        rows.sort()
        left=0
        for pos,(when,j,repo,b) in enumerate(rows):
            while when-rows[left][0]>timedelta(days=1):left+=1
            for k in range(left,pos):
                then,i,other,a=rows[k]
                if other==repo:continue
                overlap=a & b
                if len(overlap)<5:continue
                union=len(a|b)
                if len(overlap)/union<.6:continue
                pairs.append(dict(i=i,j=j,seconds=int((when-then).total_seconds()),
                             terms=sorted(overlap),n=union))
    pairs.sort(key=lambda r:(data['items'][r['j']]['date'],len(r['terms'])/r['n']),reverse=True)
    return pairs[:100]

