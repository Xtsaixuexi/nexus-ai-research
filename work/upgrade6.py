from pathlib import Path
import sys
p=Path('work/v6/radar')
def edit(file,*args):
 f=p/file
 s=f.read_text(encoding='utf-8-sig')
 for a,b in args:
    if a not in s:raise ValueError(file+' '+a)
    s=s.replace(a,b,1)
 f.write_text(s,encoding='utf8')
edit('valueboard.py',("return dict(**v,names=","return dict(**v,history=load('history.json'),programs=d.get('programs',dict(rows=[],stats=[])),names="),("read('valueboard.css')","read('valueboard.css')+'\\n'+read('history.css')"),("read('value_actions.js')","read('history.js')+'\\n'+read('value_actions.js')"))
edit('value_logic.js',("(!days||day(data.asof)-day(e.date)<days)","(days>1900?e.date.slice(0,4)===String(days):!days||day(data.asof)-day(e.date)<days)"),
("return {presets,rules,day,sum,score,build,norm,linkKey,concordance}", """function series(group){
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
return {presets,rules,day,sum,score,build,norm,linkKey,concordance,series}"""))
edit('value_main.js',("modes={guests:","modes={annual:'跨年比较',video:'视频库',guests:"),("mode='guests',sel","mode=location.hash==='#video'?'video':location.hash==='#library'?'library':'annual',sel"),("k===mode||k==='guests'&&mode==='hosts'","k===mode||k==='guests'&&mode==='hosts'||k==='feed'&&mode==='library'"),
("isBoard()&&days?'近 '+days+' 天':'全部年份'","isBoard()?yearName():'全部年份'"),
("n===days?'on':'')).join('');","n===days?'on':'')).join('')+sw6('period','按年筛选',[['','选年份'],...yearList.map(k=>[k,k+' 年'])],days>1900?days:'');if(days>1900)$('period').lastChild.classList.add('active6');"),
(" let a=[],done=cache.reading"," if(['video','annual','library'].includes(mode))return banner6();\n let a=[],done=cache.reading"),
("李沐个人访谈收录于 2025 年 5 月。","李沐个人访谈的原视频发布于 2024 年 10 月。"),
("t.show,t.topic,t.what","t.show,t.date,t.topic,t.what"),
("yann:'LeCun 杨立昆'","yann:'LeCun 杨立昆 Meta',feifei:'李飞飞',jensen:'黄仁勋 NVIDIA',dario:'Anthropic',ilya:'OpenAI SSI',kp:'卡帕西 Andrej Karpathy',demis:'Google DeepMind',samalt:'奥特曼 OpenAI',tao:'陶哲轩',sutton:'萨顿'"),
("${ext(t.url,'打开原始材料')}${ext(t.alt,'第二入口')}","${player(t)}${t.videos?.length?(!/youtube\\.com|youtu\\.be|bilibili\\.com/.test(t.url)?ext(t.url,'节目原文'):t.id==='neel'?ext(t.alt,'另一期回顾'):t.alt&&!/youtube\\.com|youtu\\.be|bilibili\\.com/.test(t.alt)?ext(t.alt,'补充材料'):''):ext(t.url,'打开原始材料')+ext(t.alt,'第二入口')}"),
(" if(db.logs[t.id])h+=logCard(t);"," if(t.id==='li'||t.id==='tw1')h+=extra6({id:'tw1'});\n if(db.logs[t.id])h+=logCard(t);"),
("${ext(t.url,'原文')}${btn((topic?","${player(t,true)||ext(t.url,'原文')}${btn((topic?"))
edit('value_app.js',("function content(){if(mode==='feed')feed();","function content(){if(mode==='annual')annual6();else if(mode==='video')media6();else if(mode==='library')library6();else if(mode==='feed')feed();"),
("let left=`<div class=\"paneTop\"><div class=\"row bar\">${Object.entries(tabs)","let left=`<div class=\"paneTop\"><div class=\"row\">${btn('查看历年播客目录 · '+D.programs.rows.length+' 条 →','mode','library','text')}</div><div class=\"row bar gap\">${Object.entries(tabs)"),
("每期一个主方向","跨年比较页按覆盖年份数优先，再按各年均分的等权平均排序，至少两个自然年才列出。分数基于当前回顾，不代表当年已知信息。每期一个主方向"))
edit('value_actions.js',("function newTalk(index,edit){","function newTalk(index,edit,program=null){"),("let c=index!==''&&!edit?D.casts[+index]:{},","let c=program||(index!==''&&!edit?D.casts[+index]:{}),"),
("if(days&&VB.day(stamp)-VB.day(t.date)>=days)days=0","if(days>1900?t.date.slice(0,4)!==String(days):days&&VB.day(stamp)-VB.day(t.date)>=days)days=0"),("function csv(){","function csv(){\n if(['annual','video','library'].includes(mode))return export6();"),
("function clear(){query=", "function clear(){reset6();query="),
(" switch(a){",""" if($('pop').open&&['goto','pin','allgoto'].includes(a))$('pop').close();
 switch(a){
 case 'track':track=id;sel='';break;
 case 'allgoto':days=0;goto(id);break;
 case 'more6':size6+=30;content();return;
 case 'path':return viewPath(+id);
 case 'videojump':return openPop('播放与定位',episodes6(ep(id)));
 case 'muvid':return openPop('李沐 · 专访与演讲',episodes6(ep('li'))+extra6({id:'tw1'})+'<p>演讲仅作补充。没有把提及李沐的节目计作他本人受访。</p>');
 case 'vperson':clear();mode='video';query=id;$('query').value=query;break;
 case 'program':{let [date,source,title,url]=D.programs.rows[+id];return newTalk('',false,{date,source,title,url})}
"""),("case 'mode':clear();mode=id;","case 'mode':clear();mode=id;if(['annual','video','library'].includes(mode))history.replaceState(null,'','#'+mode);else if(location.hash)history.replaceState(null,'',location.href.split('#')[0]);"),
("query=ev.target.value.trim();sel=''","query=ev.target.value.trim();size6=30;sel=''"))
edit('interviews.js',("['all','全部年份']","['all','全部年份'],...['2026','2025','2024','2023','2022'].map(y=>[y,y])"),("t.date>=after&&(!bundle","t.date>=after&&(range.length!==4||t.date.startsWith(range))&&(!bundle"),("'2024 至 2026 年'","range.length===4?range+' 年':'2022 至 2026 年'"),("link(t.alt,source(t.alt,true))","link(t.alt,t.id==='neel'?'回顾节目':source(t.alt,true))"))
edit('studio.js',("人物 · 单期对话 · 技术观点","跨年比较 · 视频库 · 技术观点"))
edit('catalog.py',("    start=len(rows)\n",""),("    file=Path(__file__).resolve().parent/'catalog.json'","    file=Path(__file__).resolve().parent/'catalog.json'"))
sys.path.insert(0,str(p))
import interviews,refresh as r,valueboard as v
interviews.export()
d=r.prior(r.OUT);r.OUT.write_text(r.render(d),encoding='utf8');v.write(d)
print('programs',len(d['programs']['rows']))

