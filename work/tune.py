from pathlib import Path
d=Path('work/v2/radar')
s=(d/'desk.js').read_text(encoding='utf-8-sig')
s=s.replace('\nnxStart()\n','\n').replace(",'情报库'];",",'情报库','机会发现'];").replace("nxNav.map((t,i)=>nxbtn(t,", "[0,5,1,2,3,4].map(i=>nxbtn(nxNav[i],").replace("[home,mapView,replay,journal][n]()","[home,mapView,replay,journal,null,flowView][n]()")
s=s.replace('livePR.length','livePR.filter(canPredict).length').replace('z.atIso||','').replace("其中全部样本中有","全部样本中有").replace('首次成功打开并解析 PR','首次成功读取并解析 PR')
s=s.replace("if(!div||!t)return;","if(!div)return;if(!t){div.innerHTML='<p style=\"color:#fff;padding:40px\">近 7 天暂无匹配，请检查来源并查看历史资料。</p>';return}")
s=s.replace("const width=compact?9:16","if(label==='algorithmicsuperintelligence'&&entries.every(z=>D.items[z.i].url.includes('/openevolve/')))label='OpenEvolve';const width=compact?10:16")
s=s.replace("匹配「","${x.title.toLowerCase().includes(z.word.toLowerCase())?'标题':'来源'}匹配「")
s=s.replace("正在跟踪的提案</h2>${jump('全部状态 →','nxTo(3)')}", "专题与提案</h2>${jump('查看 '+pairRows.length+' 组议题关联 →','nxTo(5)')}")
s=s.replace("查看原始证据</button></div></div>","查看原始证据</button></div><button class=\"nxaction secondLab\" onclick=\"biasLab()\">实验 02　挑 20 个方案，误报率会有多高？　↗</button></div>")
s=s.replace("'sortLab()','nxblue'):''}</div>","'sortLab()','nxblue'):i===3?jump('运行选优实验 →','biasLab()','nxblue'):''}</div>")
s=s.replace("(!r.fresh&&r.checked?", "((!r.fresh||life.warning)&&r.checked?").replace("r.fresh?(r.state","r.fresh&&!life.warning?(r.state")
s=s.replace("save('stars',stars);nxCard(i)","save('stars',stars);if(nxPage===4){setNav();if(section===5){pool=pool.filter(z=>stars[z.url]);filter()}else stream()}nxCard(i)")
s=s.replace("function nxLibrary(){document", "function nxLibrary(){if(el('pop').open)el('pop').close();document")
s=s.replace("从左侧选择","从列表选择").replace("const utc=s=>s.slice(0,19).replace('T',' ')","")
s=s.replace("if(!t)return\n let orgs=", "if(!t){el('mapRecords').innerHTML='<p class=\"empty\">暂无匹配记录。</p>';return}\n let orgs=")
s=s.replace("r.kind==='PR'?'已关闭':'已结单'","'已关闭'")
s=s.replace("let nxPage=0,nxTrack=0,focusType='全部',daysBack=7,ghTab='专题',selectedC=0", "let nxPage=0,nxTrack=0,daysBack=7,ghTab='专题'")
s=s.replace("const pad2=n=>String(n).padStart(2,'0'), ndate=", "const ndate=").replace("const nxLink=(name,u)=>link(u,name)","")
(d/'desk.js').write_text(s.strip()+'\nnxStart()\n',encoding='utf-8')
fp=d/'refresh.py'
s=fp.read_text(encoding='utf-8').replace("read('desk.js')+", "read('bias.js')+'\\n'+read('desk.js')+")
fp.write_text(s,encoding='utf-8')
p=d/'desk.css'
s=p.read_text(encoding='utf-8-sig')
p.write_text(s+"""
.flowrow{display:block;text-align:left;width:100%;border:1px solid transparent;border-bottom:1px solid var(--line);padding:16px 14px;margin:5px 0;background:transparent}
.flowtxt{display:block;overflow-wrap:anywhere;margin:6px 0 10px;font-size:14px;line-height:1.5;color:#253750}
.flowSplit{grid-template-columns:minmax(0,1fr) minmax(0,1.12fr)}
.flowpath{border-left:2px solid #cbdafa;padding-left:20px;margin:17px 0 0 7px}.flowpath>div{position:relative}
.flowpath>div:before{content:"";position:absolute;top:7px;left:-27px;width:11px;height:11px;background:#3669e2;border-radius:100%;box-shadow:0 0 0 4px #eff3ff}
.flowpath>div:last-child:before{background:#14a78d}.flowpath>span{display:inline-block;font-size:12px;color:#52658b;margin:16px 0;background:#f2f5fa;padding:2px 9px;border-radius:4px}
.smallgap{gap:6px}#nx .secondLab{color:#acceed;font-size:12px;text-align:left}#nx .secondLab:hover{background:transparent!important;color:white!important;text-decoration:underline}
#pop button[aria-pressed=true]{color:var(--nx);background:var(--ice);border-color:#aabffd}#pop summary{cursor:pointer;color:var(--nx);margin:12px 0}.nxlead h2{text-wrap:balance}
#nx .nxhero .nxlead{gap:12px}.nxlead .actline{margin-top:0}
@media(max-width:915px){.flowSplit{grid-template-columns:minmax(0,1fr)}}
@media(max-width:580px){.nxlinks{flex-wrap:nowrap;gap:3px}.nxlinks button{font-size:12px}.nxctrl button{font-size:12px}.flowrow{padding:12px 6px}.nxlead h2{text-wrap:balance}.nxintro p{font-size:12px}.nxhero .netcanvas{min-height:292px}.nxprobe{gap:7px}#nx .secondLab{font-size:11px}}
@media(max-width:368px){.nxlinks button{font-size:11px}.nxprobe button{padding:6px}.nxprobe b{font-size:16px}.netcanvas .pt{font-size:10px}.nxpad{padding:13px}.nxbarrow{grid-template-columns:minmax(72px,1fr) 1fr 48px}}
""",encoding='utf-8')
