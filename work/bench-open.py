from pathlib import Path
import re
for f in Path('work/bench-cache').glob('*releases_tag*'):
 t=f.read_text(encoding='utf8')
 print(f, len(t), t.count('data-test-selector="body-content"'), len(set(re.findall('/pull/(\\d+)',t))),t.count('class="markdown-body'))
 if 'openai' in str(f):
  print(re.findall('.{0,30}/pull/.{0,30}',t)[:25])
  for x in re.findall('data-test-selector="body-content".{0,400}',t):print(x)
  print(t.split('data-test-selector="body-content"')[-1][:1700])
