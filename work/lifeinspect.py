from pathlib import Path
import json,re
for num in ['688','668','51678','v5.26.0']:
 raw=Path('work/life'+num+'.html').read_text(encoding='utf8')
 print(num)
 match=re.search(r'<script[^>]*data-target="react-app.embeddedData"[^>]*>(.*?)</script>',raw, re.S)
 if match:
  payload=json.loads(match[1])['payload']
  print(list(payload))
  s=json.dumps(payload,ensure_ascii=False,indent=2)
  Path('work/life'+num+'.json').write_text(s,encoding='utf8')
  for l in s.splitlines():
   if re.search('"state"|"mergedAt"|"createdAt"|"timelineItems"|"closedAt"|"issueNumber"|"pullRequestNumber"|"pullRequest"|"updatedAt"|"permalink"|"url": "https://github.com/(huggingface|karpathy|algorithmicsuperintelligence)|"mergeCommit"',l) and len(l)<185: print(l.strip())
 else:
  for m in re.finditer('datetime=|51678',raw):
   print(raw[m.start()-90:m.start()+100])
