'use strict'
const assert=require('node:assert/strict')
const {footprintGroups,footprintBlock,footprintLink,footprintNode,footprintDetail}=require('./footprints.js')
const stamp='2026-12-21T12:00:00+08:00'
function entry(repo='team/project',extra='Robotcell',n=1,kind='PR',date='2026-12-21T00:01:00+08:00'){
 return {extra,kind,date,url:'https://github.com/'+repo+'/'+(kind==='PR'?'pull':'issues')+'/'+n,source:'GitHub · '+repo}
}
const first=entry(),second=entry('group/other','robotcell',5,'议题','2026-11-21T16:00:00Z')
const items=[first,second,entry('TEAM/PROJECT'),entry('team/project','robotcell',3)]
const groups=footprintGroups(items,stamp)
assert.equal(groups.length,1)
assert.equal(groups[0].rows.length,3)
assert.equal(groups[0].count,2)
assert.equal(groups[0].name,'Robotcell')
assert.equal(footprintGroups([first,entry('TEAM/PROJECT','Robotcell',2)],stamp).length,0)
assert.equal(footprintGroups([first,second,{...first,extra:'Different'}],stamp).length,0)
for(const date of ['2026-11-21T15:59:59Z','2026-11-31T00:00:00Z','2026-12-21T04:00:01Z','2026-12-21','invalid'])
 assert.equal(footprintGroups([first,{...second,date}],stamp).length,0)
for(const extra of ['fake[bot]','github-actions','dependabot','sample-bot','robot cell','bad--name','@someone','<tag>','a'.repeat(40),'-robot','bad-'])
 assert.equal(footprintGroups([{...first,extra},{...second,extra}],stamp).length,0)
for(const url of ['https://github.com.evil.org/group/other/issues/5','https://github.com@other/group/other/issues/5',
 'http://github.com/group/other/issues/5','https://github.com/group/other/issues/5/comments','https://github.com/group/other/issues/0',
 'https://github.com/group/other/pull/5','https://github.com/group/other/issues/5?q=1','https://github.com/group/other/issues/5#foo'])
 assert.equal(footprintGroups([first,{...second,url}],stamp).length,0)
assert.equal(footprintGroups([first,entry('group/..')],stamp).length,0)
assert.equal(footprintGroups([first,entry('orgs/other')],stamp).length,0)
assert.equal(footprintGroups([first,{...second,source:'GitHub · other/project'}],stamp).length,0)
assert.equal(footprintGroups([first,{...second,kind:'提交'}],stamp).length,0)
assert.equal(footprintGroups(items,'invalid').length,0)
let dialog=''
Object.assign(globalThis,{D:{items,stamp},people:{robot:{kind:'账号',name:'Robotcell'},mu:{kind:'人物',name:'Robotcell'}},
 pane:s=>s,badge:s=>s,jump:(s,a)=>s+' '+a,heading:(s,n)=>s+n,esc:s=>s,itemRow:(i,t)=>i+' '+t,showDialog:(t,s)=>{dialog=t+s}})
assert.match(footprintBlock(),/2 仓库 · 3 条/)
assert.match(footprintLink(1),/footprintDetail\(0\)/)
assert.equal(footprintLink(36),'')
assert.match(footprintNode('robot'),/Robotcell/)
assert.equal(footprintNode('mu'),'')
assert.equal(footprintNode('missing'),'')
footprintDetail(0)
assert.match(dialog,/2 个 PR · 1 个议题/)
assert.match(dialog,/Issue #5/)
assert.match(dialog,/不能推断项目合作/)
D.items=[]
assert.equal(footprintLink(0),'')
assert.match(footprintBlock(),/没有符合条件/)
console.log('footprints OK · identity, boundaries, repository URLs, deduplication, UI')
