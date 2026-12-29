import unittest
from unittest.mock import patch
import insights as I, refresh, front
class TestAnalysis(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d=refresh.prior(refresh.OUT)
        cls.a=I.compute(cls.d)
    def test_rank(self):
        self.assertEqual(I.rank([3,3,1,2]),[3.5,3.5,1,2])
        self.assertIsNone(I.corr([1,1],[1,0]))
        self.assertAlmostEqual(I.corr([3,2,1],[1,2,3]),-1)
    def test_ties(self):
        self.assertAlmostEqual(I.head_hits([1,1,1,2],[0,1,0,2]),4/3)
        self.assertEqual(I.head_hits([2,1,0,0],[0,0,2,1]),0)
    def test_groups(self):
        a=self.a['source'];self.assertEqual(sum(t['live'] for t in a['groups']),self.d['live'])
        self.assertEqual(sum(t['n'] for t in a['rows']),a['n'])
        self.assertLessEqual(a['recent'],a['timed'])
        self.assertLessEqual(a['timed']+a['quoted'],a['n'])
    def test_window(self):
        t=self.a['journals'];self.assertEqual(t['n'],len(front.table('AI期刊论文数据.csv')))
        self.assertLess(t['fixed'],t['n'])
        for mode,rows in t['tests'].items():
            for r in rows:
                self.assertLessEqual(-1,r['interest']);self.assertLessEqual(r['interest'],1)
                self.assertLessEqual(r['top'],2);self.assertLessEqual(r['prior'],2)
    def test_no_stale(self):
        p=self.d['pulse']
        self.assertFalse(I.interactions({'pulse':dict(p,warning='timeout')})['rows'])
        self.assertFalse(I.interactions({'pulse':dict(p,readIds=[])})['rows'])
    def test_bad_counters(self):
        t='2026-12-22T03:00:00+00:00'
        r=dict(id='1',url='https://x.com/',handle='test',prev=dict(at='2026-12-22T01:00:00+00:00',saves=3,views=1),cur=dict(at=t,saves=1,views=10))
        def calc():return I.interactions({'pulse':dict(rows=[r],stamp=t)})['rows']
        self.assertEqual(calc()[0]['saves'],-2)
        for v in [1,0,None]:
            r['cur']['views']=v
            self.assertFalse(calc())
    def test_brief(self):
        self.assertIn('## 数据分析',front.brief(self.d))

