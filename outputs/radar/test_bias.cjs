// Run with node test_bias.cjs. No browser, network or packages required.
const assert = require('node:assert/strict')
const { performance } = require('node:perf_hooks')
const { biasTrial, biasLab } = require('./bias.js')

const near = (x,y,tolerance) => assert.ok(Math.abs(x-y) < tolerance,
  'expected '+x+' within '+tolerance+' of '+y)
const t0 = performance.now()
const a = biasTrial()
const ms = performance.now()-t0
assert.deepEqual(a, biasTrial(20,4,651))
assert.notEqual(a.trainMean, biasTrial(20,4,652).trainMean)
assert.equal(a.rounds, 12000)
assert.equal(a.se, 0.5)
near(a.threshold, 1.6448536269514722/2, 1e-12)
near(a.theoretical, 1-0.95**20, 1e-12)
near(a.trainMean, 1.867475/2, 0.025)
near(a.testMean, 0, 0.025)
assert.equal(a.hits/a.rounds, a.trainRate)
assert.equal(a.retestHits/a.rounds, a.testRate)
assert.equal(a.confirmed/a.hits, a.confirmationRate)
assert.ok(a.confirmed <= a.retestHits && a.confirmed <= a.hits)
near(a.confirmationRate, 0.05, 0.015)

const one = biasTrial(1,4,0)
near(one.theoretical, 0.05, 1e-12)
near(one.trainMean, 0, 0.025)
const many = biasTrial(256,4,4294967295)
assert.ok(one.trainMean < a.trainMean && a.trainMean < many.trainMean)
for(const r of [one,a,many]){
  near(r.trainRate, r.theoretical, 0.02)
  near(r.testRate, 0.05, 0.01)
  near(r.testMean, 0, 0.025)
}
// Same standardized noise, different standard errors.
for(const m of [1,16,64,1024]){
  const r = biasTrial(20,m,651)
  for(const key of ['trainMean','testMean','se','threshold'])
    near(r[key]*Math.sqrt(m), a[key]*2, 1e-12)
  for(const key of ['hits','retestHits','confirmed','theoretical'])
    assert.equal(r[key], a[key])
}
for(const args of [[0],[257],[2.5],['5'],[NaN],[2,0],[2,1025],[2,Infinity],
  [2,4,-1],[2,4,4294967296],[2,4,'1']])
  assert.throws(()=>biasTrial(...args), RangeError)

let html, title
global.badge = label => label
global.nxbtn = (label,act,on) => '<button aria-pressed="'+on+'" onclick="'+act+'">'+label+'</button>'
global.jump = global.nxbtn
global.showDialog = (t,h) => {title=t; html=h}
biasLab()
assert.match(title, /选优偏差/)
for(const act of ['biasLab(1,4,651)','biasLab(20,16,651)','biasLab(20,4,652)',
  'biasLab()', 'dossier(3)']) assert.ok(html.includes('onclick="'+act+'"'),act)
assert.ok(html.includes(a.hits+' 轮') && html.includes(a.confirmed+' 轮'))
assert.equal(html.match(/aria-pressed="true"/g).length, 2)
assert.doesNotMatch(html,/NaN|Infinity/)
biasLab(1,1,4294967295)
assert.ok(html.includes('biasLab(1,1,0)'))
console.log('biasTrial + biasLab passed. Default simulation took '+ms.toFixed(1)+' ms.')
