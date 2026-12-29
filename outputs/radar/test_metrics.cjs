// Offline verification of the exact browser functions. No page or browser profile needed.
const assert = require('node:assert/strict')
const {verdict,perms,pairTest,bState}=require('./metrics.js')
const samples=require('./benchmark.json')
const xs=[...perms([1,2,3,4,5,6])]
assert.equal(xs.length,720)
assert.equal(new Set(xs.map(x=>x.join(' '))).size,720)
const outcomes=[[true,true],[true,false],[false,true],[false,false]].map(([s,f])=>
  xs.reduce((n,x)=>{const before=x.slice(),t=pairTest(x,s,f);assert.deepEqual(before,x);return n+t[3]},0))
assert.deepEqual(outcomes,[720,1,1,1])
for(const [h,wanted] of [[0,[48,48]],[24,[45,38]],[72,[43,37]]]){
 const v=samples.rows.map(x=>bState(x,h))
 assert.deepEqual([v.filter(s=>s>0).length,v.filter(s=>s===2).length],wanted)
}
const forecast={at:100,end:500,url:'u',pc:80}
const check=(merged,checked=750,state='merged',url='u')=>verdict(forecast,{
 url,checked:new Date(checked).toISOString(),merged:merged?new Date(merged).toISOString():'',state},1000)
assert.equal(check(500).y,1)
assert.equal(check(501).y,0)
assert.ok(Math.abs(check(500).score-0.04)<1e-10)
assert.ok(Math.abs(check(501).score-0.64)<1e-10)
for(const v of [check(100),check(90),check(501,490),check(0),check(0,499,'closed'),
 check(400,1001),check(0,900,'unknown'),check(0,501,'open','other'),verdict(forecast,null,600)])assert.equal(v.score,undefined)
assert.equal(check(0,500,'closed').y,0)
assert.equal(check(0,500,'open').y,0)
console.log('PASS | Order effects, cutoff replay, missing evidence and Brier scoring.')

