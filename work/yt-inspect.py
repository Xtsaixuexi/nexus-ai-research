import glob, re, gzip,html
for f in glob.glob("work/yt-*.dat"):
 if not re.search('boson|ai.meta|anthropic.com|deepmind|mu_li|Dwarkesh|openai.com',f):continue
 d=open(f,'rb').read()
 if d[:2]==b'\x1f\x8b':d=gzip.decompress(d)
 t=d.decode(errors='replace')
 print(f,len(t))
 if t.startswith("<?xml"):print(t[:1200]);continue
 for a in ['<time','December','Dec ','2026-12','datePublished']:
  o=t.find(a)
  if o>0:print(a,o,re.sub(r'\s+',' ',t[o-180:o+310])[:490])
 for a in re.findall(r'<a [^>]*href="[^"]*?/(?:news|blog|research|engineering)/[^"]+"[^>]*>.*?</a>',t,re.I|re.S)[:5]:
  print(re.search('href="(.*?)"',a)[1],re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>',' ',a)))[:185])
