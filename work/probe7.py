import urllib.request as r, json, gzip
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
u=['https://api.crossref.org/journals/2522-5839/works?filter=from-pub-date:2022-01-01,until-pub-date:2026-12-22,type:journal-article&rows=4&sort=published&order=desc','https://api.openalex.org/works?filter=primary_location.source.issn:2522-5839,from_publication_date:2022-01-01&per_page=3','https://dblp.org/db/journals/natmi/index.html','https://dblp.org/db/journals/pami/pami47.html','https://www.nature.com/natmachintell/research-articles?year=2025','https://api.crossref.org/works/10.1038/s41586-023-06924-6','https://api.crossref.org/journals/0162-8828/works?filter=from-pub-date:2024-01-01,until-pub-date:2024-12-31&rows=10&select=title,DOI,author,published-online,volume,is-referenced-by-count','https://api.openalex.org/sources/issn:2522-5839','https://dblp.org/db/journals/tacl/tacl13.xml']
def get(z):
 i,url=z
 try:
    with r.urlopen(r.Request(url,headers={'User-Agent':'AcademicWatch/1.0 (manual research; local)','Accept-Encoding':'gzip'}),timeout=14) as h:
        a=h.read(5000000)
        if a[:2]==b'\x1f\x8b':a=gzip.decompress(a)
    Path('work/probe7'+str(i)).write_bytes(a)
    s=a.decode('utf8','ignore')
    print(i,h.status,len(a),s[:100],s.count('2026'),flush=True)
 except Exception as e: print(i,e,flush=True)
with ThreadPoolExecutor(4) as pool:list(pool.map(get,enumerate(u)))
