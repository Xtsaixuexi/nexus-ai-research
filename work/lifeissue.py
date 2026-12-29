import json,re
from pathlib import Path
for n in ['688','2366','651','201']:
 raw=Path('work/life'+n+'.html').read_text(encoding='utf8')
 m=re.search(r'<script[^>]*data-target="react-app.embeddedData"[^>]*>(.*?)</script>',raw,re.S)
 root=json.loads(m[1])['payload']['issueViewerRoute']['data']['repository']
 print(n,root.keys())
 obj=root['issue']
 print('keys',obj.keys())
 print('id', obj['title'],obj['number'],obj['state'], obj['author'].get('login'))
 for k,v in obj.items():
  if any(word in k.lower() for word in ['timeline','event','clo','ref','pull','subject']):print(k,str(v)[:420])
for n in ['668','692','202','206']:
 raw=Path('work/life'+n+'.html').read_text(encoding='utf8')
 print(n)
 for m in list(re.finditer('href="[^"]+/(?:issues|pull)/(?:651|688|201|71)"',raw))[:3]:
  print(raw[m.start()-182:m.start()+100])
