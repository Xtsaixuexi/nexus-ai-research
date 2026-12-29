"""Offline X queue tests. All sources and counter responses are fixtures."""
import io
import json
import unittest
from copy import deepcopy
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest.mock import patch

import front_pulse as pulse


NOW=datetime(2026,12,22,17,0,0,tzinfo=timezone.utc)
HOUR=timedelta(hours=1)


def post(i,age=HOUR):
    millis=int((NOW-age).timestamp()*1000)
    return str(((millis-1288834974657)<<22)+i)


def row(i,*,known=True,title='',age=HOUR):
    k=post(i,age)
    at=(NOW-2*HOUR).isoformat()
    counters=dict(at=at,views=80,likes=3,saves=1,reposts=0) if known else None
    return dict(id=k,handle='Test',url=pulse.address('Test',k),title=title,
                first=at,date=pulse.when(k).isoformat(),via=[],base=False,cur=counters)


def fixture(previous,now=NOW,posts=(),counts=None,fail=False,feed_error=False):
    calls=[]
    def fetch(url):
        if not url.startswith('https://api.fxtwitter.com/'):
            if feed_error:raise TimeoutError('fixture feed')
            return ' '.join(pulse.address('Test',p) for p in posts).encode()
        k=url.rsplit('/',1)[1]
        calls.append(k)
        if fail:raise TimeoutError('fixture counters')
        data=dict(id=k,author={'screen_name':'test'},
                  created_timestamp=pulse.when(k).timestamp(),
                  views=120,likes=5,bookmarks=3,retweets=1)
        data.update(counts or {})
        return json.dumps({'tweet':data}).encode()
    with patch.object(pulse,'seed',return_value={}):
        result=pulse.scan(previous,fetch,now)
    return result,set(calls)


class PulseQueueTests(unittest.TestCase):
    def test_separate_budgets_rotate_even_if_all_fail(self):
        fresh=[post(i) for i in range(24)]
        old=[row(i,title='精读' if i<112 else '') for i in range(100,124)]
        original=deepcopy(old)
        a,x=fixture({'rows':old},posts=fresh,fail=True)
        b,y=fixture(a,NOW+HOUR,posts=fresh,fail=True)
        c,z=fixture(b,NOW+2*HOUR,posts=fresh,fail=True)
        self.assertEqual(old,original)
        self.assertEqual((a['added'],b['added'],c['added']),(24,0,0))
        for batch,ids in [(a,x),(b,y),(c,z)]:
            self.assertEqual((batch['ok'],batch['attempted']),(0,24))
            self.assertEqual(len(ids & set(fresh)),12)
            self.assertEqual(len(ids - set(fresh)),12)
            for r in batch['rows']:
                if r['id'] in ids:
                    self.assertEqual(r['error'],'TimeoutError')
                    self.assertEqual(r['lastTry'],batch['stamp'])
                    if r['id'] in fresh:self.assertIsNone(r['cur'])
                    else:self.assertEqual(r['cur']['views'],80)
        self.assertFalse(x & y)
        self.assertEqual(x,z)

    def test_featured_posts_do_not_monopolize_successful_followups(self):
        records=[row(i,title='精读' if i<12 else '') for i in range(24)]
        first,x=fixture({'rows':records})
        second,y=fixture(first,NOW+HOUR)
        self.assertEqual(x,{r['id'] for r in records[:12]})
        self.assertEqual(y,{r['id'] for r in records[12:]})
        for r in second['rows']:
            self.assertEqual(r['prev']['views'],80)
            self.assertEqual(r['cur']['views'],120)

    def test_unseen_before_retries_and_actual_utc_order(self):
        unseen=row(0,known=False)
        recent=dict(row(1,known=False),lastTry='2026-12-22T12:00:00Z',via=['a','b'])
        earlier=dict(row(2,known=False),lastTry='2026-12-22T16:00:00+08:00')
        records=[recent,earlier,unseen]
        new,follow=pulse._queue({r['id']:r for r in records},NOW)
        self.assertEqual(new,[unseen,earlier,recent])
        self.assertEqual(follow,[])

    def test_pending_rows_survive_rotating_feed_and_retry(self):
        a,_=fixture({},posts=[post(1),post(1)],fail=True)
        b,calls=fixture(a,NOW+HOUR,feed_error=True)
        self.assertEqual((a['discovered'],a['added'],a['attempted']),(1,1,1))
        self.assertEqual((b['discovered'],b['added'],b['attempted'],b['ok']),(0,0,1,1))
        self.assertEqual(calls,{post(1)})
        r=b['rows'][0]
        self.assertEqual((r['error'],r['cur']['views']),('',120))
        self.assertNotIn('prev',r)
        self.assertEqual(r['seen'],a['stamp'])
        self.assertTrue(all(s['error']=='TimeoutError' for s in b['stats']))

    def test_cooldown_retention_and_age_limits(self):
        records=[row(1,age=7*24*HOUR,known=False),row(2,age=30*24*HOUR),
                 row(3,age=45*24*HOUR),dict(row(4,age=46*24*HOUR),base=True),
                 row(5,age=-HOUR),row(6)]
        records[-1]['cur']['at']=(NOW-HOUR+timedelta(seconds=1)).isoformat()
        result,calls=fixture({'rows':records})
        self.assertFalse(calls)
        retained={r['id'] for r in result['rows']}
        self.assertNotIn(records[2]['id'],retained)
        self.assertIn(records[3]['id'],retained)
        later,calls=fixture(result,NOW+timedelta(seconds=1))
        self.assertEqual(calls,{post(6)})
        self.assertEqual(later['attempted'],1)

    def test_invalid_or_missing_metrics_keep_last_two_valid_snapshots(self):
        sample=dict(row(9),prev={'at':(NOW-4*HOUR).isoformat(),'views':10})
        for patch_data in ({'id':post(7)},{'author':{'screen_name':'other'}},
                           {'created_timestamp':0},{'views':False,'likes':-1}):
            result,_=fixture({'rows':[sample]},counts=patch_data)
            r=result['rows'][0]
            self.assertEqual((result['ok'],r['error']),(0,'ValueError'))
            self.assertEqual(r['cur'],sample['cur'])
            self.assertEqual(r['prev'],sample['prev'])

    def test_partial_counts_do_not_inherit_old_values(self):
        result,_=fixture({'rows':[row(1)]},counts={'likes':0,'views':None,
                                                 'bookmarks':-1,'retweets':'5'})
        self.assertEqual(result['ok'],1)
        r=result['rows'][0]
        self.assertEqual(r['cur'],dict(at=result['stamp'],likes=0,views=None,
                                       saves=None,reposts=None))
        self.assertEqual(r['prev']['views'],80)

    def test_same_second_rerun_does_not_count_previous_success_as_new(self):
        first,_=fixture({},posts=[post(4)])
        again,calls=fixture(first,posts=[post(4)])
        self.assertEqual((again['added'],again['attempted'],again['ok']),(0,0,0))
        self.assertFalse(calls)

    def test_blank_csv_counts_stay_unknown(self):
        source='原帖,指标读取 UTC,精读标题,浏览,点赞,收藏,转帖\n'
        source+=f'{pulse.address("Test",post(1))},{NOW.isoformat()},示例,55,0,,—\n'
        with patch.object(Path,'open',return_value=io.StringIO(source)):
            r=pulse.seed()[post(1)]
        self.assertEqual(r['cur'],dict(at=NOW.isoformat(),views=55,likes=0,
                                       saves=None,reposts=None))


if __name__=='__main__':
    unittest.main(verbosity=2)
