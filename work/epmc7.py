import json,sys,time,urllib.request as r,urllib.parse as p
q='SRC:MED AND ISSN:0028-0836 AND FIRST_PDATE:[2025-01-01 TO 2025-12-31] AND (TITLE:"machine learning" OR TITLE:"artificial intelligence" OR TITLE:"large language model" OR TITLE:"deep learning")'
u='https://www.ebi.ac.uk/europepmc/webservices/rest/search?'+p.urlencode({'query':q,'format':'json','pageSize':1000,'resultType':'lite'})
with r.urlopen(u,timeout=25) as f:
 data=json.load(f)
print(data['hitCount'], str(data['resultList']['result'][0])[:840])
