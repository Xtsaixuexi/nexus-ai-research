from pathlib import Path
import sys,json,re
p=Path('work/v6/radar')
def edit(file,*args):
 f=p/file
 s=f.read_text(encoding='utf-8-sig')
 for a,b in args:
    assert a in s,(file,a)
    s=s.replace(a,b,1)
 f.write_text(s,encoding='utf8')
f=p/'interviews.json'
d=json.loads(f.read_text(encoding='utf8'))
o=json.loads(Path('work/oembed6.json').read_text(encoding='utf8'))
for t in d['entries']:
 for v in t['videos']:
    if t['id'] in ['dw27','dw29']:
        v['sec']=1792 if t['id']=='dw27' else 1492
        v['start']=v['url']+'&t='+str(v['sec'])+'s'
    info=o.get(v['url'],[])
    if len(info)==2:
        v.update(title=info[0],channel=info[1],check='YouTube 标题及频道已读取')
    elif v['site']=='YouTube':v.update(check='播放待核，另附音频',fallback=next(s for s in [t['url'],t['alt']] if 'podcasts.apple.com' in s))
    else:v.update(check='哔哩哔哩节目页')
f.write_text(json.dumps(d,ensure_ascii=False,indent=1),encoding='utf8')
edit('video_index.py',("'核对线索','可动手验证的问题'","'核对线索','视频标题','频道','核对状态','音频备用','可动手验证的问题'"),("first['via'],t['ask']","first['via'],next((x.get('title','') for x in t['videos'] if x.get('title')),''),next((x.get('channel','') for x in t['videos'] if x.get('channel')),''),' / '.join(x['check'] for x in t['videos']),first.get('fallback',''),t['ask']"))
edit('verify.py',('    import valueboard','    import valueboard,video_index\n    video_index.validate()'))
edit('history.js',("href=\"${e(x.start)}\">▶","title=\"${e(x.title||x.site)}\" href=\"${e(x.start)}\">▶"),("ext(x.url,'从头看'):'')).join(' ');","""ext(x.url,'从头看'):'')+(x.fallback?label('播放待核',true)+ext(x.fallback,'备用音频'):'')).join(' ');
function cue6(t){
 const v=t.videos?.find(x=>x.site==='YouTube'&&x.sec);
 if(!v)return e(t.cue);
 return e(t.cue).replace(/(?<![\\d:])(?:(\\d{1,2}):)?(\\d{1,2}):([0-5]\\d)(?![\\d:])/g,(raw,h,m,s)=>{
  let sec=Number(h||0)*3600+Number(m)*60+Number(s);
  return `<a class="stamp6" target="_blank" rel="noreferrer noopener" href="${e(v.url+'&t='+sec+'s')}" title="按章节跳转 YouTube">${raw}</a>`
 })
}"""),("${e(t.cue)}</p>","${cue6(t)}</p>"),("t.videos.map(x=>x.url)","t.videos.map(x=>[x.url,x.title,x.channel].join(' '))"),
("['library','播客目录',D.programs.rows.length.toLocaleString()+' 条节目索引'","['library','播客目录',D.programs.rows.length.toLocaleString()+' 条索引'"),
("只列至少出现两个自然年的项目。每年先算","至少覆盖两年，先按年数排序，同年数再比均分。每年先算"),
("let [heading,lead,tag,note,q,ids,dt,u,txt,verdict]","let [heading,lead,tag,note,q,ids,dt,u,txt,verdict]"),
("视频链接直达原平台。时间","点击章节时间可直接跳转。时间"),
("function extra6(t)","function extra6(t)"),
("if(x.id==='tianqi')detail+=extra6({id:'tw1'})","""let links=new Map();
  if(!topic)for(let t of x.xs)for(let other of (track==='guests'?t.hosts:t.guests))links.set(other,(links.get(other)||0)+1);
  if(links.size)detail+='<h3>对话另一方</h3><p class="small">只计同一期的主持或采访与嘉宾，点击查看对方的全部访谈。</p><div class="row gap">'+[...links].map(([k,n])=>btn(cache.names[k]+' · '+n,'allgoto',(track==='guests'?'hosts:':'guests:')+k)).join('')+'</div>'"""))
edit('value_main.js',("${e(t.cue)}</p>","${cue6(t)}</p>"))
edit('value_actions.js',("if(['select','goto'].includes(a))","if(['select','goto','allgoto'].includes(a))"),("else if(a==='goto')$('main').scrollIntoView({block:'nearest'})","else if(a!=='select')$('main').scrollIntoView({block:'start'})"))
edit('history.css',(".h6 strong{font-size:14px}",".h6 strong{font-size:clamp(11px,3.2vw,14px)}"))
with (p/'history.css').open('a',encoding='utf8') as f:f.write("""
a.stamp6{font-size:inherit;font-weight:650;text-decoration:underline;text-underline-offset:3px;white-space:nowrap}
@media(max-width:550px){.tile6 button b{font-size:12px}.tile6 button small{letter-spacing:0}.tile6 button{padding:9px 6px}.tile6 button b{line-height:1.6}.h6 strong{white-space:nowrap}}
""")
f=p/'catalog.py'
f.write_text(f.read_text(encoding='utf-8-sig').split("if __name__=='__main__':")[0].replace("from urllib.parse import urlsplit\nfrom pathlib import Path\nimport json\n","").replace("seven configured feeds","configured feeds"),encoding='utf8')
sys.path.insert(0,str(p))
import interviews,refresh as r,valueboard as v,video_index as vi
interviews.export()
d=r.prior(r.OUT);r.OUT.write_text(r.render(d),encoding='utf8');v.write(d)
vi.FILE.write_bytes(vi.csv_string().encode('utf-8-sig'));vi.validate()
if (p/'catalog.json').exists() and len(d['programs']['rows'])>=1388:(p/'catalog.json').unlink()

