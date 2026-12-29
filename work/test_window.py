import json
from pathlib import Path
import unittest

from window import analyze


def row(opened='2026-12-01T10:00:00Z', merged='2026-12-01T11:00:00Z',
        released='2026-12-02T12:00:00Z'):
    return dict(repo='example/repo', opened=opened, merged=merged, released=released)


class WindowTests(unittest.TestCase):
    def test_partial_period(self):
        a = analyze([row()])['groups'][0]
        self.assertEqual(a['opened'][0]['rate'], .5)
        self.assertEqual(a['merged'][0]['expected'], .25)
        self.assertAlmostEqual(a['opened'][2]['rate'], 2 / 24)

    def test_threshold_and_condition(self):
        r1 = row(released='2026-12-02T10:00:00Z')
        a = analyze([r1])['groups'][0]
        self.assertEqual(a['opened'][0]['eligible'], 1)
        self.assertEqual(a['opened'][0]['rate'], 0)
        self.assertIsNone(a['merged'][0]['conditional'])
        mixed = analyze([r1, row()])['groups'][0]['merged'][0]
        self.assertEqual(mixed['rate'], .125)
        self.assertEqual(mixed['conditional'], .25)

    def test_cap(self):
        a = analyze([row(released='2026-12-20T12:00:00Z')])['groups'][0]
        self.assertTrue(all(v['rate'] == 1 for v in a['merged']))

    def test_bad_input(self):
        for rows in ([], [row(merged='2026-11-20T00:00:00Z')],
                     [row(opened='2026-12-01T00:00:00')], [dict(row(), state='CLOSED')],
                     [dict(row(), pr='1'), dict(row(), pr='1')]):
            with self.assertRaises(ValueError):
                analyze(rows)

    def test_observed_sample(self):
        data = json.loads(Path(__file__).with_name('benchmark.json').read_text(encoding='utf-8-sig'))
        g = analyze(data['rows'])['groups']
        self.assertEqual([c['n'] for c in g], [48, 16, 16, 16])
        self.assertEqual(g[0]['opened'][0]['eligible'], 45)
        self.assertEqual(g[0]['merged'][0]['eligible'], 38)
        for c in g:
            for field in ('opened', 'merged'):
                curve = [r['rate'] for r in c[field]]
                self.assertEqual(curve, sorted(curve, reverse=True))
            for a, b in zip(c['opened'], c['merged']):
                self.assertGreaterEqual(a['expected'], b['expected'])
        for field in ('opened', 'merged'):
            for i, slot in enumerate(g[0][field]):
                self.assertAlmostEqual(sum(c[field][i]['expected'] for c in g[1:]), slot['expected'])


if __name__ == '__main__':
    unittest.main()
