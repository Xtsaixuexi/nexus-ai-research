// GitHub account overlap from the local snapshot only. No identities are inferred.
function footprintGroups(items,stamp){
 const utc=Date.parse(stamp),day=t=>Math.floor((t+28800000)/86400000)
 if(!Number.isFinite(utc)||!Array.isArray(items))return []
 const valid=s=>typeof s==='string'&&/^[a-z\d](?:[a-z\d]|-(?=[a-z\d])){0,38}$/i.test(s)
 const byRecord=new Map(),ambiguous=new Set()
 items.forEach((x,i)=>{
  if(!x||!['PR','议题'].includes(x.kind)||!valid(x.extra)||/bot$|^bot-|^github-actions$|^renovate$|^dependabot$|^copilot$|^web-flow$/i.test(x.extra))return
  if(typeof x.url!=='string'||typeof x.source!=='string'||typeof x.date!=='string')return
  const u=/^https:\/\/github\.com\/([a-zA-Z0-9-]+)\/([a-zA-Z0-9_.-]{1,100})\/(pull|issues)\/([1-9]\d{0,14})\/?$/.exec(x.url)
  if(!u||!valid(u[1])||!/[a-z\d]/i.test(u[2])||/\.git$/i.test(u[2])||u[3]!== (x.kind==='PR'?'pull':'issues'))return
  if(/^(orgs|users|apps|settings|marketplace|collections|topics|features|search|sponsors|login|explore)$/i.test(u[1]))return
  const repo=u[1]+'/'+u[2],key=repo.toLowerCase(),login=x.extra.toLowerCase()
  if(x.source.toLowerCase()!=='github · '+key)return
  if(!/^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d(?:\.\d+)?(?:Z|[+-]\d\d:\d\d)$/.test(x.date))return
  const time=Date.parse(x.date)
  if(!Number.isFinite(time)||time>utc||day(utc)-day(time)>=30)return
  if(new Date(x.date.slice(0,10)+'T00:00:00Z').toISOString().slice(0,10)!==x.date.slice(0,10))return
  // GitHub issues and pull requests share a number space within each repository.
  const id=key+'#'+u[4],old=byRecord.get(id)
  if(old&&(old.login!==login||old.kind!==x.kind)){ambiguous.add(id);return}
  if(!old||time>old.time)byRecord.set(id,{i,login,name:x.extra,repo,key,kind:x.kind,number:u[4],time})
 })
 const accounts=new Map()
 for(const [id,row] of byRecord){
  if(ambiguous.has(id))continue
  if(!accounts.has(row.login))accounts.set(row.login,[])
  accounts.get(row.login).push(row)
 }
 const groups=[]
 for(const [login,rows] of accounts){
  rows.sort((a,b)=>b.time-a.time||a.i-b.i)
  const count=new Set(rows.map(x=>x.key)).size
  if(count>=2)groups.push({login,name:rows[0].name,count,rows})
 }
 return groups.sort((a,b)=>b.count-a.count||b.rows.length-a.rows.length||b.rows[0].time-a.rows[0].time||a.login.localeCompare(b.login))
}
function footprintData(){
 if(footprintData.source!==D.items||footprintData.stamp!==D.stamp){
  footprintData.source=D.items;footprintData.stamp=D.stamp
  footprintData.groups=footprintGroups(D.items,D.stamp)
 }
 return footprintData.groups
}
function footprintBlock(){
 const groups=footprintData()
 return pane(heading('同账号跨仓记录',badge(groups.length+' 个账号','green'))+
  '<p class="nxquiet">按北京时间近 30 个自然日内创建的 PR 和议题统计，含历史收录。仅计至少涉及两个仓库的登录名，排除常见机器人账号。同一账号出现不代表项目合作。</p>'+
  (groups.map((g,k)=>'<div class="nxline thin">'+jump('@'+g.name,'footprintDetail('+k+')')+'<small>'+g.count+' 仓库 · '+g.rows.length+' 条</small></div>').join('')||'<p class="nxquiet">当前样本中没有符合条件的账号。</p>'))
}
function footprintButton(k){
 const g=footprintData()[k]
 return g?jump('@'+g.name+' · '+g.count+' 个仓库 ↗','footprintDetail('+k+')','outline'):''
}
function footprintLink(i){
 return footprintButton(footprintData().findIndex(g=>g.rows.some(r=>r.i===i)))
}
function footprintNode(id){
 const n=people[id]
 return n&&n.kind==='账号'?footprintButton(footprintData().findIndex(g=>g.login===n.name.toLowerCase())):''
}
function footprintDetail(k){
 const g=footprintData()[k]
 if(!g)return
 const prs=g.rows.filter(r=>r.kind==='PR').length
 const groups=new Map()
 for(const row of g.rows){
  if(!groups.has(row.key))groups.set(row.key,[])
  groups.get(row.key).push(row)
 }
 const perRepo=Array.from(groups.values()).map(rs=>'<h3 class="gap">'+esc(rs[0].repo)+' · '+rs.length+' 条</h3>'+
  rs.map(r=>itemRow(r.i,(r.kind==='PR'?'PR':'Issue')+' #'+r.number)).join('')).join('')
 showDialog('@'+g.name+' · 跨仓记录','<p>'+g.count+' 个仓库 · '+prs+' 个 PR · '+(g.rows.length-prs)+' 个议题</p>'+
  '<div class="nxcalc alert">同一 GitHub 登录名只能说明在多个仓库提交过公开记录。不能推断项目合作、维护者身份或技术依赖。</div>'+
  '<p class="nxquiet">截至 '+esc(D.stamp.slice(0,10))+'，按北京时间近 30 个自然日的创建时间筛选。按仓库与编号去重，含历史收录。点开标题查看原文和状态。</p>'+perRepo)
}
if(typeof module!=='undefined'&&module.exports)module.exports={footprintGroups,footprintBlock,footprintLink,footprintNode,footprintDetail}
