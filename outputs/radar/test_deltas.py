"""No network or saved-page modifications. Run python -B test_deltas.py."""
import copy
from datetime import datetime,timedelta,timezone
import unittest
from unittest.mock import patch

import deltas as ds
import lifecycle as lc

STAMP='2026-12-21T21:02:56+08:00'
PRIOR='2026-12-21T18:51:11+08:00'
REPO='https://github.com/team/project/'
ISSUE=REPO+'issues/6875'
LINK=REPO+'pull/6880'
OTHER=REPO+'pull/2'
T1='2026-12-21T10:51:18Z'
T2='2026-12-21T13:03:01Z'


def item(url=ISSUE,title='Check receipts',date='2026-12-21T17:24:45+08:00',kind='议题'):
    return dict(url=url,title=title,source='GitHub · team/project',seen=STAMP,kind=kind,date=date)


def issue(state='open',stamp=T1,refs=()):
    edges=[dict(url=u,type='linked') for u in refs]
    return dict(url=ISSUE,kind='议题',title='Check receipts',repo='team/project',state=state,
                checked=stamp,fresh=True,refs=list(refs),relations=edges)


class DeltaTests(unittest.TestCase):
    def setUp(self):
        self.base=dict(stamp=PRIOR,items=[dict(item(),seen=PRIOR)],life=dict(records=[issue()]))
        self.now=dict(stamp=STAMP,items=[],life=dict(stamp='2026-12-21T13:03:14Z',
                      records=[issue('closed',T2,[LINK])]))

    def test_missing_in_open_list_still_reports_state_and_link(self):
        before=copy.deepcopy(self.base)
        data=ds.update(self.now,self.base)
        self.assertEqual(self.base,before)
        self.assertEqual(data['asof'],'2026-12-21T21:03:14+08:00')
        s,l=data['events']
        self.assertEqual((s['type'],s['before'],s['after']),('状态','open','closed'))
        self.assertEqual((l['type'],l['after'],l['ref']),('关联','linked',LINK))
        self.assertEqual(l['at'],'2026-12-21T21:03:01+08:00')
        self.assertEqual(l['stamp'],STAMP)
        self.assertEqual(l['source'],'GitHub · team/project')
        self.assertEqual(l['url'],ISSUE)
        self.assertTrue(all(isinstance(v,str) for e in data['events'] for v in e.values()))

    def test_no_baseline_trend_or_unknown_prior(self):
        self.now['items']=[item()]
        data=ds.update(self.now,{})
        self.assertTrue(data['baseline'])
        self.assertFalse(data['events'])
        self.base['life']['records'][0].update(state='unknown',checked='')
        self.assertFalse(ds.update(self.now,self.base)['events'])

    def test_failed_or_stale_detail_cannot_create_event(self):
        row=self.now['life']['records'][0]
        row['fresh']=False
        self.assertFalse(ds.update(self.now,self.base)['events'])
        row['fresh']=True
        self.now['life']['warning']='cached snapshot'
        self.assertFalse(ds.update(self.now,self.base)['events'])

    def test_repeat_identical_snapshot_and_reopen(self):
        prev=copy.deepcopy(self.now)
        prev['deltas']=ds.update(prev,self.base)
        self.assertEqual(ds.update(self.now,prev)['events'],prev['deltas']['events'])
        self.now['stamp']='2026-12-21T22:01:00+08:00'
        self.now['life']['records']=[issue('open','2026-12-21T14:01:02Z',[LINK])]
        again=ds.update(self.now,prev)
        self.assertEqual(len(again['events']),3)
        self.assertEqual(again['events'][0]['before'],'closed')
        self.assertEqual(again['events'][0]['after'],'open')

    def test_backfill_vs_recent_and_title_case(self):
        now=dict(stamp=STAMP,items=[
            item(title='  check   RECEIPTS '),item(LINK),item(OTHER,date='2026-12-21'),
            item(REPO+'issues/2',date='2026-12-20T13:02:55Z'),
            item(REPO+'issues/3',date='2026-12-20T13:03:00Z'),
            item('https://x.com/example/status/12345',kind='X 线索'),
            dict(item(REPO+'issues/4'),seen=PRIOR)])
        by_url={e['url']:e['type'] for e in ds.update(now,self.base)['events']}
        self.assertEqual(by_url,{LINK:'新增',OTHER:'补录',REPO+'issues/2':'补录',
                                 REPO+'issues/3':'新增','https://x.com/example/status/12345':'补录'})

    def test_title_change_and_source_supplement_are_distinct(self):
        item2=item(title='Check additional receipts')
        item2['citations']=[item(),dict(item(),ref='https://example.org/addendum')]
        now=dict(stamp=STAMP,items=[item2])
        a,b=ds.update(now,self.base)['events']
        self.assertEqual(a['type'],'变更')
        self.assertEqual((b['type'],b['before'],b['after']),('补充来源','1','2'))
        self.assertEqual(b['ref'],'https://example.org/addendum')

    def test_release_promotion(self):
        old=dict(item(REPO+'releases/tag/v1',kind='发布'),extra='预发布')
        new=dict(old,extra='正式发布')
        e,=ds.update(dict(stamp=STAMP,items=[new]),dict(stamp=PRIOR,items=[old]))['events']
        self.assertEqual((e['type'],e['before'],e['after']),('状态','预发布','正式发布'))

    def test_bounded_and_expired(self):
        event=dict(url=ISSUE,at='2026-11-20T13:00:00Z',type='状态')
        self.base['deltas']=dict(events=[event])
        self.assertEqual(len(ds.update(self.now,self.base)['events']),2)
        with patch.object(ds,'LIMIT',1):
            data=ds.update(self.now,self.base)
            self.assertTrue(data['truncated'])
            self.assertEqual(len(data['events']),1)

    def test_probes_and_dynamic_reference_with_full_tracking(self):
        fixed=[ISSUE]+[REPO+'issues/'+str(n) for n in range(10,20)]
        retained=[REPO+'pull/'+str(n) for n in range(101,109)]
        deadline=(datetime.now(timezone.utc)+timedelta(days=3)).strftime('%Y-%m-%dT%H:%M:%SZ')
        prior=[dict(url=u,kind='PR',state='open',tracked=True,trackUntil=deadline) for u in retained]
        prior.extend([issue(),dict(issue(refs=[OTHER]),url=fixed[1])])
        tag=REPO+'releases/tag/v1'
        cases=[dict(links=[['record',u]for u in fixed+[tag]])]
        rows=[item(REPO+'pull/'+str(n))for n in range(201,211)]+[item(REPO+'issues/24')]
        def stub(u,old,fetch):
            if u==ISSUE:
                return dict(issue('closed',T2,[LINK]),change='open→closed')
            if u==fixed[1]:
                return dict(issue(refs=[OTHER]),url=u)
            return dict(url=u,kind='PR' if '/pull/' in u else '议题',state='open',fresh=True,
                        checked=T2,attempted=T2,relations=[],repo='team/project')
        with patch.object(lc,'_read',side_effect=stub):
            outcome=lc.collect(rows,cases,lambda u:b'',dict(records=prior))
        records=outcome['records']
        fresh={r['url'] for r in records if r.get('fresh')}
        self.assertTrue(set(retained+fixed+[LINK])<=fresh)
        self.assertNotIn(OTHER,fresh)
        self.assertEqual(outcome['attempted'],24)
        self.assertEqual(len(fresh),23)
        self.assertEqual(sum(r['tracked'] for r in records),8)
        self.assertEqual(sum(r.get('probe',False) and not r['tracked'] for r in records),2)


if __name__=='__main__':
    unittest.main(verbosity=2)
