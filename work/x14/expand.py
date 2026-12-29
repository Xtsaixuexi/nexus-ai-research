from get import *
d=json.loads((W/'rank.json').read_text(encoding='utf8'))
s=(W/'more.txt').read_text(encoding='utf-8-sig')
for fname in ['enc14/candidates.json','future14/posts.json']:
 s+='\n'+(Path('work')/fname).read_text(encoding='utf8')
for k in '2133613460378243115 2134118897267728668 2135061568677097765 2134419454968971293 2133993585678917959 2134074016571027905 2133649998873292857 2132984863087059173 2134492217263935788 2135195945151471724 2134987138684899572 2134781958031086029 2130226719311401195 2133964274292982215'.split():s+='\n'+d[k]['url']
links=items(s)
print(len(links))
(W/'more.txt').write_text('\n'.join(norm(a,k)for a,k in links),encoding='utf8')
pool(one,links,3)
s=(W/'more.txt').read_text(encoding='utf8')+'\n'+'\n'.join(d[p.stem]['url']for p in (W/'fx').glob('*.json') if p.stem in d)
(W/'e.txt').write_text(s,encoding='utf8')
pool(emb,items(s),4)
