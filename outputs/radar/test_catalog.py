import csv, io, unittest
from datetime import datetime
import catalog, interviews, refresh, video_index

class TestIndex(unittest.TestCase):
    def setUp(self):
        self.stamp=datetime.fromisoformat('2026-12-21T22:00:00+08:00')
        self.spec=dict(source='Test · 播客',match='Test',url='https://example.org/',feed='https://example.org/rss')
    def test_range(self):
        def item(y,link,seconds=601):
            return f'<item><title>{y}</title><link>https://example.org/{link}</link><duration>{seconds}</duration><pubDate>{y}-01-01T12:00:00Z</pubDate></item>'
        data=('<rss><channel><title>Test</title>'+item(2021,'old')+item(2022,'a')+item(2023,'a')+item(2026,'b')+item(2026,'short',599)+item(2027,'new')+'</channel></rss>').encode()
        rows=catalog.build([self.spec],lambda _:data,self.stamp)
        self.assertEqual([x[0] for x in rows['rows']],['2026-01-01','2022-01-01'])
        after=catalog.build([self.spec],lambda _:b'bad',self.stamp,rows)
        self.assertEqual(rows['rows'],after['rows'])
        self.assertTrue(after['stats'][0][2])
    def test_snapshot(self):
        d=refresh.prior(refresh.OUT)['programs']
        self.assertEqual(len(d['rows']),len(set(t[3] for t in d['rows'])))
        self.assertTrue(all(refresh.safeurl(x[3]) and '2022-01-01'<=x[0]<=d['asof'][:10] for x in d['rows']))
    def test_export(self):
        talks=interviews.data()['entries']
        self.assertTrue(all(any(x['date'].startswith(f'{y}-{m:02}') for x in talks) for y in range(2022,2027) for m in range(1,13)))
        rows=list(csv.DictReader(io.StringIO(video_index.csv_string())))
        self.assertEqual({x['档案编号'] for x in rows},{x['id'] for x in talks if x['videos']})
        self.assertTrue(all(refresh.safeurl(x['直接观看']) for x in rows))
        self.assertTrue(all(x['音频备用'] for x in rows if '待核' in x['核对状态']))
        self.assertEqual(sum(x['档案编号']=='li' for x in rows),1)
        self.assertEqual(next(x['日期'] for x in rows if x['档案编号']=='li'),'2024-10-25')

