from pathlib import Path
import re
for f in Path('work/bench-cache').glob('*releases_tag*'):
 t=f.read_text(encoding='utf8')
 h=t.split('data-test-selector="body-content"')[-1].split('data-view-component="true" class="Box-footer')[0]
 print(f, len(set(re.findall('/pull/(\\d+)',h))), re.findall('/pull/(\\d+)',h)[-12:])
 print(list(dict.fromkeys(re.findall('/pull/(\\d+)',h)))[-5:])
