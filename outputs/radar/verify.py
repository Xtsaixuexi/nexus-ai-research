"""Local checks only. No source requests and no browser profile required."""
from collections import Counter
from datetime import datetime
from pathlib import Path
import shutil
import subprocess
import unittest
import sys
import benchmark, evidence, echoes, refresh, window

HERE=Path(__file__).resolve().parent

def require(ok, msg):
    if not ok:raise ValueError(msg)

def validate():
    import interviews
    require(interviews.standalone(interviews.data())==refresh.read('network.html')==(HERE.parent/'AI研究者与团队-关注清单和关系图.html').read_text(encoding='utf-8'),'访谈页未同步')
    d=refresh.prior(refresh.OUT)
    import front,valueboard,video_index
    video_index.validate()
    require(front.FILE.read_text(encoding='utf-8')==front.render(d),'前沿总览与快照不同步')
    require(front.BRIEF.read_text(encoding='utf-8')==front.brief(d),'本轮更新简报与快照不同步')
    require(valueboard.FILE.read_text(encoding='utf8')==valueboard.render(d),'交流榜与快照不同步')
    xs=d['items']
    now=d['stamp']
    keys=[refresh.key(x) for x in xs]
    require(len(keys)==len(set(keys)) and len(xs)>0,'记录重复或为空')
    require(all(refresh.safeurl(x['url']) and x['first']<=x['seen']<=now for x in xs),'收录时间或链接异常')
    cur=[x for x in xs if x['seen']==now]
    require(len(cur)==d['live'],'本轮数量不一致')
    require(d['themes']==evidence.index(d),'主题索引不一致')
    require(d['echoes']==echoes.find(d),'跨仓分析不一致')
    require(d.get('life',{}).get('attempted',0)<=24,'核验条数异常')
    require(all(x.get('kind')!='X 线索' or x.get('ref') for x in cur),'X 线索缺少上下文')
    require(refresh.OUT.read_text(encoding='utf-8')==refresh.render(d),'页面与当前代码、配置不一致。若刚调整配置，请先手动更新。')
    b=refresh.load('benchmark.json')
    summary=benchmark.validate(b)
    stats=window.analyze(b['rows'])
    print('快照',now,'本轮',len(cur),'总计',len(xs),'主题',len(d['themes']),'跨仓相似报告',len(d['echoes']))
    print('采集异常',sum(bool(r.get('error')) for r in d['stats']),'路。此处只检查本地文件，未重新访问外站。')
    print('历史有效样本',summary['n'],'条，创建至发版中位数',round(summary['medianHours'],1),'小时。')
    print('提前 24 小时的创建时间条件计数',stats['groups'][0]['opened'][0]['eligible'])
    print('页面重建和索引复算通过。',flush=True)

if __name__=='__main__':
    try:
        validate()
        suite=unittest.defaultTestLoader.discover(str(HERE),pattern='*test*.py')
        require(suite.countTestCases()>0,'未找到离线测试')
        result=unittest.TextTestRunner(verbosity=1).run(suite)
        require(result.wasSuccessful(),'离线测试失败')
        node=shutil.which('node')
        if node:
            for script in ('test_bias.cjs','test_metrics.cjs','test_paths.cjs','test_footprints.cjs','test_traces.cjs','test_value.cjs'):
                subprocess.run([node,str(HERE/script)],check=True)
        else:
            print('当前环境没有 Node.js，跳过六项可选的 JavaScript 测试。可在浏览器打开实验室。')
        print('自检结束。')
    except Exception as ex:
        print('检查未通过。',str(ex))
        sys.exit(1)
