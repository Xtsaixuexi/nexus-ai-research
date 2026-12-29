import webfeed,json,urllib.request
urls=['https://engineering.fb.com/feed/','https://engineering.fb.com/category/ml-applications/feed/','https://about.fb.com/news/category/technologies/ai/feed/','https://about.fb.com/news/feed/','https://ai.meta.com/blog/rss/','https://blogs.nvidia.com/feed/','https://developer.nvidia.com/blog/feed/', 'https://blog.google/innovation-and-ai/technology/ai/rss/', 'https://bair.berkeley.edu/blog/feed.xml','https://lilianweng.github.io/index.xml','https://karpathy.bearblog.dev/feed/','https://www.interconnects.ai/feed','https://simonwillison.net/atom/everything/']
def fetch(url):
 return urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0'}),timeout=9).read()
sources=[dict(source=u,url=u,feed=u,why='',topic='') for u in urls]
items,stats=webfeed.collect(sources,fetch)
for c in stats:print(c['source'],c['count'],c['error'],[(i['date'][:10],i['title'][:45]) for i in items if i['source']==c['source']][:2])
