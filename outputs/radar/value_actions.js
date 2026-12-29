function newTalk(index,edit,program=null){
 let c=program||(index!==''&&!edit?D.casts[+index]:{}),old=edit?db.more.find(x=>x.id===index):null,r=old||{},a=r.r||[];
 const input=(k,s,val='',typ='text',optional=false)=>`<label>${s}<input name="${k}" type="${typ}" ${typ==='date'?'max="'+stamp+'"':''} value="${e(val)}" maxlength="1400" ${optional?'':'required'}></label>`;
 const area=(k,s,v)=>`<label>${s}<textarea name="${k}" maxlength="1500" required>${e(v)}</textarea></label>`;
 modalForm(edit?'编辑自录对话':'核对一场新对话',`<p>只纳入原始节目，先排除剪辑和重复发布。人物请沿用榜上全名，多人用顿号分隔。自录只在此浏览器生效。</p>
 <div class="formgrid">${input('date','原节目日期',r.date||c.date||stamp,'date')}${input('show','节目名',r.show||c.source?.split(' · ')[0])}
 ${input('hosts','主持 / 采访（未署名可留空）',r.hosts?.join('、'),'text',true)}${input('guests','嘉宾',r.guests?.join('、'))}</div>
 ${input('url','原始材料 https 链接',r.url||c.url,'url')}${input('q','本期核心问题',r.q||c.title)}
 ${input('cue','核对位置，填章节、时间戳或原文关键词',r.cue)}
 <label>主方向<select required name="idea"><option value="">请选择</option>${Object.entries(D.ideas).map(([k,v])=>`<option value="${k}" ${a[0]===k?'selected':''}>${e(v[0])}</option>`).join('')}</select></label>
 ${area('what','谁提出了什么，是否有赞助或同团队关系',r.what)}${input('claim','提炼一个技术观点',a[2])}${input('ask','接下来可以怎样检验',r.ask)}
 ${VB.rules.map(([s,...vs],i)=>`<label>${s}<select required name="s${i}"><option value="">请选择分值</option>${vs.map((v,j)=>`<option value="${j}" ${a[1]?.[i]===String(j)?'selected':''}>${j}　${v}</option>`).join('')}</select></label>`).join('')}
 ${area('why','评分理由和证据局限',a[3])}
 <label><input type="checkbox" required name="confirm"> 已核对原始材料、角色和发布日期，排除了同一期的其他入口</label>`,'保存并重算',v=>{
 const split=s=>[...new Set(s.split(/[、,，;；]/).map(v=>v.trim()).filter(Boolean))];
 const t={id:old?.id||'u'+Date.now().toString(36)+Math.random().toString(36).slice(2,7),date:v.date,show:v.show.trim(),hosts:split(v.hosts),guests:split(v.guests),q:v.q.trim(),url:v.url.trim(),cue:v.cue,what:v.what,ask:v.ask,r:[v.idea,VB.rules.map((_,i)=>v['s'+i]).join(''),v.claim,v.why]};
 if(t.guests.some(g=>t.hosts.some(h=>VB.norm(h)===VB.norm(g))))throw Error('同一人不能同时列为主持和嘉宾。');
 if(cache.talks.some(z=>z.id!==t.id&&([z.url,z.alt].filter(Boolean).some(u=>VB.linkKey(u)===VB.linkKey(t.url))||VB.norm(z.show)===VB.norm(t.show)&&Math.abs(VB.day(z.date)-VB.day(t.date))<=2&&z.guests.some(k=>t.guests.some(n=>VB.norm(n)===VB.norm(cache.names[k]))))))throw Error('相同链接或同一节目相邻日期的同一嘉宾已入榜，请检查原记录。');
 db=validate({...db,more:[...db.more.filter(y=>y.id!==t.id),t]});save();clear();mode='talks';sel=t.id;if(days>1900?t.date.slice(0,4)!==String(days):days&&VB.day(stamp)-VB.day(t.date)>=days)days=0;toast('自录对话已加入本地榜单')
 })
}
function dl(name,body,mime){
 let a=document.createElement('a'),u=URL.createObjectURL(new Blob([body],{type:mime}));a.href=u;a.download=name;document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(u),2000)
}
function csv(){
 if(['annual','video','library'].includes(mode))return export6();
 let data=mode==='feed'?[['线索类型','日期或观察时间','来源','标题','链接','关联链接','说明'],...rows.map(x=>[tabs[tab],x.at||x.date,x.source,x.title,x.url,x.ref||x.alt,x.hint||x.type||x.summary])]:
 [['榜单','基准日','天数','目标','权重','分组','组内名次','名称','得分','期数','已复盘','有用','投入分钟','每小时有用期数','原始材料','主方向','五项分值','提炼观点','理由','节目日期'],...rows.map(x=>{
 let k=x.group||mode,t=x.xs?.[0]||x;
 return [k==='hosts'?'主持 / 采访':modes[k],stamp,mode==='mine'?'全部':days||'全部',profile,w.join('/'),section(k,x.tier),x.rank,x.title,num(x.s),x.n,x.log.done,x.log.useful,x.log.mins,x.log.done?num(x.log.yield):'',(x.xs||[x]).map(t=>t.url).join(' '),D.ideas[t.topicID][0],x.r?x.r[1].split('').join('/'):'',x.r?.[2],x.r?.[3],t.date]
 })];
 const safe=v=>{let s=String(v??'');return '"'+(/^\s*[=+\-@]/.test(s)?"'":'')+s.replaceAll('"','""')+'"'};
 dl('AI交流-'+(modes[mode]||'主持采访')+'-'+stamp+'.csv','\ufeff'+data.map(row=>row.map(safe).join(',')).join('\r\n'),'text/csv;charset=utf-8')
}
function backup(){
 openPop('本地数据',`<p>关注、复盘和自录仅存在本浏览器。换电脑、移动文件或清浏览器数据前，请先导出。权重与候选列表不写入备份。</p>${triplet([[db.pins.length,'关注'],[Object.keys(db.logs).length,'阅读复盘'],[db.more.length,'自录对话']])}${btn('导出 JSON 备份','json','','main')}<div class="box"><b>从备份恢复</b><p>将按 ID 合并，重复的复盘和自录采用导入版本，关注项取并集。只导入可信文件。</p><input type="file" class="stretch" id="file" accept=".json"><div class="gap">${btn('合并备份','import')}</div><p id="error" class="error"></p></div>`)
}
async function restore(){
 try{let f=$('file').files[0];if(!f||f.size>5000000)throw Error('请选择 5 MB 以内的备份');let z=validate(JSON.parse(await f.text()));
 let temp=validate({version:1,pins:[...new Set([...db.pins,...z.pins])],more:[...new Map([...db.more,...z.more].map(x=>[x.id,x])).values()],logs:{...db.logs,...z.logs}});
 if(VB.build(D,temp.more,0,w).talks.length!==D.entries.length+temp.more.length)throw Error('备份里有重复链接或晚于快照的节目。请检查后再合并。');
 db=temp;save();$('pop').close();paint();toast('已合并备份')
 }catch(err){$('error').textContent=err.message}
}
function clear(){reset6();query='';$('query').value='';filter='全部';sel=''}
function goto(k){
 let [m,...rest]=k.split(':'),id=rest.join(':');clear();mode=m;
 if(!out[m].some(x=>x.id===id)){days=0;toast('当前窗口没有该项，已切换全部年份。')}
 sel=id
}
document.addEventListener('click',ev=>{
 let b=ev.target.closest('button[data-act]');if(!b)return;
 let {act:a,id=''}=b.dataset,detailScroll=$('detail')?.scrollTop||0;
 if($('pop').open&&['goto','pin','allgoto'].includes(a))$('pop').close();
 switch(a){
 case 'track':track=id;sel='';break;
 case 'allgoto':days=0;goto(id);break;
 case 'more6':size6+=30;content();return;
 case 'path':return viewPath(+id);
 case 'videojump':return openPop('播放与定位',episodes6(ep(id)));
 case 'muvid':return openPop('李沐 · 专访与演讲',episodes6(ep('li'))+extra6({id:'tw1'})+'<p>演讲仅作补充。没有把提及李沐的节目计作他本人受访。</p>');
 case 'vperson':clear();mode='video';query=id;$('query').value=query;break;
 case 'program':{let [date,source,title,url]=D.programs.rows[+id];return newTalk('',false,{date,source,title,url})}

 case 'close':return $('pop').close();
 case 'rules':return rules();
 case 'export':return csv();
 case 'log':return record(id);
 case 'new':return newTalk(id,false);
 case 'edit':return newTalk(id,true);
 case 'backup':return backup();
 case 'json':return dl('Nexus-交流备份-'+stamp+'.json',JSON.stringify(db,null,2),'application/json');
 case 'import':return restore();
 case 'up':return $('list').scrollIntoView();
 case 'mode':clear();mode=id;if(['annual','video','library'].includes(mode))history.replaceState(null,'','#'+mode);else if(location.hash)history.replaceState(null,'',location.href.split('#')[0]);tab='casts';showLogs=0;break;
 case 'mine':clear();showLogs=+id;break;
 case 'days':days=+id;sel='';break;
 case 'select':sel=id;break;
 case 'goto':goto(id);break;
 case 'profile':profile=id;w=VB.presets[id];break;
 case 'clear':clear();break;
 case 'pin':db.pins=db.pins.includes(id)?db.pins.filter(k=>k!==id):[...db.pins,id];save();break;
 case 'tab':clear();tab=id;break;
 case 'signal':clear();mode='feed';tab='signals';filter=id;break;
 case 'findshow':clear();mode='talks';query=id;$('query').value=query;break;
 default:return
 }
 paint();
 if(['select','goto','allgoto'].includes(a)){
 if(matchMedia('(max-width:880px)').matches)$('detail').scrollIntoView();
 else if(a!=='select')$('main').scrollIntoView({block:'start'})
 }else if(a==='pin')$('detail').scrollTop=detailScroll;
 else if(['signal','findshow','profile'].includes(a))$('controls').scrollIntoView()
});
$('preset').onchange=ev=>{profile=ev.target.value;w=VB.presets[profile];sel='';paint()};
$('query').oninput=ev=>{query=ev.target.value.trim();size6=30;sel='';content()};
document.addEventListener('change',ev=>{if(ev.target.id==='filter'){filter=ev.target.value;sel='';content()}});
paint()

