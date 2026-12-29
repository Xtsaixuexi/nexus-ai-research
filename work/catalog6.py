import json,sys
from pathlib import Path
p=Path('work/v6/radar')
f=p/'podcasts.json'
s=json.loads(f.read_text(encoding='utf-8-sig'))
if not any('latepost' in x['url'] for x in s):
 s.append(dict(source='晚点聊 · 播客',url='https://podcast.latepost.com/',feed='https://podcast.latepost.com/rss',topic='前沿访谈',match='晚点聊 LateTalk',mixed=True))
f.write_text(json.dumps(s,ensure_ascii=False,indent=1),encoding='utf8')
f=p/'podcasts.py'
s=f.read_text(encoding='utf-8-sig').replace('|Hassabis\',','|Hassabis|智能体|大模型|具身|推理|机器人|人工智能|算力|注意力|英伟达|深度学习|语言模型|世界模型|神经网络\',')
f.write_text(s,encoding='utf8')
f=p/'refresh.py'
s=f.read_text(encoding='utf8')
s=s.replace("    board=valueboard.render(snap)","""    import catalog
    snap['programs']=catalog.build(load('podcasts.json'),fetch,stamp,base.get('programs'))
    page=render(snap)
    board=valueboard.render(snap)""").replace('    page=render(snap)\n    import catalog','    import catalog')
f.write_text(s,encoding='utf8')

