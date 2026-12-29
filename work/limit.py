from pathlib import Path
p=Path('work/refresh.py')
s=p.read_text(encoding='utf-8-sig').replace('from functools import lru_cache','from functools import lru_cache\nfrom threading import Lock\nhub_lock=Lock()')
s=s.replace('def fetch(url):\n    try:return fetch_one(url)',"""def fetch(url):
    if parse.urlsplit(url).hostname=='huggingface.co':
        with hub_lock:
            time.sleep(1.6)
            return resilient_fetch(url)
    return resilient_fetch(url)
def resilient_fetch(url):
    try:return fetch_one(url)""")
p.write_text(s,encoding='utf8')
