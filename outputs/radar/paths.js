// Search over curated evidence only. Traversal is bidirectional, claims keep their original subjects.
function publicPaths(edges,source,target,mode='all',max=6,count=6){
 const adj=new Map()
 function add(a,b,j){if(!adj.has(a))adj.set(a,[]);adj.get(a).push([b,j])}
 edges.forEach((e,j)=>{
  if(mode==='direct'&&!e.direct)return
  if(mode==='papers'&&!['论文署名','论文合著','项目贡献','初版作者','合著教材','研究贡献','公开精读','发布模型','收录讲解'].includes(e.verb))return
  add(e.a,e.b,j);add(e.b,e.a,j)
 })
 let queue=[{nodes:[source],edges:[]}],found=[]
 if(source===target)return []
 for(let k=0;k<queue.length&&found.length<count;k++){
  const p=queue[k]
  if(p.edges.length>=max)continue
  for(const [other,j] of adj.get(p.nodes.at(-1))||[]){
   if(p.nodes.includes(other))continue
   const next={nodes:[...p.nodes,other],edges:[...p.edges,j]}
   if(other===target){found.push(next);if(found.length===count)break}
   else queue.push(next)
  }
 }
 return found
}
function compareCost(roundPrice,turns,handoff,human,repeats,solved){
 const model=roundPrice*turns,staff=human*handoff/100,contact=model+staff,cost=contact*(1+repeats/100)
 return {model,staff,contact,cost,resolved:solved>0?cost/(solved/100):null}
}
if(typeof module!=='undefined'&&module.exports)module.exports={publicPaths,compareCost}

