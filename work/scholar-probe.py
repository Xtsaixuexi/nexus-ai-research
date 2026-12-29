import concurrent.futures,urllib.request,os,sys,json,re
from pathlib import Path
urls={
"papers":"https://huggingface.co/api/daily_papers",
"models":"https://huggingface.co/api/models?sort=trendingScore&limit=100",
"datasets":"https://huggingface.co/api/datasets?sort=trendingScore&limit=100",
"rss":"https://rss.arxiv.org/rss/cs.AI",
"rssCL":"https://rss.arxiv.org/rss/cs.CL",
"hn":"https://hn.algolia.com/api/v1/search_by_date?tags=story&query=agent&hitsPerPage=100",
"hnrss":"https://hnrss.org/frontpage",
"jiqizhixin":"https://www.jiqizhixin.com/rss",
"qbit":"https://www.qbitai.com/feed",
"baai":"https://hub.baai.ac.cn/feed",
"arxiv":"https://rss.arxiv.org/atom/cs.LG",
"hfblog":"https://huggingface.co/blog/feed.xml",
"hnai":"https://hn.algolia.com/api/v1/search_by_date?tags=story&query=LLM&hitsPerPage=100"
}
def get(key):
 try:
  req=urllib.request.Request(urls[key],headers={'User-Agent':'Mozilla/5.0 (AI Research Reader 1.0)'})
  with urllib.request.urlopen(req,timeout=15) as r:
   data=r.read()
   print(key, r.status,r.headers.get('Content-Type'),r.headers.get('Date'),len(data),data[:180],flush=True)
   Path('work/scholar-'+key).write_bytes(data)
 except Exception as e:print(key,e,flush=True)
if __name__=='__main__':
 with concurrent.futures.ThreadPoolExecutor(5) as ex:list(ex.map(get,urls))
