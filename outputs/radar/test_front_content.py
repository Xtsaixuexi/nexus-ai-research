"""Reproducibility checks on the bundled offline material and optional topic scan."""
import unittest
import math
from collections import Counter
import front,refresh
class TestDesk(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.snap=refresh.prior(refresh.OUT)
        cls.d=front.data(cls.snap)
    def test_identity(self):
        d=self.d;xs=d['items']
        self.assertEqual(len(set(i['key']for i in xs)),len(xs))
        self.assertEqual(d['live'],sum(i['live']for i in xs))
        self.assertTrue(all(not i['recent'] for i in xs if i['kind']=='X 线索'))
    def test_static_ranking(self):
        b=self.d['bge'];ids=[r['id'] for r in b['rows']]
        self.assertEqual(len(ids),len(set(ids)))
        self.assertEqual([r['gold']for r in b['queries']],[r['gold']for r in b['stress']])
        for group,key in [('queries','stats'),('stress','stress_stats')]:
            rr=[]
            for item in b[group]:
                scores=item['scores']
                self.assertEqual(len(scores),len(ids))
                self.assertTrue(all(-1.00001<=x<=1.00001 for x in scores))
                rank=sorted(range(len(ids)),key=lambda i:-scores[i]).index(ids.index(item['gold']))+1
                self.assertEqual(rank,item['rank']);rr.append(rank)
            self.assertEqual(sum(k==1 for k in rr),b[key]['hit1'])
            self.assertEqual(sum(k<=5 for k in rr),b[key]['hit5'])
            self.assertAlmostEqual(sum(1/k for k in rr)/len(rr),b[key]['mrr'],6)
    def test_scope(self):
        d=self.d;L=d['lib'];xid={i['id']for i in d['pulse']['rows']}
        self.assertTrue(all(refresh.safeurl(r['url']) and set(r['links'])<=xid for r in L['refs']))
        self.assertTrue(all(refresh.safeurl(r['post']) and r['id']in r['post'] for r in L['extra']))
        refs={r['id']for r in L['refs']};topics={t['id']for t in L['topics']}
        for v in L['questions']:
            self.assertIn(v['ref'],refs);self.assertIn(v['group'],topics)
            self.assertGreater(v['due'],'2027-01-10')
        self.assertEqual({x for t in L['topics']for x in t['refs']},refs)
    def test_topics(self):
        d=self.d
        self.assertEqual(front.suggestions(dict(self.snap,stamp='1900-01-01')),[])
        for r in d['matches']:
            vals=[v['score'] for v in r['hits']]
            self.assertEqual(sorted(vals,reverse=True),vals)
            self.assertTrue(all(math.isfinite(i) for i in vals))
        audit=d['lib']['triage']
        self.assertTrue(all(v==3 for v in Counter(x['topic']for x in audit['items']).values()))
        if audit['stamp']==d['stamp'] and d['matches']:
            for t in d['matches']:
                for x,y in zip(t['hits'],[j for j in audit['items']if j['topic']==t['id']]):
                    self.assertEqual(x['url'],y['url'])
    def test_panel(self):
        for rows in self.d['panel'].values():
            for i,r in enumerate(rows):
                if i<12:self.assertNotIn('actual',r);continue
                self.assertLess(r['cut'],r['asof'])
                def up(n):
                    a,b=rows[n],rows[n-1]
                    return int(a['cash']*b['sales']>b['cash']*a['sales'])
                self.assertEqual([r['actual'],r['season'],r['momentum']],[up(i),up(i-4),up(i-1)])
    def test_untrusted_text(self):
        payload='</script><script>invalid</script>'
        d=dict(self.snap,items=[dict(self.snap['items'][0],title=payload)]+self.snap['items'][1:],stamp='2000-01-01T01:00:00+08:00')
        self.assertNotIn(payload,front.render(d))

