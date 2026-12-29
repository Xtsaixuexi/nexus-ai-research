// The focused path is rendered alongside alternate evidence and adjacent facts.
// Every visible segment corresponds to one concrete relation in the curated table.
let pathLayout='network'
function showNetwork(path){
 const ids=path.nodes,first=ids[0],last=ids.at(-1),fromSet=new Set(ids),chosen=new Set(path.edges)
 let extra=[],primary=[],links=[]
 const add=(id,x,y,sel=false)=>{
  const group=sel?primary:extra
  if(!sel&&fromSet.has(id))return
  group.push({id,x,y,sel});fromSet.add(id)
 }
 const eligible=e=>routeMode==='all'||routeMode==='direct'&&e.direct||routeMode==='papers'&&['论文署名','论文合著','项目贡献','初版作者','合著教材','研究贡献','公开精读','发布模型','收录讲解'].includes(e.verb)
 const branches=id=>incident(id).filter(eligible).map(e=>reverseEnd(e,id))
 const pos=ids.length===2?[26,74]:ids.length===3?[16,50,84]:[12,37,63,88]
 ids.forEach((id,k)=>add(id,pos[k],49,true))
 const from=branches(first),to=branches(last)
 const both=from.filter(v=>to.includes(v)&&!fromSet.has(v))
 if(both.length)add(both[0],50,15)
 const inner=ids.slice(1,-1).flatMap(branches)
 for(const [pool,x] of [[from,15],[to,85],[[...inner,...both],50]]){
  for(const y of [15,82]){
   if(extra.some(z=>z.x===x&&z.y===y))continue
   const next=pool.find(v=>!fromSet.has(v))
   if(next)add(next,x,y)
  }
 }
 const dots=[...primary,...extra]
 const coords=Object.fromEntries(dots.map(v=>[v.id,v]))
 A.edges.forEach((e,j)=>{
  const a=coords[e.a],b=coords[e.b]
  if(!a||!b||!eligible(e))return
  const main=chosen.has(j)
  if(!main&&a.sel&&b.sel)return
  if(!main&&a.y===b.y&&Math.abs(a.x-b.x)>49)return
  if(!main&&a.x===b.x&&Math.abs(a.y-b.y)>50)return
  links.push({a,b,j,main})
 })
 const lines=links.map(({a,b,main,j})=>`<path d="M${a.x} ${a.y} L${b.x} ${b.y}" stroke="${main?'#a2f2cb':'#8ecebc'}" stroke-width="${main?2:1.2}" opacity="${main?1:.6}" stroke-dasharray="${main?'none':'4 4'}" vector-effect="non-scaling-stroke" fill="none"/>`).join('')
 const dotsHTML=dots.map(({id,x,y,sel})=>{
  let n=people[id]
  return `<button class="vtx3 ${sel?'central3':''} cat${n.kind}" style="left:${x}%;top:${y}%" onclick="entity('${id}')" title="${esc(n.kind+' · '+n.name)}"><i>${sel?glyphs[n.kind]:''}</i><strong>${esc(n.name)}</strong></button>`
 }).join('')
 const labels=path.edges.map((j,i)=>`<button class="verb3 ${routeEdge===i?'selected':''}" style="left:${(pos[i]+pos[i+1])/2}%" onclick="showStep(${i})">${esc(A.edges[j].verb)}</button>`).join('')
 return `<div class="sky3"><svg viewBox="0 0 100 100" preserveAspectRatio="none" aria-hidden="true">${lines}</svg>${dotsHTML}${labels}</div>`
}
function neighborhoodMode(m){
 pathLayout=m;drawPaths()
}


matchMedia('(max-width: 710px)').addEventListener('change',()=>{if(el('atPlot'))drawPaths()})
