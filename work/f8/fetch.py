import urllib.request as req, json, gzip, time
from pathlib import Path
out=Path(__file__).parent
for tick,cik in [('MSFT','0000789019'),('META','0001326801'),('GOOGL','0001652044'),('AMZN','0001018724')]:
 f=out/(tick+'.json')
 if f.exists():continue
 try:
  u='https://data.sec.gov/api/xbrl/companyfacts/CIK'+cik+'.json'
  with req.urlopen(req.Request(u,headers={'User-Agent':'Nexus Research Station academic financial statement analysis','Accept-Encoding':'gzip'}),timeout=22) as resp:
   b=resp.read()
   if b[:2]==b'\x1f\x8b':b=gzip.decompress(b)
   d=json.loads(b)
   print(d['entityName'],len(b),max(x['filed'] for x in d['facts']['us-gaap']['NetIncomeLoss']['units']['USD']),flush=True)
   f.write_bytes(b)
 except Exception as ex:print(tick,ex,flush=True)
 time.sleep(1)

