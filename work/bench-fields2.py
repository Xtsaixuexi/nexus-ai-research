from pathlib import Path
import re,json
for f in Path('work/bench-cache').glob('*releases_tag*'):
 t=f.read_text(encoding='utf8')
 print(f,re.findall(r'<title>.*?</title>',t)[:1],re.findall(r'released this\s*<relative-time[^>]*datetime="([^"]+)',t))
 print(t[t.rfind('/pull/')-90:t.rfind('/pull/')+255])
 print(t[t.find('data-test-selector="body-content"')-75:t.find('data-test-selector="body-content"')+92])
for f in sorted(Path('work/bench-cache').glob('huggingface*pull*'))[:2]:
 t=f.read_text(encoding='utf8');e=json.loads(re.search('<script [^>]*data-target="react-app.embeddedData"[^>]*>(.*?)</script>',t,re.S)[1])['payload']['pullRequestsLayoutRoute'];print(e['repository'])
