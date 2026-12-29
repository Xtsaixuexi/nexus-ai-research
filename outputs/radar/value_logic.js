'use strict';
const VB=(()=>{
const presets={'低算力实验':[20,30,25,15,10],'读博选题':[20,20,45,10,5],'产品验证':[15,20,10,45,10],'职业与产业':[15,5,10,20,50]};
const rules=[
 ['定位核验','只有标题','整场视频或节目说明','有逐字稿、文字问答或章节'],
 ['低算力实测','缺少可执行任务','只能做局部模拟或需外部数据','可在普通电脑做对照或回放'],
 ['研究深度','经历或感受','有方法框架','能提出可控变量和反例'],
 ['产品落地','尚无具体场景','间接启发产品','可以测成本、质量或可靠性'],
 ['职业与产业','缺少决策信息','有间接关联','直接涉及岗位、组织或经济决策']
];
const sum=xs=>xs.reduce((a,b)=>a+b,0),mean=xs=>xs.length?sum(xs)/xs.length:0;
const day=d=>Date.parse(d.slice(0,10)+'T00:00:00Z')/86400000;
const score=(digits,w)=>sum([...digits].map((v,i)=>Number(v)*w[i]))*50/sum(w);
function build(data,more,days,w,logs={}){
 let names={...data.names},base=data.entries.map(x=>({...x,r:data.ratings[x.id]})),seen=new Set(base.flatMap(e=>[e.url,e.alt].filter(Boolean).map(linkKey)));
 const labels=new Map(Object.entries(names).map(([k,v])=>[norm(v),k]));
 function id(v){let n=norm(v);if(!labels.has(n)){labels.set(n,'own_'+n);names['own_'+n]=v}return labels.get(n)}
 for(const e of more){
  if(seen.has(linkKey(e.url)))continue;
  seen.add(linkKey(e.url));
  base.push({...e,local:true,guests:[...new Set(e.guests.map(id))],hosts:[...new Set(e.hosts.map(id))]})
 }
 let eligible=base.filter(e=>day(e.date)<=day(data.asof)&&(days>1900?e.date.slice(0,4)===String(days):!days||day(data.asof)-day(e.date)<days));
 const talks=eligible.map(e=>({...e,n:1,title:e.q,s:score(e.r[1],w),tier:0,topicID:e.r[0]})).sort(order);
 const prior=mean(talks.map(e=>e.s));
 function reading(xs){
  let done=xs.map(e=>logs[e.id]).filter(x=>x&&x.mins>0),mins=sum(done.map(x=>x.mins)),useful=done.filter(x=>x.good).length;
  return {done:done.length,mins,useful,yield:mins?60*useful/mins:0}
 }
 function group(key){
  let map=new Map();
  for(let e of talks)for(let k of new Set(key==='idea'?[e.topicID]:e[key])){
   if(!map.has(k))map.set(k,[]);map.get(k).push(e)
  }
  return [...map].map(([k,xs])=>{
   let dates=xs.map(e=>e.date).sort(),span=day(dates.at(-1))-day(dates[0]),shows=new Set(xs.map(e=>norm(e.show))).size,n=xs.length;
   let total=sum(xs.map(e=>e.s)),s=(total+2*prior)/(n+2);
   let drop=xs.map(e=>(total-e.s+2*prior)/(n+1));
   let count=new Map;
   for(let ep of xs)for(let g of new Set(ep.guests))count.set(g,(count.get(g)||0)+1);
   let [main,top]=[...count].sort((a,b)=>b[1]-a[1])[0]||['',0];
   let enough=span>=14&&(key==='hosts'||shows>=2)&&(key!=='idea'||top<n);
   return {id:k,title:key==='idea'?data.ideas[k][0]:names[k],s,n,raw:total/n,date:dates.at(-1),first:dates[0],span,shows,xs,
    main,top,tier:enough?0:key==='idea'||n>=2?1:2,enough,lo:Math.min(...drop),hi:Math.max(...drop),log:reading(xs)}
  }).sort(order)
 }
 const results={prior,names,talks,guests:group('guests'),hosts:group('hosts'),idea:group('idea'),reading};
 for(let x of talks)x.log=reading([x]);
 for(let key of ['talks','guests','hosts','idea']){
  let a=results[key],index=0;
  a.forEach((x,i)=>{if(!i||x.tier!==a[i-1].tier)index=i;x.rank=i>index&&Math.abs(x.s-a[i-1].s)<1e-8?a[i-1].rank:i-index+1})
 }
 return results
}
function norm(s){return s.normalize('NFKC').trim().toLowerCase().replace(/\s+/g,' ')}
function linkKey(s){
 try{let u=new URL(s),host=u.hostname.replace(/^(?:www|m)\./,'');
 if(['youtube.com','youtu.be'].includes(host)){let id=host==='youtu.be'?u.pathname.slice(1):u.searchParams.get('v');if(id)return 'yt:'+id}
 if(host==='podcasts.apple.com'&&u.searchParams.has('i'))return host+'?i='+u.searchParams.get('i');
 for(let k of [...u.searchParams.keys()])if(/^(utm_|fbclid$|gclid$)/i.test(k))u.searchParams.delete(k);
 u.searchParams.sort();return host+u.pathname.replace(/\/+$/,'')+u.search
 }catch{return s}
}
function order(a,b){return a.tier-b.tier||b.s-a.s||b.date.localeCompare(a.date)||a.id.localeCompare(b.id)}
// Retrospective pairwise concordance on reviewed editorial episodes only.
function concordance(talks,logs){
 const used=talks.filter(t=>!t.local&&logs[t.id]?.mins>0),positive=used.filter(t=>logs[t.id].good),negative=used.filter(t=>!logs[t.id].good),pairs=positive.length*negative.length;
 const methods={...Object.fromEntries(Object.entries(presets).map(([p,w])=>[p,t=>score(t.r[1],w)])),'最新优先':t=>day(t.date)};
 const rows=Object.entries(methods).map(([name,f])=>{
   let wins=0,ties=0;
   for(let a of positive)for(let b of negative){
    const diff=f(a)-f(b);
    if(Math.abs(diff)<1e-9)ties++;else if(diff>0)wins++
   }
   return {name,wins,ties,ratio:pairs?(wins+ties/2)/pairs:null}
 });
 return {n:used.length,positive:positive.length,negative:negative.length,pairs,rows}
}
function series(group){
 return group.map(x=>{
   let years={};
   for(const t of x.xs){
    let k=t.date.slice(0,4);
    if(!years[k])years[k]={n:0,total:0};
    let y=years[k];y.n++;y.total+=t.s;y.avg=y.total/y.n
   }
   let values=Object.values(years);
   return {...x,years,count:values.length,average:mean(values.map(y=>y.avg))}
 }).filter(x=>x.count>=2).sort((a,b)=>b.count-a.count||b.average-a.average||b.n-a.n||a.id.localeCompare(b.id))
}
return {presets,rules,day,sum,score,build,norm,linkKey,concordance,series}
})();
if(typeof module!=='undefined')module.exports=VB;

