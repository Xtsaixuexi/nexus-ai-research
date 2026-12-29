const {traceBound,traceDemo,cleanTraceRows}=require('./traces.js'),assert=require('node:assert/strict')
const approx=(x,y)=>assert.ok(Math.abs(x-y)<1e-11)
for(const mode of ['a','b']){
 const r=cleanTraceRows(traceDemo(mode))
 const keys=['output','error','started','allowed']
 const a=traceBound(r,['output','error'])
 assert.equal(a.n,30);assert.equal(a.best,20);assert.equal(a.ambiguous,20)
 approx(a.bits,2/3)
 assert.deepEqual(a.parts[0].counts,mode==='a'?[1,0,1]:[1,1,0])
 const b=traceBound(r,keys.slice(0,3));assert.equal(b.best,30);assert.equal(b.ambiguous,0);approx(b.bits,0)
 approx(traceBound(r,[]).bits,Math.log2(3))
 for(let mask=0;mask<16;mask++){
  const base=keys.filter((k,i)=>mask&(1<<i)),z=traceBound(r,base)
  for(const key of keys.filter(k=>!base.includes(k))){
   const ext=traceBound(r,[...base,key])
   assert.ok(ext.bits<=z.bits+1e-11&&ext.best>=z.best&&ext.ambiguous<=z.ambiguous)
  }
 }
}
const ok={truth:'denied',output:'a'}
for(const v of [[],{},null,[null],[{...ok,error:1}],[{...ok,truth:'other'}],Array(5001).fill(ok)])assert.throws(()=>cleanTraceRows(v))
assert.equal(cleanTraceRows([ok])[0].error,null)
const rows=cleanTraceRows([ok,ok,{...ok,truth:'failed'}])
assert.equal(traceBound(rows,['error']).best,2)
console.log('日志上界、条件熵、字段细分单调性和 JSON 校验通过。')
const report=require('./trace_audit.cjs').audit(traceDemo())
assert.equal(report.tests.length,16)
assert.deepEqual(report.minimal,[['error','started'],['error','allowed']])
assert.equal(report.minLoss,0)
