"""Offline evaluation of every recorded score. No model or network required."""
import unittest,collections
import bge_report as b
import bge_data as db

class DenseCheck(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d=db.read(b.SCORES);cls.s=b.summarize(cls.d)
    def test_counts(self):
        self.assertEqual((self.s['pairs'],self.s['dots']),(244520,272570))
        for k,(n,m,z) in dict(sec=(304,356,356),cal=(304,356,356),fb=(150,168,355),fa=(34,34,34),video=(12,143,143)).items():
            p=self.d[k];st=p['stats']
            self.assertEqual((len(p['items']),len(p['bank']),st['chunks']),(n,m,z))
            self.assertEqual(len({x['id'] for x in p['bank']}),m)
            self.assertEqual(len({x['id'] for x in p['items']}),n)
            self.assertEqual(len(p['scores']),n)
            self.assertTrue(all(len(row)==m for row in p['scores']))
            self.assertEqual((st['pairs'],st['dots']),(n*m,n*z))
            self.assertTrue(all(y>0 for y in st['chunk_counts']))
            self.assertLess(st['err'],2e-5)
    def test_independent_ranks(self):
        for row in self.s['methods'][:-1]:
            k=row['id'];p=self.d[k]
            anchors={c['id']:i for i,c in enumerate(p['bank'])};lo=[];hi=[]
            for q,v in zip(p['items'],p['scores']):
                indexes=[anchors[t] for t in q['gold']]
                # Count how many scores precede each target, without sorting.
                rank=[1+sum(s>v[j] or (s==v[j] and i<j) for i,s in enumerate(v))for j in indexes]
                lo.append(min(rank));hi.append(max(rank))
            self.assertEqual(row['hit1'],lo.count(1))
            self.assertEqual(row['hit5'],sum(i<=5 for i in lo))
            self.assertEqual(row['all5'],sum(i<=5 for i in hi))
            self.assertAlmostEqual(row['mrr'],sum(1/i for i in lo)/len(lo),places=5)
    def test_record_alignment(self):
        for key,fun in [('sec',db.sec),('cal',db.calendar_sec),('video',db.videos)]:
            candidates,qs=fun()
            self.assertTrue(self.d[key]['bank']==candidates)
            self.assertTrue(self.d[key]['items']==qs)
        q=self.d['cal']['items'];c={x['id']:x for x in self.d['cal']['bank']}
        for x in q:
            refs=[c[i] for i in x['gold']]
            self.assertEqual(x['answer'],refs[0]['val']-sum(z['val'] for z in refs[1:]))
        self.assertEqual(collections.Counter(len(x['gold'])for x in q),{1:196,2:108})
        self.assertEqual(collections.Counter(x['year'] for x in q),{2022:64,2023:64,2024:64,2025:64,2026:48})
    def test_documents(self):
        qa=db.read(db.BASE/'sec_audit9.json')
        pool={(x['ticker'],x['period']):x for x in db.read(db.BASE/'panel8.json')}
        self.assertEqual(len(qa),5)
        for record in qa:
            facts=pool[record['ticker'],record['period']]
            for j,k in enumerate(('fy','first9')):
                for metric,x in record[k]['fields'].items():
                    self.assertEqual(facts['refs'][metric][j]['v'],x['value'])
                    self.assertTrue(x['verified'])
    def test_published_files(self):
        self.assertTrue(self.s==db.read(b.SUM))
        self.assertTrue(b.REPORT.read_text(encoding='utf8')==b.render(self.d,self.s))
        for p,raw in b.export(self.d,self.s).items():self.assertTrue(p.read_bytes()==raw,p.name)
if __name__=='__main__':unittest.main()
