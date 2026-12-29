"""Regression checks on the manual refresh and X snapshot fallbacks. No network."""
import json
import unittest
from datetime import datetime,timedelta,timezone
from unittest.mock import patch

import front,front_pulse as pulse
NOW=datetime(2026,12,22,18,0,0,tzinfo=timezone.utc)
STAMP=NOW.isoformat()
ID=str((int((NOW-timedelta(hours=4)).timestamp()*1000)-1288834974657)<<22)
URL=pulse.address('sample',ID)

def counter(url):
    if not url.startswith('https://api.fxtwitter.com/'):return URL.encode()
    return json.dumps(dict(tweet=dict(id=ID,author={'screen_name':'sample'},
        created_timestamp=pulse.when(ID).timestamp(),views=44,likes=5))).encode()

def scan(old,now=NOW,fetch=counter):
    with patch.object(pulse,'seed',return_value={}):return pulse.scan(old,fetch,now)

def old():
    return dict(id=ID,url=URL,date=pulse.when(ID).isoformat(),first=STAMP,handle='sample',title='Example',
                prev={'at':(NOW-timedelta(hours=3)).isoformat(),'views':100},
                cur={'at':STAMP,'views':95},lastTry=STAMP,base=False)

def summary(p):
    stats={'n':1,'hit1':1}
    row={'change':'补充来源','kind':'论文','date':STAMP,'title':'Title','source':'Test','url':'https://example.org'}
    fake=dict(pulse=p,bge=dict(rows=[],stats=stats,stress_stats=stats),
              items=[row],picks=[],lib=dict(edition='2026-12-23',topics=[]))
    with patch.object(front,'data',return_value=fake):
        return front.brief(dict(stamp='2026-12-23T02:00:00+08:00',stats=[],live=1))

class TestExplicitUpdates(unittest.TestCase):
    def test_same_second(self):
        first=scan({});again=scan(first)
        self.assertEqual((first['readIds'],first['addedIds']),([ID],[ID]))
        self.assertEqual((again['readIds'],again['addedIds']),([],[]))
        self.assertFalse(front.current_x(again,'readIds',again['rows'][0]))
    def test_old_snapshot_with_negative_change(self):
        text=summary(dict(stamp=STAMP,rows=[old()]))
        self.assertIn('浏览 -5',text)
        self.assertIn('变更 1 条',text)
    def test_previous_result_not_counted_after_failure(self):
        p=dict(stamp=STAMP,rows=[old()],warning='fallback',
               stats=[dict(error='old index',url='https://example.org',day='old',label='test')])
        text=summary(p)
        self.assertIn('fallback',text);self.assertNotIn('浏览 -5',text);self.assertNotIn('old index',text)
    def test_count_failure_clears_in_new_round(self):
        def fail(url):
            if 'api.fxtwitter' in url:raise TimeoutError()
            return URL.encode()
        result=scan(dict(rows=[old()]),NOW+timedelta(hours=2),fail)
        self.assertEqual((result['readIds'],result['failedIds']),([],[ID]))
        self.assertIn('TimeoutError',summary(result))
        again=scan(result,NOW+timedelta(hours=3))
        self.assertEqual(again['failedIds'],[]);self.assertNotIn('TimeoutError',summary(again))
        self.assertIn('浏览 -51',summary(again))
    def test_counter_time_offsets(self):
        for at in ['2026-12-22T17:00:00Z','2026-12-23T01:00:00+08:00','2026-12-22T17:00:00']:
            v=old();v['cur']['at']=at
            self.assertEqual(pulse._queue({ID:v},NOW),([],[v]))
    def test_missing_views_not_filled_as_zero(self):
        v=old();v['cur']['views']=None
        text=summary(dict(stamp=STAMP,rows=[v]))
        self.assertNotIn('浏览 -100',text)

if __name__=='__main__':unittest.main()

