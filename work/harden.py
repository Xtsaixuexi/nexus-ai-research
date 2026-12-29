from pathlib import Path
d=Path('work/v2/radar')
fp=d/'refresh.py'
s=fp.read_text(encoding='utf-8')
s=s.replace("read('bias.js')+","read('metrics.js')+'\\n'+read('bias.js')+")
s=s.replace("    page=render(snap)","    snap['outcomes']=outcomes(base,snap['life'])\n    page=render(snap)")
s=s.replace("def run():",'''def outcomes(base,life):
    """Keep compact, verified observations even after detailed PR history rotates."""
    rows={x['url']:x for x in base.get('outcomes',[]) if safeurl(x.get('url',''))}
    for r in life.get('records',[]):
        if (r.get('kind')!='PR' or not r.get('checked') or not r.get('first')
                or r.get('state') not in ['merged','open','closed']):continue
        if not (r.get('pinned') or r.get('trackUntil') or r.get('merged')):continue
        if (r['state']=='merged') != bool(r.get('merged')):continue
        if r['checked']>rows.get(r['url'],{}).get('checked',''):
            rows[r['url']]={k:r.get(k,'') for k in ('url','checked','merged','state')}
    return sorted(rows.values(),key=lambda x:x['checked'],reverse=True)[:2048]

def run():''')
fp.write_text(s,encoding='utf-8')
p=d/'desk.js'
s=p.read_text(encoding='utf-8-sig')
logic=[]
for start,end in [('function* perms','let trials='),('const lag=','const phases='),('function verdict(','function forecastResult(')]:
 a,b=s.index(start),s.index(end)
 logic.append(s[a:b])
 s=s[:a]+s[b:]
(d/'metrics.js').write_text('\n'.join(logic).replace('now=nxNow()','now=Date.now()')+"\nif(typeof module!=='undefined'&&module.exports)module.exports={verdict,perms,pairTest,lag,bState}\n",encoding='utf-8')
s=s.replace("const r=ghRows.find(r=>r.url===z.url),v=verdict(z,r)\n return {r,z,...v}","const r=ghRows.find(r=>r.url===z.url),stored=(D.outcomes||[]).find(t=>t.url===z.url)\n const evidence=stored&&(!r||stored.checked>r.checked)?stored:r\n return {r,z,evidence,...verdict(z,evidence)}")
s=s.replace("map(({r,z,message,score})=>({url:z.url,message,score,checked:r?.checked,merged:r?.merged,state:r?.state}))","map(({evidence:r,z,message,score})=>({url:z.url,message,score,checked:r?.checked,merged:r?.merged,state:r?.state}))")
s=s.replace("data.map(({z,r,score,message})", "data.map(({z,r,evidence,score,message})")
s=s.replace("${z.days} 天</p>", "${z.days} 天${score!=null&&evidence?.checked?'<br>用于判分的核验时间 '+ndate(evidence.checked,true):''}</p>")
s=s.replace("缓存可能轮换，请保留备份和结果","详情轮换后最多保留 2,048 条提案核验摘要，请及时导出备份和结果")
s=s.replace("const livePR=ghRows.filter", "const livePR=ghRows.filter")
s=s.replace("Number.isFinite(Date.parse(z.checked))","typeof z.checked==='string'&&Number.isFinite(Date.parse(z.checked))")
s=s.replace("used.add(z.url);return true}):[]","used.add(z.url);return true}).map(({url,checked,at,pc,days,end,why})=>({url,checked,at,pc,days,end,why})):[]")
s=s.replace("r.first&&r.created", "r.first&&r.created")
s=s.replace("顶部","顶部").replace("时间均为 UTC。点击提案与版本","详情时间均为 UTC。点击提案与版本")
s=s.replace("一个可判定的问题。提交概率后，这个 PR 会在截止时刻前合并吗？","给出你的概率判断，这个 PR 会在截止时刻前合并吗？")
s=s.replace("let data=forecasts.map", "forecasts=safeCalls(read(nxKey,forecasts));let data=forecasts.map")
s=s.replace("r.draft?'草稿':r.kind==='议题'?'待处理':'待合并'","r.draft?'草稿':r.kind==='议题'?'开放议题':'开放提案'")
s=s.replace("时间范围没有匹配记录","时间范围没有匹配记录").replace("在原输出文件夹内","在原输出文件夹内")
s=s.replace("nxStart()\n",'''function runLog(){
 return '<div class="nxpanel nxpad gap"><h3>最近的手动更新</h3><div class="nxquiet">仅显示本版本开始记录的最近 60 轮，新增以首次进入当前资料库为准。</div>'+
 (D.runs||[]).slice(-6).reverse().map(r=>'<div class="nxline thin"><span>'+ndate(r.stamp,true)+'</span><span>'+r.count+' 条　新增 '+r.added+'　变更 '+r.changed+'　异常 '+r.fail+'</span></div>').join('')+'</div>'
}
nxStart()
''')
p.write_text(s,encoding='utf-8')
p=d/'panel.html'
s=p.read_text(encoding='utf-8')
s=s.replace(" listStatus()\n}"," el('view').insertAdjacentHTML('beforeend',runLog())\n listStatus()\n}")
s=s.replace("上次采集","上次采集").replace("同一 URL 或论文编号合并展示。GitHub 提交和 PR 属于不同记录；同一事件的不同来源保留。","同一 URL、X 帖子编号或论文编号合并展示。GitHub 提交和 PR 分开记录，同一事件的不同来源保留。")
s=s.replace("更新前的快照存于此页面","收录历史存于此页面")
p.write_text(s,encoding='utf-8')
p=d/'evidence.py'
s=p.read_text(encoding='utf-8-sig').replace("changed=sum(x['change']=='变更' for x in active)","changed=sum(x['change'] in ('变更','补充来源') for x in active)")
p.write_text(s,encoding='utf-8')

