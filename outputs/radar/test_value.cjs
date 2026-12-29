'use strict';
// Run with node test_value.cjs. Offline fixtures are relative to this script.
const assert = require('node:assert/strict');
const V = require('./value_logic.js');
const archive = require('./interviews.json');
const ratings = require('./value.json');
const asof = '2026-12-21';
const real = { ...archive, ...ratings, asof };
const weights = V.presets['低算力实验'];
const close = (v, want, label = '') =>
  assert.ok(Number.isFinite(v) && Math.abs(v - want) < 1e-8, label + ' ' + v + ' ≠ ' + want);
function find(rows, id) {
  const r = rows.find(x => x.id === id);
  assert.ok(r, 'missing ' + id);
  return r;
}
function sample(id, date, show, guests, hosts, digits = '11111', idea = 'x') {
  return { id, date, show, guests, hosts, q: id, url: 'https://example.com/episode/' + id,
           alt: '', r: [idea, digits, 'claim', 'notes'] };
}
function fixture(entries) {
  return {asof, names: {a: 'Alice', b: 'Bob', c: 'Chris', h: 'Host', k: 'Kelly'},
          ideas: {x: ['X'], y: ['Y']}, entries,
          ratings: Object.fromEntries(entries.map(e => [e.id, e.r]))};
}

// Each column contributes 0, half or all of its weight. Scaling the weights
// leaves the result unchanged. A one-column preset isolates one criterion.
for (const w of Object.values(V.presets)) {
  assert.equal(w.length, V.rules.length);
  assert.equal(w.reduce((s, v) => s + v, 0), 100);
  close(V.score('00000', w), 0);
  close(V.score('11111', w), 50);
  close(V.score('22222', w), 100);
  close(V.score('12221', w), V.score('12221', w.map(x => x * 7)));
}
close(V.score('12221', weights), 85);
close(V.score('12221', [0, 1, 0, 0, 0]), 100);
close(V.score('12221', [0, 0, 0, 0, 1]), 50);

// Recompute the complete archive from the primary per-episode ratings.
// The idea grouping is keyed by ID throughout, independent of display order.
const pristine = JSON.stringify(real);
const selected = real.entries.filter(x => x.date >= '2026-09-23' && x.date <= asof);
assert.deepEqual(real.entries.map(x => x.id).sort(), Object.keys(real.ratings).sort());
for (const w of Object.values(V.presets)) {
  const r = V.build(real, [], 90, w);
  assert.equal(r.talks.length, selected.length);
  const scores = selected.map(e => {
    const t = find(r.talks, e.id);
    const [idea, digits] = real.ratings[e.id];
    assert.match(digits, /^[012]{5}$/);
    const expected = w.reduce((total, weight, j) => total + weight * Number(digits[j]) / 2, 0);
    close(t.s, expected, e.id);
    assert.equal(t.topicID, idea);
    assert.equal(t.title, e.q);
    return expected;
  });
  close(r.prior, scores.reduce((s, v) => s + v, 0) / scores.length);
  for (const role of ['guests', 'hosts', 'idea']) {
    const ids = selected.flatMap(e => role === 'idea' ? [real.ratings[e.id][0]] : e[role]);
    assert.deepEqual(new Set(r[role].map(g => g.id)), new Set(ids));
    for (const g of r[role]) {
      const xs = selected.filter(e => role === 'idea' ? real.ratings[e.id][0] === g.id : e[role].includes(g.id));
      const values = xs.map(e => find(r.talks, e.id).s);
      const total = values.reduce((a, b) => a + b, 0);
      assert.equal(g.n, xs.length);
      assert.equal(g.xs.length, xs.length);
      assert.deepEqual(new Set(g.xs.map(e => e.id)), new Set(xs.map(e => e.id)));
      close(g.raw, total / xs.length);
      close(g.s, (total + 2 * r.prior) / (xs.length + 2));
      const dates = xs.map(e => e.date).sort();
      assert.equal(g.first, dates[0]);
      assert.equal(g.date, dates.at(-1));
      assert.equal(g.span, (Date.parse(g.date) - Date.parse(g.first)) / 86400000);
      // Hold the window mean fixed and remove each episode in turn.
      const drop = values.map((_, j) => {
        const rest = values.filter((_, k) => k !== j);
        return (rest.reduce((a, b) => a + b, 0) + 2 * r.prior) / (rest.length + 2);
      });
      close(g.lo, Math.min(...drop), g.id + ' min');
      close(g.hi, Math.max(...drop), g.id + ' max');
      if (g.n === 1) close(g.lo, r.prior);
    }
  }
}
assert.equal(JSON.stringify(real), pristine);

// Boundary dates use the saved snapshot rather than the machine clock.
// Tied episode scores share a competition rank and show newer dates first.
{
  const data = fixture([
    sample('edge', '2026-09-23', 'One', ['a'], ['h']),
    sample('past', '2026-09-22', 'One', ['a'], ['h'], '22222'),
    sample('future', '2026-12-22', 'One', ['a'], ['h'], '22222'),
    sample('b', asof, 'One', ['a'], ['h']),
    sample('a', asof, 'One', ['a'], ['h']),
    sample('low', asof, 'One', ['b'], ['h'], '00000')
  ]);
  const r = V.build(data, [], 90, weights);
  assert.deepEqual(r.talks.map(t => t.id), ['a', 'b', 'edge', 'low']);
  assert.deepEqual(r.talks.map(t => t.rank), [1, 1, 1, 4]);
  assert.equal(V.build(data, [], 1, weights).talks.length, 3);
  const all = V.build(data, [], 0, weights);
  assert.ok(all.talks.some(t => t.id === 'past'));
  assert.ok(!all.talks.some(t => t.id === 'future'));
  const empty = V.build(fixture([]), [], 90, weights);
  assert.equal(empty.prior, 0);
  for (const key of ['hosts', 'guests', 'talks', 'idea']) assert.deepEqual(empty[key], []);
}

// A repeated host on one show can qualify. Guests need two shows and a
// 14-day span. A single guest present in every episode limits an idea.
{
  const a = sample('one', '2026-12-07', 'Lab', ['a', 'a', 'b'], ['h', 'h'], '22222');
  const b = sample('two', asof, ' ＬＡＢ ', ['a', 'c'], ['h'], '00000');
  const run = (later, extra = []) => V.build(fixture([a, later, ...extra]), [], 90, weights);
  const same = run(b);
  const guest = find(same.guests, 'a'), host = find(same.hosts, 'h');
  assert.equal(guest.n, 2);
  assert.equal(host.n, 2);
  assert.equal(guest.shows, 1);
  assert.equal(guest.span, 14);
  assert.equal(host.enough, true);
  assert.equal(guest.enough, false);
  assert.equal(find(same.guests, 'b').tier, 2);
  assert.equal(find(same.guests, 'b').rank, 1);
  assert.equal(guest.rank, 1);
  const other = {...b, show: 'Two'};
  const multi = run(other);
  assert.equal(find(multi.guests, 'a').enough, true);
  assert.equal(find(multi.idea, 'x').enough, false);
  assert.equal(find(multi.idea, 'x').top, 2);
  assert.equal(find(multi.idea, 'x').main, 'a');
  const short = run({...other, date: '2026-12-20'});
  assert.equal(find(short.guests, 'a').enough, false);
  assert.equal(find(short.hosts, 'h').enough, false);
  const wider = run(other, [sample('three', '2026-12-14', 'Two', ['b'], ['a'])]);
  assert.equal(find(wider.idea, 'x').enough, true);
  assert.equal(find(wider.guests, 'a').n, 2);
  assert.equal(find(wider.hosts, 'a').n, 1);
  assert.equal(find(wider.hosts, 'a').xs[0].id, 'three');
  assert.equal(find(run({...b, guests: ['c']}).idea, 'x').enough, false);
  assert.equal(find(run({...other, guests: ['c'], date: '2026-12-20'}).idea, 'x').enough, false);
}

// Local additions: secondary links, short URLs, media timestamps, Apple
// episode keys and Unicode-equivalent person names.
{
  const seed = sample('seed', '2026-12-01', 'One', ['a'], ['h']);
  seed.alt = 'https://www.youtube.com/watch?v=K-7ml6dpVJo&t=30s';
  const local = {...sample('local', asof, 'Two', ['ＡＬＩＣＥ', ' alice ', 'Dee', 'DEE'], ['Host', 'host']),
                 url: 'https://podcasts.apple.com/show/id123?i=10'};
  const additions = [
    {...local, id: 'mirror', url: 'https://youtu.be/K-7ml6dpVJo?si=x'},
    {...local, id: 'duplicate', url: seed.url + '/?utm_source=test'},
    local,
    {...local, id: 'again', url: local.url + '&utm_source=app'},
    {...local, id: 'different', url: 'https://podcasts.apple.com/show/id123?i=11'}
  ];
  const r = V.build(fixture([seed]), additions, 90, weights);
  assert.deepEqual(r.talks.map(t => t.id).sort(), ['different', 'local', 'seed']);
  assert.equal(r.guests.length, 2);
  assert.equal(find(r.guests, 'a').n, 3);
  assert.equal(find(r.hosts, 'h').n, 3);
  assert.equal(r.guests.find(g => g.title === 'Dee').n, 2);
  assert.equal(find(r.talks, 'local').local, true);
}

// A reading contributes its minutes once regardless of guest count. Missing,
// zero and out-of-window logs cannot raise personal yield or rankings.
{
  const data = fixture([
    sample('useful', asof, 'A', ['a', 'b'], ['h'], '00000'),
    sample('notUsed', '2026-12-18', 'B', ['b'], ['h'], '22222'),
    sample('zero', '2026-12-17', 'C', ['a'], ['h']),
    sample('unread', '2026-12-16', 'D', ['c'], ['k']),
    sample('old', '2025-12-16', 'E', ['c'], ['k'])
  ]);
  const logs = {useful:{mins:15, good:true}, notUsed:{mins:25, good:false},
                zero:{mins:0, good:true}, old:{mins:7, good:true}};
  const r = V.build(data, [], 90, weights, logs);
  assert.deepEqual(r.reading(r.talks), {done:2, mins:40, useful:1, yield:1.5});
  assert.deepEqual(find(r.guests, 'b').log, r.reading(r.talks));
  assert.deepEqual(find(r.idea, 'x').log, r.reading(r.talks));
  assert.equal(find(r.guests, 'a').log.yield, 4);
  assert.deepEqual(find(r.hosts, 'k').log, {done:0, mins:0, useful:0, yield:0});
  assert.equal(find(r.talks, 'useful').log.done, 1);
  const plain = V.build(data, [], 90, weights);
  for (const k of ['talks', 'guests', 'hosts']) {
    assert.deepEqual(r[k].map(x => [x.id, x.s, x.rank]), plain[k].map(x => [x.id, x.s, x.rank]));
  }
}
console.log('访谈评分、日期窗口、去重、角色、跨期门槛、逐期剔除和阅读复盘检查通过。');

{
 assert.notEqual(V.linkKey('https://example.org/play?episode=1'),V.linkKey('https://example.org/play?episode=2'));
 const x=[sample('a','2026-12-01','A',['a'],['b'],'22222'),sample('b','2026-12-02','B',['a'],['b'],'00000'),sample('c','2026-12-01','C',['a'],['b'],'22222'),{...sample('d','2026-10-09','D',['a'],['b']),local:true}];
 const yes={mins:10,good:true},no={mins:10,good:false};
 assert.equal(V.concordance(x,{a:yes}).rows[0].ratio,null);
 const z=V.concordance(x,{a:yes,b:no,c:no,d:yes});
 assert.equal(z.n,3);assert.equal(z.pairs,2);
 assert.equal(z.rows[0].ratio,0.75);assert.equal(z.rows.at(-1).ratio,0.25);
 console.log('阅读收获配对、时间基线与单集参数检查通过。')
}
{
 const a=V.build(real,[],0,weights);
 let n=0;
 for(let y=2022;y<=2026;y++){
  let cut=V.build(real,[],y,weights);n+=cut.talks.length;
  assert(cut.talks.length>0&&cut.talks.every(x=>x.date.startsWith(String(y))));
 }
 assert.equal(n,a.talks.length);
 for(let k of ['guests','hosts','idea']){
  const s=V.series(a[k]);assert(s.every(g=>g.count>=2));
  for(let x of s){
   assert.equal(x.count,new Set(x.xs.map(y=>y.date.slice(0,4))).size);
   let avg=0;
   for(const y in x.years){
    const ts=x.xs.filter(t=>t.date.startsWith(y));
    assert.equal(x.years[y].n,ts.length);avg+=ts.reduce((sum,t)=>sum+t.s,0)/ts.length;
   }
   close(avg/x.count,x.average);
  }
 }
 assert.equal(find(V.series(a.guests),'mark').count,5);
 assert.equal(find(V.series(a.guests),'tianqi').count,2);
 console.log('年度窗口、空白年份与各年等权统计通过。')
}
