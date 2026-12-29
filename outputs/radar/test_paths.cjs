const {publicPaths,compareCost}=require('./paths.js'),assert=require('node:assert/strict')
const html=require('node:fs').readFileSync(require('node:path').join(__dirname,'..','AI情报工作台.html'),'utf-8')
const section=id=>JSON.parse(html.split('<script id="'+id+'" type="application/json">')[1].split('</script>')[0])
const {notes,cases,atlas:A,weave:W}=section('lib'),D=section('state')
assert.equal(notes.length,cases.length)
notes.forEach((n,i)=>{
 assert.equal(n.id,i)
 for(const k of ['what','mechanism','evidence','view','counter','pilot','decision'])assert.ok(n[k].length>8)
 assert.ok(n.refs.length>0&&n.refs.every(([s,u])=>s&&u.startsWith('https://')))
 assert.ok(n.related.length>0&&n.related.every(r=>r.id!==i&&notes[r.id]&&r.why))
})
const ids=A.nodes.map(n=>n.id)
assert.ok(A.edges.every(e=>e.claim&&e.url.startsWith('https://')&&ids.includes(e.a)&&ids.includes(e.b)))
for(const a of ids)for(const b of ids){
 const routes=publicPaths(A.edges,a,b)
 assert.ok(routes.length<=6)
 routes.forEach((p,k)=>{
  assert.equal(p.nodes[0],a);assert.equal(p.nodes.at(-1),b)
  assert.equal(p.nodes.length,new Set(p.nodes).size)
  assert.equal(p.nodes.length,p.edges.length+1);assert.ok(p.edges.length<=6)
  if(k)assert.ok(p.edges.length>=routes[k-1].edges.length)
  p.edges.forEach((j,l)=>assert.deepEqual(new Set([A.edges[j].a,A.edges[j].b]),new Set(p.nodes.slice(l,l+2))))
 })
}
const paths=publicPaths(A.edges,'mu','meta').map(t=>t.nodes.join('/'))
assert.ok(paths.includes('mu/aston/meta')&&paths.includes('mu/llama/meta'))
assert.equal(publicPaths(A.edges,'mu','meta','direct').length,0)
assert.ok(publicPaths(A.edges,'kp','dm').some(q=>q.nodes.includes('sarah')))
assert.equal(compareCost(.1,5,20,5,10,80).resolved,2.0625)
assert.equal(compareCost(.1,5,20,5,10,0).resolved,null)
assert.ok(W.rows.length===D.items.length)
for(const {a,b,names} of W.overlaps){
 assert.ok(a!==b&&new Set(names).size>=2)
 for(const i of [a,b])assert.equal(D.items[i].kind,'论文')
}
for(const b of W.bridges){assert.notEqual(W.rows[b.a].org,W.rows[b.b].org);assert.notEqual(D.items[b.a].kind,D.items[b.b].kind)}
const R=A.recent
assert.ok(R.entries.filter(t=>t.date>='2026-09-23').length>=23)
for(const t of R.entries)for(const h of t.hosts)for(const g of t.guests)assert.ok(A.edges.some(e=>e.a===h&&e.b===g&&e.episode===t.id))
assert.ok(publicPaths(A.edges,'dwark','lex').some(r=>r.nodes.includes('daniel')))
assert.ok(publicPaths(A.edges,'mu','lian').some(r=>r.nodes.includes('summit')))
assert.ok(!A.edges.some(e=>e.direct&&e.a==='summit'))
console.log(ids.length**2+' 个有序节点对、'+notes.length+' 个专题、交叉配对和成本计算通过。')
