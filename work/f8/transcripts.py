from pathlib import Path
import urllib.request as u
import bs4,json
folder=Path(__file__).parent
for key,url in [('j','jensen-huang'),('s','satya-nadella-2'),('d','dario-amodei-2'),('p','dylan-patel')]:
 try:
  doc=bs4.BeautifulSoup(u.urlopen(u.Request('https://www.dwarkesh.com/p/'+url,headers={'User-Agent':'Mozilla/5.0'}),timeout=12).read(),'html.parser')
  lines=[n.get_text(' ',strip=True) for n in (doc.select_one('article') or doc).select('h2,h3,p')];lines=[l for l in lines if l]
  print(key,len(lines),[(i,l[:58]) for i,l in enumerate(lines) if l.startswith('(0')][:14],flush=True)
  (folder/(key+'.txt')).write_text('\n'.join(str(i)+' '+s for i,s in enumerate(lines)),encoding='utf8')
 except Exception as e: print(e)

