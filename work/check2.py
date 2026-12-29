from concurrent.futures import ThreadPoolExecutor
import re,urllib.request,html
urls='https://www.youtube.com/@mu_li https://www.youtube.com/watch?v=kwSVtQ7dziU https://www.youtube.com/watch?v=2Fs6VZpsiMQ https://www.youtube.com/watch?v=i2PJeaywDew https://github.com/karpathy/autoresearch https://github.com/mli https://www.youtube.com/@DwarkeshPatel https://www.youtube.com/@NoPriorsPodcast https://www.youtube.com/@bosonai https://www.youtube.com/@OpenAI https://www.youtube.com/@googledeepmind https://www.youtube.com/@anthropic-ai https://www.youtube.com/@AndrejKarpathy https://www.youtube.com/watch?v=-PztagF3wQE https://www.youtube.com/watch?v=FollDsMrcsw https://github.com/facebookresearch/dinov3 https://www.youtube.com/watch?v=-eOYWK6m3i8 https://www.youtube.com/watch?v=AiLKV6KgPRM https://www.youtube.com/@lexfridman'.split()
def check(url):
 try:
  r=urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0'}),timeout=15)
  raw=html.unescape(urllib.parse.unquote(r.read().decode(errors='replace')))
  links=list(dict.fromkeys(re.findall(r'https?://(?:www\.)?(?:twitter\.com|x\.com|youtube\.com)/(?:channel/|c/)?[a-zA-Z0-9_@.-]+(?:/status/\d+)?',raw)))
  print(url, r.status, re.findall(r'<title>(.*?)</title>',raw)[:1],re.findall('"ownerProfileUrl":"(.*?)"',raw)[:1], [x for x in links if 'twitter.com/' in x or 'x.com/' in x or '@' in x][:10],flush=True)
 except Exception as e: print(url,str(e),flush=True)
with ThreadPoolExecutor(12) as t:list(t.map(check,urls))
