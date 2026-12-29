import xml.etree.ElementTree as et,re,html
for n in (9,10,14):
 root=et.parse('work/sample%d.txt'%n)
 for item in root.findall('channel/item')[:5]:
  data=html.unescape(item.findtext('{*}encoded') or '')
  urls=re.findall('https?://(?:www[.])?(?:twitter|x)[.]com/([a-zA-Z0-9_]+)/status/([0-9]+)',data)
  print(n,item.findtext('title')[:28],len(urls),urls[:4])
  if urls:
   a=data.find('/status/');print(data[a-100:a+125])
