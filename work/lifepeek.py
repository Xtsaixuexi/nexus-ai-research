import json,re
from pathlib import Path
for n in ['651','688','2366','201']:
 raw=Path('work/life'+n+'.html').read_text(encoding='utf8')
 m=re.search(r'<script[^>]*data-target="react-app.embeddedData"[^>]*>(.*?)</script>',raw,re.S)
 obj=json.loads(m[1])['payload']['issueViewerRoute']['data']['repository']['issue']
 print(n, [(k,[x['number'] for x in d['nodes']]) for k,d in obj.items() if k in ['linkedPullRequests','closedByPullRequestsReferences'] and d is not None])
 print('timeline',[(x.get('node',{}).get('__typename'),x.get('node',{}).get('source',{}).get('url')) for x in obj.get('timelineItems',{}).get('edges',[])][:20])
 print('conversation',str(obj.get('conversation',''))[:200])
for n in ['668','51678']:
 raw=Path('work/life'+n+'.html').read_text(encoding='utf8')
 print(n)
 for m in list(re.finditer('comment-body|comment-body|js-comment-body|markdown-body',raw))[:3]:
  print(raw[m.start()-105:m.start()+85])
raw=Path('work/lifev5.26.0.html').read_text(encoding='utf8')
for pat in ['og:url','markdown-body','release-header','relative-time','octolytics-dimension-repository_nwo']:
 m=re.search(pat,raw)
 if m: print(pat,raw[m.start()-80:m.start()+145])
