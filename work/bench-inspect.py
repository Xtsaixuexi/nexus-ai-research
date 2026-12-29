from pathlib import Path
import json,re
for slug in ['pr','rel']:
 text=Path('work/bench-'+slug+'.txt').read_text(encoding='utf8')
 t=json.loads(Path('work/bench-api-pr.txt').read_text(encoding='utf8'))
 print(slug,t['created_at'],t['merged_at'])
 if slug=='pr':
  print(text[text.index(t['merged_at'])-850:text.index(t['merged_at'])+230])
  print(re.findall(r'<title>.*?</title>',text)[:1])
  print(text[text.index(t['created_at'])-220:text.index(t['created_at'])+120])
 else:
  for x in ('<relative-time','release-entry','markdown-body','/pull/51678','<section'):
   ind=text.index(x) if x in text else 1200
   print(text[ind-120:ind+180])
for n in range(5):
 t=Path('work/bench-versions%d.txt'%n).read_text(encoding='utf8')
 p=re.split('<section[^>]*>',t)
 if len(p)<3:p=t.split('<div class="Box-body">')
 print(n,len(p))
 print([(re.findall(r'/releases/tag/([^"/<>]*)',x)[:1],re.findall(r'<relative-time[^>]*datetime="([^"]+)',x)[:1],len(set(re.findall(r'/pull/([0-9]+)',x)))) for x in p[:11]])
