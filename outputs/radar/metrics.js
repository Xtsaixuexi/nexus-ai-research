function* perms(a){
 if(!a.length){yield [];return}
 for(let i=0;i<a.length;i++)for(const p of perms(a.filter((_,j)=>i!==j)))yield [a[i],...p]
}
function pairTest(a,shared,sortFirst){
 const A=x=>x.sort((p,q)=>p-q),B=x=>x,store=a.slice(),goal=a.slice().sort((p,q)=>p-q)
 const input=()=>shared?store:a.slice()
 if(sortFirst)A(input())
 const received=input(),before=received.join(' '),got=B(received).slice()
 if(!sortFirst)A(input())
 return [a.join(' '),before,got.join(' '),Number(got.every((v,i)=>v===goal[i]))]
}

const lag=(r,k)=>(Date.parse(r.released)-Date.parse(r[k]))/36e5
const bState=(r,h)=>lag(r,'merged')>=h?2:lag(r,'opened')>=h?1:0

function verdict(z,r,now=Date.now()){
 const wait=message=>({message}),finish=y=>({y,score:(z.pc/100-y)**2,message:y?'如期合并':'未按期合并'})
 if(!r||r.url!==z.url||!r.checked||r.state==='unknown')return wait('缺少核验')
 const checked=Date.parse(r.checked),merged=Date.parse(r.merged)
 if(!(checked>=z.at&&checked<=now))return wait(now>=z.end?'到期，等更新':'待观察')
 if(r.state==='merged'){
  if(!(merged<=checked))return wait('合并时间待核')
  if(merged<=z.at)return wait('记录晚于合并，剔除')
  return finish(Number(merged<=z.end))
 }
 if(checked>=z.end&&['open','closed'].includes(r.state)&&!r.merged)return finish(0)
 return wait(now>=z.end?'到期，等更新':'待观察')
}

if(typeof module!=='undefined'&&module.exports)module.exports={verdict,perms,pairTest,lag,bState}
