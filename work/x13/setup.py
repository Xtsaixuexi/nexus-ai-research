from pathlib import Path
import shutil
w=Path('work/x13')
def get(f):return (Path('work/x12')/f).read_text(encoding='utf-8-sig')
def put(f,t):(w/f).write_text(t,encoding='utf8')
s=get('make.py').replace('work/x12','work/x13').replace('outputs/观点帖工作室','work/x13/release/观点帖工作室')
s=s.replace("out.mkdir(exist_ok=True)","out.mkdir(exist_ok=True,parents=True)").replace("sources[n]['script']=r['script']","""sources[n]['script']=r['script']
 dt=r['sources'][0]['date'].split('-')
 sources[n]['date']=dt[0]+'年'+(str(int(dt[1]))+'月'+str(int(dt[2]))+'日' if len(dt)==3 else '')
 sources[n]['kind']=r['sources'][0]['kind']""").replace("text('draw.js')+","text('draw.js')+chr(10)+text('x.js')+chr(10)+")
put('make.py',s)
put('draw.js',get('draw.js').replace('function render(){','function oldRender(){').replace("FONT='","FONT='Arial,"))
s=get('index.html').replace('观点帖工作室 · 再想一步','X 风格排版 · 观点帖工作室').replace('<div class="left"><div class="toolrow">','''<div class="left">
<div id="layouts"><button data-viewmode="post">帖子详情</button><button data-viewmode="line">时间线</button><button data-viewmode="share">X 分享图</button><button data-viewmode="old">旧版海报</button></div>
<div class="toolrow">''').replace('>纯帖</button>','>贴合内容</button>').replace('显示底部图标','显示操作栏').replace('placeholder="@账号（选填）"','placeholder="@账号（选填）"').replace('<label class="lab" for="body">','''<details id="meta"><summary>账号、时间和顶部导航</summary>
<div class="opts"><label><input id="sample" type="checkbox">空账号时预览 @your_handle</label>
<label><input id="nav" type="checkbox">详情页顶部导航</label><label><input id="follow" type="checkbox">显示关注按钮</label></div>
<div class="datetime"><label><input id="date" type="checkbox">显示时间</label><input type="datetime-local" id="when" aria-label="显示时间"><button class="ac" id="now">此刻</button></div>
<p>默认用打开页面的本机时间。示例账号仅用于预览，导出时会自动隐藏。填入自己的账号即可保留。</p></details>
<label class="lab" for="body">''').replace('<div class="stage">','<div id="layouthelp"></div><div class="stage">')
put('index.html',s)
s=get('style.css')+"""
#layouts{display:flex;gap:0;justify-content:space-between;margin:-4px -3px 14px;border-bottom:1px solid #e7eaed}
#layouts button{flex:1;color:#536471;position:relative;padding:8px 0 12px;font-weight:600;font-size:14px}
#layouts button:hover{background:#f5f8fa}
#layouts .active{color:#0f1419}
#layouts .active:after{content:'';position:absolute;bottom:0;background:#1d9bf0;height:4px;border-radius:5px;left:20%;right:20%}
#layouthelp{font-size:12px;color:#536471;text-align:center;margin-top:8px}#layouthelp:empty{display:none}
#meta{padding-top:9px;border:none;margin-top:1px;color:#536471;font-size:12px}
.opts,.datetime{display:flex;gap:12px;flex-wrap:wrap;margin:8px 0;align-items:center}
#meta input[type=checkbox]{accent-color:#1d9bf0;vertical-align:-2px;margin:0 5px 0 0}
#when{background:#f7f9f9;border:1px solid #eff3f4;border-radius:7px;padding:6px;font:13px Arial}
#meta p{line-height:1.6}
.themes button{outline:1px solid #cfd9de}
.themes button.active{outline-color:#1d9bf0}
.stage{background:#eaf0f5;padding:10px 0;min-height:235px}
.stage canvas{width:100%;height:auto;object-fit:contain;max-height:clamp(380px,calc(100vh - 375px),700px);box-shadow:none}
@media(max-width:760px){.stage canvas{max-height:55vh}#layouts button{font-size:13px}.stage{padding:5px 0}.seg button{font-size:12px}#layouts{margin-bottom:10px}}
"""
put('style.css',s)
s=get('ui.js').replace("let pref={name:", """const localTime=()=>{let d=new Date();return new Date(+d-d.getTimezoneOffset()*60000).toISOString().slice(0,16)};
const START=localTime();
let pref={layout:'post',shade:0,sample:true,date:true,follow:false,nav:true,when:'',name:""").replace("native:false},drafts={},id='29'","native:true},drafts={},id='29-2'").replace("storage='postStudio.v12.2'","storage='postStudio.v13.1'").replace("if(d){Object.assign(pref,d.pref);drafts=d.drafts||{};id=d.id||id}","""if(d){Object.assign(pref,d.pref);drafts=d.drafts||{};id=d.id||id}else{let old=JSON.parse(localStorage.getItem('postStudio.v12.2'));if(old){for(let key of ['name','handle','avatar','bar','theme'])if(key in old.pref)pref[key]=old.pref[key];drafts=old.drafts||{};id=old.id||id}}""")
s=s.replace("文字过长，请换成纯帖或分成两篇。","文字过长，请选择贴合内容或分成两篇。").replace("对话，每行一句，首句在右","对话，每行一句")
s=s.replace("else if(!p.body.trim())", """else if(pref.layout!=='old'&&p.mode===2&&p.ref==='29'&&!pic(PHOTOS['29']))warn='正在载入引用图片。';
 else if(!p.body.trim())""")
s=s.replace("Array.from($('themes').children).forEach((el,i)=>el.classList.toggle('active',i==pref.theme))","""syncLayout();
 Array.from($('themes').children).forEach((el,i)=>el.classList.toggle('active',i==(pref.layout==='old'?pref.theme:pref.shade)))""")
s=s[:s.index("$('themes').innerHTML=")]+"""
function style(p){Object.assign(pref,p);preview();save()}
function syncLayout(){
 let old=pref.layout==='old',t=$('themes'),p=current();
 $('meta').hidden=old;
 if(t.dataset.old!==String(old)){
 t.dataset.old=String(old);
 t.innerHTML=(old?['雾蓝','深夜','暖纸','松绿']:['纯白','纯黑','深蓝']).map((s,i)=>'<button aria-label="'+s+'" title="'+s+'" style="background:'+(old?colors[i][1]:xp[i][0])+'"></button>').join('');
 Array.from(t.children).forEach((el,i)=>el.onclick=()=>style(old?{theme:i}:{shade:i}))}
 for(let el of document.querySelectorAll('[data-viewmode]'))el.classList.toggle('active',el.dataset.viewmode===pref.layout);
 for(let k of ['sample','nav','follow','date'])$(k).checked=pref[k];
 if(document.activeElement!==$('when'))$('when').value=pref.when||START;
 $('layouthelp').textContent=old?'':p.mode===3?'串帖使用时间线布局':!pref.handle.trim()&&pref.sample?'示例账号仅供预览，导出不带占位符':'';
 $('sample').disabled=!!pref.handle.trim();$('follow').disabled=$('nav').disabled=pref.layout!=='post'||p.mode===3
}
for(let k of ['sample','nav','follow','date'])$(k).onchange=e=>style({[k]:e.target.checked})
$('when').onchange=e=>style({when:e.target.value,date:!!e.target.value})
$('now').onclick=()=>style({when:localTime(),date:true})
for(let el of document.querySelectorAll('[data-viewmode]'))el.onclick=()=>style({layout:el.dataset.viewmode,native:el.dataset.viewmode!=='old'})
"""+s[s.index("$('native').onclick="):]
s=s.replace("C.toBlob(b=>download(b,name))","""let keep=pref.sample;try{pref.sample=false;render();C.toBlob(b=>download(b,name))}finally{pref.sample=keep;preview()}""")
put('ui.js',s)
put('end.js',get('end.js'))
s=get('qa.cjs').replace('work/x12','work/x13').replace('outputs/观点帖工作室','work/x13/release/观点帖工作室').replace("url+'#29'","url+'#29-2'").replace("await p.screenshot({path:'work/x13/proof.png'});","""await p.waitForFunction(()=>!$('download').disabled);
 await p.screenshot({path:'work/x13/proof.png'});
 for(let l of ['post','line','share']){
 await p.evaluate(l=>style({layout:l,shade:l==='line'?1:0}),l);
 await p.locator('#art').screenshot({path:'work/x13/'+l+'.png'});
 }
 await p.evaluate(()=>style({layout:'post',shade:0}));""")
put('qa.cjs',s)

