import unittest,struct
from pathlib import Path
import finance as f,filing_quiz as q,refresh as r
class DeskTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.d=f.payload()
    def test_finance(self):
        self.assertTrue(f.render(self.d)==f.FILE.read_text(encoding='utf8'))
        for path,b in {**f.exports(self.d),**q.files()}.items():
            self.assertTrue(path.read_bytes()==b,path.name)
    def test_videos(self):
        d=self.d;episodes=d['episodes']
        self.assertEqual((len(episodes),sum(bool(x['links']) for x in episodes)),(143,126))
        urls=[u for x in episodes for _,u in x['links']]
        self.assertEqual(len(urls),130);self.assertEqual(len(set(urls)),130)
        self.assertTrue(all(r.safeurl(x) for x in urls))
        self.assertTrue(all(r.safeurl(x['source']) for x in episodes))
        for x in d['cards']:
            self.assertTrue(x['url'] in dict(next(a for a in episodes if a['id']==x['key'])['links']).values())
            self.assertTrue(3<=len(x['shots'])<=6)
            self.assertTrue(x['pure'])
            self.assertTrue(all(x['sec']<=z['fromSec']<=z['toSec']<=x['sec']+30 for z in x['shots']))
            self.assertEqual(len(set(z['frame'] for z in x['shots'])),len(x['shots']))
            self.assertEqual(x['lines'],[s['caption'] for s in x['shots']])
            p=f.ROOT/'金融访谈叠屏'/x['file']
            with p.open('rb') as file:self.assertEqual(struct.unpack('>II',file.read(24)[16:24]),(1080,1440))
    def test_panel(self):
        d=self.d
        self.assertEqual(len({(t['ticker'],t['period'])for t in d['panel']}),76)
        for t in d['panel']:
            self.assertTrue(t['end']<=t['filed']<='2026-12-22')
            for k,v in t['refs'].items():
                self.assertEqual(t[k],v[0]['v']-sum(x['v'] for x in v[1:]))
                self.assertTrue(t['filed']==v[0]['filed'])
                self.assertTrue(all(u['url'].startswith('https://www.sec.gov/Archives/') for u in v))
                if len(v)>1:
                    self.assertEqual(v[0]['start'],v[1]['start'])
                    self.assertLess(v[1]['end'],v[0]['end'])
                    self.assertLess(v[1]['filed'],v[0]['filed'])
    def test_quiz(self):
        xs=q.questions()
        self.assertEqual(len(xs),112)
        self.assertEqual(sum(x[7]=='未披露' for x in xs),32)
        self.assertTrue(all(not x[8] and not x[9] for x in xs if x[7]=='未披露'))
        self.assertEqual(q.score(f.ROOT/'时点测试答案.csv')['strict'],112)
        self.assertEqual(q.score(f.ROOT/'时点测试题.csv')['strict'],0)
    def test_experiment(self):
        b=self.d['lab']
        self.assertEqual([m.get('hit5') for m in b['methods']],[138,236,122,11,None])
        self.assertTrue(all(0<=m['all5']<=m['hit5']<=m['n'] for m in b['methods'] if 'hit5' in m))
        self.assertEqual(len(self.d['studies']),12)
        self.assertTrue(all(r.safeurl(t['url']) for t in self.d['studies']))
if __name__=='__main__':unittest.main()

