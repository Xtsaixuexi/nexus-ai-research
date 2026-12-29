function library(){
 let q=$('search').value.trim().toLowerCase();
 const cs=['全部','我的草稿','AI 与工作','研究','钱与生意','生活','同题七写'];
 $('filters').innerHTML=cs.map(s=>'<button class="'+(cat===s?'active':'')+'">'+s+'</button>').join('');
 for(let b of $('filters').children)b.onclick=()=>{cat=b.textContent;library()};
 const list=(cat==='我的草稿'?Object.keys(drafts).reverse():cat==='同题七写'?alternates:ids).filter(k=>{
 let p=drafts[k]||POSTS[k],s=SRC[p.ref];return (['我的草稿','全部','同题七写'].includes(cat)||p.cat===cat)&&[p.n,p.title,p.body,p.extra,p.cat,s.cn,s.person,s.zh].join(' ').toLowerCase().includes(q)});
 $('library').innerHTML=list.map(k=>{let p=drafts[k]||POSTS[k];return '<button class="item" data-k="'+k+'"><span>'+(p.n||'自己写')+'　'+modes[p.mode]+'　'+(p.n?esc(SRC[p.ref].cn):'')+(drafts[k]?'　· 已改':'')+'</span><strong>'+esc(p.title)+'</strong><p>'+esc(p.body.slice(0,124))+(p.body.length>124?'…':'')+'</p></button>'}).join('')||'<p>'+(cat==='我的草稿'&&!q?'改写或新建的帖子会留在这里。':'没有匹配项，换个词试试。')+'</p>';
 for(let b of $('library').querySelectorAll('button'))b.onclick=()=>go(b.dataset.k)
}
$('search').oninput=library;
$('examples').innerHTML=REFS.map(([author,date,title,desc,tpl,url,read,ref,follow],i)=>'<article><small>'+author+'　·　'+date+'</small><h2>'+title+'</h2><p>'+desc+'</p><pre>'+esc(tpl)+'</pre><a href="'+url+'">X 原帖 ↗</a>'+(follow?'<a href="'+follow+'">作者补充 ↗</a>':'')+'<a href="'+read+'">转引与讨论 ↗</a><div class="tools"><button class="b" data-tpl="'+i+'">复制写法</button><button data-ref="'+ref+'">读一条中文示例 →</button></div></article>').join('');
for(let a of document.querySelectorAll('a')){a.target='_blank';a.rel='noopener'}
for(let a of document.querySelectorAll('[data-ref]'))a.onclick=()=>go(a.dataset.ref);
for(let a of document.querySelectorAll('[data-tpl]'))a.onclick=()=>copyText(REFS[+a.dataset.tpl][4]);
function activate(){let k=location.hash.slice(1);show(k in POSTS&&keys.includes(k)||Object.hasOwn(drafts,k)?k:id);page('edit')}
window.onhashchange=activate;activate()
