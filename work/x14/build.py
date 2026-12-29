from pathlib import Path
from datetime import datetime,timezone,timedelta
import json,re,csv,os,statistics,collections
w=Path('work/x14');out=w/'stage'/'X热帖Benchmark';out.mkdir(exist_ok=True,parents=True)
def rd(n):return (w/n).read_text(encoding='utf-8-sig').strip()
def js(o):return json.dumps(o,ensure_ascii=False,separators=(',',':')).replace('</','<\\/')
def records(n):return [r.strip().split('|')for r in rd(n).splitlines()if r.strip()]
def save(n,h,lines):
 with (out/n).open('w',encoding='utf-8-sig',newline='')as f:
  a=csv.writer(f,quoting=csv.QUOTE_ALL);a.writerow(h);a.writerows(lines)
cand=json.loads(rd('rank.json'));qs=json.loads(rd('qs.json'))
post={};snap={};P={};full=[]
def trim(v):return v.replace('//','\n\n')
art={k:dict(label=label,body=trim(t),abstract=s,speaker=author) for k,label,t,s,author in records('art.txt')}
notes={k:dict(cat=cat,title=title,kind=kind,note=note,step=step,source=source) for k,cat,title,kind,note,step,source in records('notes.txt')}
assert len(notes)==36 and len(art)==16
for f in sorted((w/'fx').glob('*.json')):
 k=f.stem;t=json.loads(f.read_text(encoding='utf8'))['tweet'];e=json.loads(rd('emb/'+k+'.json'));a=t['author']['screen_name'];u='https://x.com/'+a+'/status/'+k
 assert t['id']==k and e['url'].lower().split('/status/')[1]==k and e['author_url'].split('/')[-1].lower()==a.lower()
 assert abs(t['created_timestamp']-(((int(k)>>22)+1288834974657)/1000))<1
 ts=datetime.fromtimestamp(t['created_timestamp'],timezone.utc);beijing=ts.astimezone(timezone(timedelta(hours=8)));date=ts.date().isoformat()
 assert date==cand[k]['date'] and '2026-11-23'<=date<='2026-12-22'
 info={j:t[j] for j in ['likes','replies','retweets','bookmarks','views','quotes']}
 assert all(isinstance(v,int) and v>=0 for v in info.values())
 dt=datetime.fromtimestamp(f.stat().st_mtime,timezone.utc).isoformat(timespec='seconds')
 s=k[-6:];rel='回复' if t.get('replying_to_status')else '引用' if (t.get('quote')or{}).get('id')else '帖子'
 parent=str(t.get('replying_to_status')or(t.get('quote')or{}).get('id')or'')
 val='高热' if t['views']>=1000000 or t['likes']>=10000 else '活跃' if t['views']>=100000 or t['likes']>=1000 else '小众'
 obj=dict(id=k,key=s,a=a,author=t['author']['name'],url=u,fx=u.replace('x.com/','api.fxtwitter.com/'),embed='https://publish.twitter.com/oembed?url=https://twitter.com/'+a+'/status/'+k+'&omit_script=true',date=date,bj=beijing.strftime('%Y-%m-%d %H:%M'),utc=ts.isoformat(),at=dt,hot=val,rel=rel,parent=parent,ratio=round(t['bookmarks']*1000/t['views'],2) if t['views'] else None,**info)
 assert s not in snap
 snap[s]=obj
# Rebuild from the versioned, verified snapshot in a clean checkout.
# Do not replace observation timestamps with the checkout time.
if not snap:
 with Path('outputs/X热帖Benchmark/02_互动快照72.csv').open(encoding='utf-8-sig',newline='') as f:
  rows=list(csv.DictReader(f))
 for row in sorted(rows,key=lambda x:x['原帖'].rsplit('/',1)[-1]):
  u=row['原帖'];k=u.rsplit('/',1)[-1];key=k[-6:];ts=datetime.fromisoformat(row['发帖 UTC'])
  assert key not in snap and k in cand and cand[k]['date']==ts.date().isoformat()
  assert row['账号'].lower()==u.split('/')[3].lower()
  info={a:int(row[b])for a,b in zip(['views','likes','bookmarks','retweets','replies','quotes'],['浏览','点赞','收藏','转帖','回复','引用'])}
  snap[key]=dict(id=k,key=key,a=row['账号'],author=row['显示名'],url=u,fx=row['指标接口'],embed=row['X 嵌入信息'],date=ts.date().isoformat(),bj=row['发帖 北京时间'],utc=ts.isoformat(),at=row['指标读取 UTC'],hot=row['热度层'],rel=row['帖子类型'],parent=row['关联原帖'].rsplit('/',1)[-1],ratio=float(row['每千浏览收藏']) if row['每千浏览收藏'] else None,**info)
assert len(snap)==72, 'Expected all 72 verified observations'
for i,(k,x)in enumerate(notes.items()):
 o={**snap[k],**x,'index':i+1}
 if k=='683001':o['warning']='该帖快照带有社区注释，提示作者与部分举例公司有投资关联。评估预测时要考虑作者立场。';o['warnurl']='https://x.com/eladgil/status/2128623188938838496'
 if k in art:o.update(art[k])
 post[k]=o
pairs=[
 ['239007','009475','直接回复','GPU 租金降了还是涨了','同一条讨论里，合约观察与买方报价的条件并不相同。先对齐集群、网络与合同期限。'],
 ['683001','055674','直接引用','预测怎么被转述得更肯定','把原作者的保留意见和引用者的态度并排看，转引不增加独立证据。'],
 ['069105','926816','直接回复','融资担忧从哪里开始','一句调侃引出带前提的判断。再读 Nscale 的项目声明，区分放缓、融资与出售。'],
 ['028414','002050','同题对读','Meta 说能跑，研究者实际怎么跑','发布帖讲硬件兼容，跟进帖带出速度和回答长度，完整配置看作者后续实测。'],
 ['435077','521377','同题对读','一个是参数量，一个是内存峰值','看评测时把每次激活量和所有权重分开，核对是否用了卸载。'],
 ['565210','564807','同题对读','计划发布后，研究者拿什么试','Voyager 发布帖给方向，Brown 的长帖写了基线与不确定性。两人并非独立验证。'],
 ['199645','550897','同题对读','支持范围和测试范围','同一团队的两条帖子分别回答能生成多少语言和公开评测覆盖多少语言。'],
 ['947473','324657','同题对读','长任务的两道检查','先明确仓库可以怎样验收，再研究自动审查在第几轮开始做无用功。'],
 ['142081','412449','同题对读','多干了多久，最终帮到多少','前者量化研究机构的使用变化，后者研究多轮价值。投入与结果需要两种指标。']]
for a,b,tag,title,desc in pairs:
 if tag.startswith('直接'):assert post[b]['parent']==post[a]['id'] and post[b]['rel']==tag[2:]
def code(x):return x['key']
def order(x):return x['views']
people=collections.Counter(x['a']for x in post.values())
print('source',len(cand),'snapshot',len(snap),'deep',len(post),len(people),collections.Counter(x['hot']for x in post.values()),'profile',len(art))
print('leaders',[(x['a'],x['views'],x['likes'])for x in sorted(post.values(),key=order,reverse=True)[:5]])
print('at',min(x['at']for x in snap.values()),max(x['at']for x in snap.values()))
print('median',statistics.median(x['views'] for x in post.values()))
print('top saves',sorted([(o['bookmarks'],o['a'],o['title'])for o in post.values()],reverse=True)[:4])
print('links',[(k,x['a'],x['date'],x['likes'],x['bookmarks'])for k,x in post.items()if k in art])
for j,name in enumerate(qs):
 for rank,(k,x) in enumerate(sorted(cand.items(),key=lambda kv:-kv[1]['scores'][name]),1):
  x.setdefault('rn',[]).append(rank)
for k,o in post.items():o['rn']=cand[o['id']]['rn']
rawhead=['发帖 UTC','发帖 北京时间','账号','显示名','帖子类型','热度层','浏览','点赞','收藏','转帖','回复','引用','每千浏览收藏','指标读取 UTC','原帖','关联原帖','指标接口','X 嵌入信息','精读标题','社区注释提示']
def raw(o):
 return [o[x]for x in ['utc','bj','a','author','rel','hot','views','likes','bookmarks','retweets','replies','quotes','ratio','at','url']]+['https://x.com/i/status/'+o['parent']if o['parent']else '',o['fx'],o['embed'],post.get(o['key'],{}).get('title',''),post.get(o['key'],{}).get('warning','')]
save('02_互动快照72.csv',rawhead,[raw(x)for x in sorted(snap.values(),key=order,reverse=True)])
save('01_精读36.csv',['标题','方向','怎么跟','作者观点与核对结果','下一步检验','延伸阅读','社交图文']+rawhead,[[o.get(j,'')for j in ['title','cat','kind','note','step','source','body']]+raw(o)for o in post.values()])
save('03_讨论关系.csv',['议题','关系','起点','后续','为什么一起读','原帖','后续帖'],[[title,tag,post[a]['a'],post[b]['a'],desc,post[a]['url'],post[b]['url']]for a,b,tag,title,desc in pairs])
save('04_BGE逐帖分数.csv',['日期 UTC','账号','原帖','发现来源','重点精读题目']+list(qs),[[x['date'],x['a'],x['url'],' | '.join(x['sources']),post.get(k[-6:],{}).get('title','')if k[-6:]in post and post[k[-6:]]['id']==k else '']+list(x['scores'].values()) for k,x in cand.items()])
permalink={'009475':['239007'],'287687':[]}
def refs(k):
 x=post[k];return [post[t]['url']for t in permalink.get(k,[])]+[x['url']]+([x['source']]if x['source']else[])
(out/'16条观点和出处.txt').write_text('以下正文为原创评论，配图内的来源栏为中文摘要。未经代发。\n\n'+'\n\n\n'.join(f'{i:02}  {v["label"]}\n\n'+v['body']+'\n\n相关材料\n'+'\n'.join(refs(k)) for i,(k,v)in enumerate(art.items(),1)),encoding='utf-8-sig')
method='''样本窗口采用 2026-11-23 至 12-22 的 UTC 发帖日期。主候选来自 What is the latest.ai 和 GeekXiao 12 月 1–22 日日报中的 X 链接，另按领域补入公开帖子，包括 11 月 26 日的 Karpathy。日期从 X ID 提取。主候选限 12 月，11 月没有系统覆盖，不能据此比较月份。按 ID 去重。候选、热度样本和重点精读是三层不同口径。
679 条候选的 6 组主题相关度用 BAAI/bge-small-en-v1.5 在 CPU 上精确全量计算，FP32 向量归一化后点积，取分块最大值，无关键词预筛。输入优先用日报的英文摘要，手动补入的帖子用前 1000 字符。分数为语义相似度，不代表真伪或热度。分数榜只对应下列固定问题。未批量转载原文。
72 条定向核对样本结合主题检索、公开榜单和定向选例，包含对照样本。用 X 官方 oEmbed 核对作者与链接，用 FxTwitter 读文本与互动，用帖号时间交叉校验发帖时间。读取时点与第三方计数实际刷新时间可能不同。原帖若已删除、限流或需登录，可查复核页。未核实样本没有补零。
36 条精读按研究与创作兴趣挑选。高热定义为至少 100 万浏览或至少 1 万赞，其余达到 10 万浏览或 1000 赞为活跃，剩余为小众。阈值由本项目设定。浏览不等于独立读者。每千浏览收藏 = 收藏数 ÷ 浏览 × 1000，分母很小时波动较大。不同年龄的帖子未按发布时长校正。互动不能证明事实或预测成功。财报有企业公告的以公告为准。没有把市场观点当成交易建议。
关系表仅在回复或引用字段能指向对应 ID 时标为直接关系。同题对读是编辑选择。图上的个人评论和原帖摘要分开。图片默认署名再想一步，操作图标无互动数，时间采用原帖日期。所有材料留在本机，没有自动任务。
'''
(out/'口径与检索问题.txt').write_text(method+'\n'+'\n\n'.join(n+'\n'+q for n,q in qs.items()),encoding='utf-8-sig')
(w/'data.json').write_text(js(dict(posts=post,art=list(art),pairs=pairs,raw=list(snap.values()),qs=qs,candidates=[[i,x['a'],x['date'],list(x['scores'].values()),x['sources'][0]] for i,x in cand.items()],method=method)),encoding='utf8')


