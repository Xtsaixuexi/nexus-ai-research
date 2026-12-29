from pathlib import Path as P
import re,html
for f in ['ai.meta.com_blog_.dat','www.anthropic.com_research.dat','www.boson.ai_blog.dat','AIatMeta.videos','NoPriorsPodcast.videos']:
 t=P('work/yt-'+f).read_text(encoding='utf-8')
 print(f)
 if f.startswith('ai.'):
  print(re.findall(r'.{20}(?:[A-Z][a-z]+ \d+, 20\d\d|2026).{36}',t)[:20])
  print(t[t.find('Transform Assistive Robotics')-100:t.find('Transform Assistive Robotics')+780])
 if f.startswith('www.anthropic'):
  for a in re.finditer('<time',t):
   print(t[a.start():a.start()+340]);
   if a.start()>69000:break
 if f.startswith('www.boson'):
  print(t[t.find('<time',22000)-90:t.find('<time',22000)+620])
 if 'videos' in f:
  print(re.findall(r'(?:"videoId":|"contentId":)"(.{11})"',t)[:10])
  k=t.find('"videoId"');print(t[k-80:k+530]);print(t.count('videoRenderer'),t.count('lockupViewModel'))
