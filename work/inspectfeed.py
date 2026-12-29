import xml.etree.ElementTree as E
for n in [3,5,6,9,10,11,14]:
 t=E.parse('work/sample%d.txt'%n)
 for e in (t.findall('channel/item') or t.findall('{*}entry'))[:3]:
  print(n,e.findtext('{*}title')[:45], e.findtext('{*}pubDate') or e.findtext('{*}published'),e.findtext('{*}link') or e.find('{*}link').get('href'))
