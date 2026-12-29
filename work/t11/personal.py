from assemble import *
p=w/'main.js';s=p.read_text(encoding='utf-8-sig')
s=s.replace("function studio(){","""const drafts={};function studio(){""")
s=s.replace('<button id="timer">只计时配字幕</button>','<button id="timer">只计时配字幕</button><button id="rewrite">改成我的话</button>')
s=s.replace('<div id="live" hidden>',"""<div id="editor" class="box" hidden><h3>我的提词稿</h3><small>每行一屏，换行切分，建议一屏不超过 24 字。只改提词和新录字幕，原试音与原稿保留。</small>
<textarea id="custom" aria-label="我的提词稿" style="width:100%;font:16px/1.8 'Microsoft YaHei';padding:8px;height:220px;border:1px solid var(--line);margin:10px 0"></textarea>
<div class="row"><button class="primary" id="apply">应用提词</button><button id="original">恢复原稿</button><button id="textfile">下载稿件</button><button id="closeEd">收起</button></div><p id="editlog" class="muted"></p></div>
<div id="live" hidden>""")
s=s.replace(" function display(i){", """ const original=r.cues.map(x=>x[2]),lines=()=>drafts[current]||original;
 function resetMode(){audio.pause();audio.currentTime=0;display(0);$('rewrite').textContent=drafts[current]?'编辑我的稿子':'改成我的话';$('mode').textContent=drafts[current]?'我的提词稿':'试音跟读';$('hint').textContent=drafts[current]?'录音将使用你的提词稿。试音和参考 SRT 仍是原稿，个人改稿只在本次打开时保留。':''}
 $('rewrite').onclick=()=>{audio.pause();$('editor').hidden=false;$('custom').value=lines().map(t=>t.replace(/\\n/g,'')).join('\\n');$('editor').scrollIntoView({block:'center'})}
 $('closeEd').onclick=()=>$('editor').hidden=true;
 $('apply').onclick=()=>{let z=$('custom').value.split(/\\r?\\n/).map(t=>t.trim()).filter(Boolean);if(!z.length||z.some(t=>t.length>38)||z.length>100){$('editlog').textContent='每屏最多 38 字，最多 100 屏。请用换行分开长句。';return}
 drafts[current]=z.map(t=>{if(t.length<=14)return t;let h=Math.round(t.length/2),cut=h;for(let i=0;i<5;i++){let p=[h-i,h+i].find(x=>'，。！？、'.includes(t[x-1]));if(p){cut=p;break}}return t.slice(0,cut)+'\\n'+t.slice(cut)});$('editor').hidden=true;resetMode();$('stage').scrollIntoView({block:'center'})}
 $('original').onclick=()=>{delete drafts[current];$('editor').hidden=true;resetMode()}
 $('textfile').onclick=()=>{const a=document.createElement('a');a.download=r.num+'-我的提词稿.txt';a.href=URL.createObjectURL(new Blob(['\\uFEFF',$('custom').value],{type:'text/plain;charset=utf-8'}));a.click();setTimeout(()=>URL.revokeObjectURL(a.href),5000)}
 function display(i,ls=lines()){""")
s=s.replace("(i+1)+' / '+r.cues.length;$('tele').textContent=r.cues[i][2];$('up').textContent=r.cues[i+1]?.[2].replace","(i+1)+' / '+ls.length;$('tele').textContent=ls[i];$('up').textContent=ls[i+1]?.replace").replace("i+1===r.cues.length?","i+1===ls.length?")
s=s.replace("display(0);audio.ontimeupdate=()=>{if(R.running())return","resetMode();audio.onplay=()=>{$('mode').textContent='试音跟读 · 原稿'};audio.ontimeupdate=()=>{if(R.running()||(audio.paused&&drafts[current]))return").replace("display(i<0?r.cues.length-1:i)","display(i<0?r.cues.length-1:i,original)")
s=s.replace('u.count} / ${r.cues.length}', 'u.count} / ${u.total}').replace('r.cues.length} 屏','u.total} 屏').replace('recordings.unshift({...x,take,','recordings.unshift({...x,total:lines().length,take,').replace('lines:r.cues.map(c=>c[2])','lines:lines()').replace("async function begin(mic){","async function begin(mic){$('editor').hidden=true;")
s=s.replace("if(R.running()){location.hash=activeHash;return}","if(R.running()){if(location.hash!==activeHash)location.hash=activeHash;return}")
s=s.replace("if($('sample'))$('sample').pause();","document.querySelectorAll('audio').forEach(a=>a.pause());")
s=s.replace("if(R.running()||recordings.length)","if(R.running()||recordings.length||Object.keys(drafts).length)")
s=s.replace("if(!R.running()&&$('sample')", "if(!R.running()&&$('sample')")
wt(p,s)
p=w/'check.cjs';s=p.read_text(encoding='utf-8-sig')
s=s.replace("await p.locator('#mic').click();", """await p.locator('#rewrite').click();await p.locator('#custom').fill('自己改的开头。\\\\n自己改的结尾。'.replace('\\\\\\\\n','\\\\n'));await p.locator('#apply').click();assert((await p.locator('#tele').innerText()).includes('自己改的'));
await p.locator('#mic').click();""")
s=s.replace("assert(wav[1]>10000)","assert(wav[1]>10000);assert((await p.locator('#takes a[download$=srt]').first().evaluate(async a=>(await fetch(a.href)).text())).includes('自己改的结尾'))")
wt(p,s)
