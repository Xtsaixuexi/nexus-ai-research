"""Offline regression and integrity checks for the journal release."""
import unittest, json
from collections import Counter
from datetime import date
from pathlib import Path
import paper_lab as pl
import refresh as r

class PaperTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d=pl.snapshot()
        cls.byid={x['id']:x for x in cls.d['papers']}
        cls.t={x['id']:x for x in cls.d['talks']}
    def test_snapshot(self):
        d=self.d
        self.assertTrue(pl.BOARD.read_text(encoding='utf8')==pl.render(d),'论文页面与代码不一致')
        for f,data in pl.exports(d).items():
            self.assertTrue(f.read_bytes()==data,f.name)
        self.assertTrue(d['catalog']==pl.SOURCES and d['patterns']==pl.RULES)
        raw=r.load('interviews.json');value=r.load('value.json')
        self.assertEqual(set(self.t),{t['id'] for t in raw['entries']})
        for t in raw['entries']:
            self.assertEqual(self.t[t['id']]['date'],t['date'])
            self.assertEqual(self.t[t['id']]['topic'],value['ratings'][t['id']][0])
    def test_coverage(self):
        d=self.d
        self.assertEqual(len(d['catalog']),13)
        self.assertEqual(len(d['audit']),65)
        self.assertEqual(len(self.byid),len(d['papers']))
        self.assertEqual(len({(x['code'],x['year']) for x in d['audit']}),65)
        c=Counter();hit=Counter();known=Counter()
        for p in d['papers']:
            k=p['code'],int(p['date'][:4])
            c[k]+=1
            known[k]+=int(p['cites'] is not None)
            hit[k]+=bool(p['tags'])
            self.assertTrue(set(p['tags'])<=set(d['topics']))
            self.assertTrue(bool(p['title']) and bool(p['authors']) and r.safeurl(p['url']),p['id'])
            self.assertEqual(p['pct'] is None,p['cites'] is None)
            if p['pct'] is not None:self.assertTrue(0<=p['pct']<=100)
        for a in d['audit']:
            k=a['code'],a['year']
            self.assertEqual((a['kept'],a['matched'],a['cites']),(c[k],hit[k],known[k]))
            self.assertEqual(sum(a['reason'].values()),a['unique'])
            self.assertEqual(a['total'],a['unique'])
            self.assertGreater(a['kept'],0)
            self.assertTrue(r.safeurl(a['url']))
    def test_breadth(self):
        import csv, io
        buf=pl.exports(self.d)[pl.BASE.parent/'技术方向逐刊分布.csv']
        rows=list(csv.reader(io.StringIO(buf.decode('utf-8-sig'))))[1:]
        self.assertEqual(len(rows),400)
        for t in self.d['tests']:
            for k,_,a,b in t['points']:
                for y,val in ((t['year'],a),(t['year']+1,b)):
                    rs=[r for r in rows if r[0]==self.d['topics'][k] and int(r[1])==y]
                    self.assertEqual(len(rs),10)
                    self.assertAlmostEqual(sum(int(r[4])/int(r[5])*10 for r in rs),val,places=5)
    def test_cases(self):
        self.assertTrue(self.d['cases']==[pl.chronology(c,self.t[c['episode']]) for c in r.load('journal_cases.json')])
        for c in self.d['cases']:
            self.assertTrue((c['doi'] or c['link']) in self.byid,c['episode'])
            for k in ('link','prior_url'):
                if c[k]:self.assertTrue(r.safeurl(c[k]))
            if c.get('context'):self.assertTrue(r.safeurl(c['context'][3]))
        a=next(c for c in self.d['cases'] if c['alias']=='AlphaProof')
        self.assertEqual((a['pubGap'],a['earlyGap']),(363,-112))
        b=next(c for c in self.d['cases'] if c['alias']=='PaLM')
        self.assertIsNone(b['pubGap'])
    def test_edges(self):
        es=self.d['edges']
        self.assertTrue(es==r.load('cited7.json') and len(es)>0)
        self.assertEqual(len({(x['from_doi'],x['to_doi']) for x in es}),len(es))
        for x in es:
            self.assertTrue(x['from_doi'] in self.byid)
            self.assertTrue(r.safeurl(x['url']) and x['cue'] and x['why'] and x['limit'])
            self.assertLess(date.fromisoformat(x['from_date']),date.fromisoformat(x['to_date']))
    def test_window(self):
        d=self.d
        self.assertEqual(pl.rankcorr([3,3,1],[9,9,0]),1.0)
        self.assertIsNone(pl.rankcorr([1,1],[3,2]))
        self.assertTrue(d['tests']==pl.analysis(d['papers'],d['talks']))
        for t in d['tests']:
            self.assertEqual(len(t['points']),8)
            self.assertEqual(sum(x[1] for x in t['points']),sum(x['date'][:4]==str(t['year']) for x in self.t.values()))
        compact=[{k:v for k,v in p.items() if k in ('code','date','tags')} for p in d['papers']]
        self.assertTrue(d['tests']==pl.analysis(compact,d['talks']))
if __name__=='__main__':unittest.main()

