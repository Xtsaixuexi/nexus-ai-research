// Usage: node radar/trace_audit.cjs [anonymized.json] [--json]
// Emit counts only. Text, per-record outcomes and the input filename stay private.
const fs=require('node:fs')
const {traceBound,traceDemo,cleanTraceRows}=require('./traces.js')
function audit(rows){
 const fields=['output','error','started','allowed']
 const tests=Array.from({length:16},(_,m)=>{
  const keys=fields.filter((_,i)=>m&(1<<i))
  const {n,best,bits,unique,ambiguous,parts}=traceBound(rows,keys)
  return {keys,n,groups:parts.length,best,minErrors:n-best,ambiguous,singletons:unique,bits:+bits.toFixed(6)}
 })
 const minLoss=tests[15].minErrors
 const minimal=tests.filter(t=>t.minErrors===minLoss&&!tests.some(v=>v.minErrors===minLoss&&v.keys.length<t.keys.length&&v.keys.every(k=>t.keys.includes(k))))
 return {tests,minLoss,minimal:minimal.map(x=>x.keys),missing:Object.fromEntries(fields.map(k=>[k,rows.filter(r=>r[k]==null).length]))}
}
if(require.main===module){
 const args=process.argv.slice(2).filter(t=>t!=='--json')
 try{
  if(args.length>1)throw Error('使用 node radar/trace_audit.cjs [样本.json] [--json]')
  if(args.length&&fs.statSync(args[0]).size>2000000)throw Error('文件超过 2 MB。')
  const rows=cleanTraceRows(args.length?JSON.parse(fs.readFileSync(args[0],'utf8').replace(/^\uFEFF/,'')):traceDemo())
  const report={dataset:args.length?'local':'synthetic',...audit(rows)}
  if(process.argv.includes('--json'))console.log(JSON.stringify(report,null,2))
  else{
   console.log(args.length?'本地样本':'合成示例 A','共',rows.length,'条。逐一枚举四个字段的 16 种组合。')
   console.table(report.tests.map(x=>({字段:x.keys.join('+')||'无',分组:x.groups,至少错分:x.minErrors,混合组条数:x.ambiguous,单条组:x.singletons,条件熵:x.bits})))
   console.log('达到本批样本最低错分数的最简组合（无法再删字段）',report.minimal)
   console.log('各字段缺失数',report.missing)
   console.log('样本内上限无法代表新样本准确率。请排除唯一编号、缺失和真相泄漏，并用独立留出集验证。')
  }
 }catch(e){console.error(e.code||e instanceof SyntaxError?'输入文件不可读或 JSON 格式错误。':e.message);process.exitCode=1}
}
module.exports={audit}
