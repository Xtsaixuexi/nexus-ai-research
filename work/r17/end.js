function apply(i){
 tab=i;$('#search').value=''
 if(tab===8){history.replaceState(null,'','#quotes');refs();return}
 tabs();list();show(filtered[0])
 $('#list').scrollTop=0;$('#list').scrollLeft=0
}
document.addEventListener('click',e=>{
 let b=e.target.closest('button');if(!b)return;let d=b.dataset
 if('tab'in d)apply(+d.tab)
 if('no'in d)show(A.find(x=>x.no===d.no))
 if('alt'in d)show(cur,!variant)
 if('clear'in d)apply(1)
 if('skip'in d){if(filtered.length)show(filtered[(filtered.indexOf(cur)+Number(d.skip)+filtered.length)%filtered.length]);else apply(1)}
 if('page'in d){page=+d.page;drawCover()}
 if('theme'in d){style=+d.theme;useMyStyle=true;drawCover()}
 if('copy'in d)copy(d.copy==='post'?post():d.copy==='voice'?cur.voice.join('\n\n'):cur.alt)
 if('riff'in d)copy(Q[+d.riff].riff)
 if('hide'in d){let s=$('#short strong');s.hidden=!s.hidden;$('.turn').hidden=s.hidden;b.textContent=s.hidden?'揭开结尾':'先藏住结尾';page=s.hidden?1:0;drawCover()}
 if(b.id==='png')png(page)
 if(b.id==='both'){png(1);png(2);flash('若浏览器只保存了一张，可切到另一页单独保存')}
})
$('#search').oninput=()=>{if($('#search').value.trim()&&tab===0)tab=1;tabs();list();if(filtered.length)show(filtered[0]);else{$('#main').innerHTML='<h2>这组里没有匹配的段子</h2><p class="muted">试试上方的「全部」，或换一个词。</p>'}$('.right').hidden=!filtered.length}
$('#name').oninput=drawCover
function route(){
 if(location.hash==='#quotes'){refs();return}
 let [key,alt]=location.hash.slice(1).split('-'),v=A.find(x=>x.no===key)||A[4]
 tab=alt==='alt'&&v.remix?2:key?1:0;show(v,alt==='alt',false)
}
if(portable)$('.back').hidden=true
window.onhashchange=route;route()
window.addEventListener('resize',()=>{if(tab!==8)list(true)})
</script></html>
