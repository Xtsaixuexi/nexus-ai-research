import benchmark as b, urllib.request as req, concurrent.futures, json
report=json.loads((b.HERE/'benchmark.json').read_text(encoding='utf8'))
def test(g):
 url='https://api.github.com/repos/'+g['repo']+'/releases/tags/'+g['version']
 try:
  with req.urlopen(req.Request(url,headers={'User-Agent':'AIIntel-Replay/1.0'}),timeout=12) as f:p=json.load(f)
  print(url,p['published_at'],g['released'],p['prerelease'])
 except Exception as ex:print(ex)
with concurrent.futures.ThreadPoolExecutor(2) as pool:list(pool.map(test,report['cohorts']))
print(max(report['rows'],key=lambda a:a['leadHours']))
