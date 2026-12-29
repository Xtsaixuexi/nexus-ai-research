"""Markdown findings built from the same numbers shown in the browser."""
def digest(a):
    m=a['analytics'];f=m['finance'];g=f['latest'];s=m['source'];j=m['journals'];b=m['bge'];z=m['x'];c=next(q for q in f['companies']if q['ticker']=='AMZN')
    complete=[r for r in j['tests']['eq'] if r['end']<int(j['cut'][:4])]
    lines=['## 数据分析','','[交互分析](AI前沿总览.html#analysis)　·　[热点选题台](热点选题/热点选题台.html)','',
      f"**公司现金流。** {g['q']} 四家公司经营现金流减现金购建支出合计 {g['net']/100:,.2f} 亿美元。剔除亚马逊后为 {c['withoutNet']/100:,.2f} 亿美元。现金购建支出占合计收入从去年同期的 {g['priorRatio']:.2f}% 变为 {g['ratio']:.2f}%。含非 AI 业务。", '',
      f"**方向预测。** {len(complete)} 个完整跨年窗口中，按每刊等权计算，访谈频次的次年排序有 {sum(r['interest']>r['carry'] for r in complete)} 次超过照搬上年论文排名。", '',
      f"**来源。** {s['n']} 条首见记录中，{s['timed']} 条有可比较的时分标注，其中 {s['recent']} 条落在近 72 小时。前五个主来源合计贡献 {s['top5']} 条。", '']
    x=next(v for v in z['groups']if v['min']==10000)
    if x['overlap']!=None:lines.extend([f"**X 互动。** 新增至少一万浏览的 {x['n']} 条帖子中，新增浏览与每千新增浏览净收藏的前三名重叠 {x['overlap']} 条。分母和阅读窗口影响结果。",''])
    if b:
        r=b['groups'][1]
        lines.extend([f"**检索。** {b['stamp'][:10]} 的{'当前' if b['current'] else '历史'}样本，低线索题首位命中从固定库的 {r['fixed']['hit1']}/{r['fixed']['n']} 变为扩展库的 {r['full']['hit1']}/{r['full']['n']}。按网址保留最高分只改变 {b['duplicateImpact']} 道题的名次。",''])
    return lines

