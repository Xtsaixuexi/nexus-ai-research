from pathlib import Path
p=Path('work/v6/radar')
for f,a,b in [('refresh.py',"HOSTS={'api.github.com'","HOSTS={'feeds.fireside.fm','rss.latepost.com','api.github.com'"),('catalog.py',"r.HOSTS={urlsplit", "r.HOSTS={'feeds.fireside.fm','rss.latepost.com'}|{urlsplit")]:
 t=p/f;t.write_text(t.read_text(encoding='utf-8-sig').replace(a,b),encoding='utf8')

