"""Analytical polling coverage on the frozen release sample. Reads local JSON only."""
from datetime import datetime
import json
from math import fsum
from pathlib import Path

PERIODS = (4, 12, 24, 48, 168)
LEAD = 24


def _utc(s):
    if not isinstance(s, str) or not s.endswith('Z'):
        raise ValueError('Expected UTC timestamps with a Z suffix')
    return datetime.fromisoformat(s[:-1] + '+00:00')


def _curve(gaps):
    eligible = sum(seconds >= LEAD * 3600 for seconds in gaps)
    result = []
    for h in PERIODS:
        p = [min(1., max(0., (s - LEAD * 3600) / (h * 3600))) for s in gaps]
        expected = fsum(p)
        result.append(dict(hours=h, eligible=eligible, expected=expected, n=len(gaps),
                           rate=expected / len(gaps),
                           conditional=expected / eligible if eligible else None))
    return result


def analyze(rows):
    """Return pooled and per-project expectations, with rates on a 0–1 scale."""
    grouped = {'all': []}
    seen = set()
    for r in rows:
        repo = r['repo']
        if not repo or repo == 'all' or r.get('state', 'MERGED') != 'MERGED':
            raise ValueError('Expected a named project and a merged PR')
        if r.get('pr'):
            if r['pr'] in seen:
                raise ValueError('Duplicate pull request')
            seen.add(r['pr'])
        start, merge, release = (_utc(r[k]) for k in ('opened', 'merged', 'released'))
        if not start <= merge <= release:
            raise ValueError('Events are out of order')
        gaps = ((release - start).total_seconds(), (release - merge).total_seconds())
        grouped['all'].append(gaps)
        grouped.setdefault(repo, []).append(gaps)
    if not grouped['all']:
        raise ValueError('Sample is empty')
    groups = []
    for repo, values in grouped.items():
        opened, merged = zip(*values)
        groups.append(dict(repo=repo, n=len(values),
                           opened=_curve(opened), merged=_curve(merged)))
    return dict(
        periods=list(PERIODS), leadHours=LEAD, groups=groups,
        formula='单条概率 = min(1, max(0, (发版前可见小时数 − 24) / 复查间隔小时数))。各条概率之和是期望发现数。除以全组条数得总体覆盖率，除以满足 24 小时条件的条数得条件覆盖率。',
        assumptions='固定间隔，首次复查的相位在一个周期内连续均匀分布。假定从创建或合并时开始持续可见，且每次复查能无遗漏查到目标。按 PR 加权，允许同一轮复查同时命中多条。',
        limits='仅对版本说明中有明确合并时间的回顾样本建模。没有计入抓取失败、索引延迟、采样截断或漏报。概率之和可为小数。正好提前 24 小时纳入条件分母，连续随机相位下恰好命中的概率为零。无满足条件的样本时条件覆盖率为空。不能据此推断实际预警率。')


def main():
    sample = json.loads(Path(__file__).with_name('benchmark.json').read_text(encoding='utf-8-sig'))
    print(json.dumps(analyze(sample['rows']), ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
