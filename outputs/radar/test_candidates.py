"""Offline regression tests for episode identity and unverified leads."""
import unittest
from copy import deepcopy
import candidates


Y = 'https://www.youtube.com/watch?v=K-7ml6dpVJo'
T = 'How Devin Hit $1.3B in Two Years with Scott Wu'
A = dict(id='scott', show='No Priors', guests=['scott'], date='2026-12-10',
         url='https://podcasts.apple.com/us/podcast/show/id123?i=456', alt=Y+'&t=367s')


def row(**kw):
    return dict(dict(title=T, source='No Priors · YouTube', date='2026-12-12',
                     url=Y, kind='视频', extra='YouTube'), **kw)


def build(*items, entries=(A,)):
    state = dict(stamp='2026-12-21T22:00:00+08:00', items=list(items))
    arch = dict(entries=list(entries), names={'scott': 'Scott Wu'})
    before = deepcopy((state, arch))
    result = candidates.build(state, arch)
    assert (state, arch) == before
    return result


class CandidateTests(unittest.TestCase):
    def test_ids_are_scoped_to_episode(self):
        r = build(row(), row(url='https://youtu.be/K-7ml6dpVJo?t=1'),
                  row(kind='播客', url='https://podcasts.apple.com/fr/podcast/x/id123?i=456'))
        self.assertEqual(len(r), 1)
        self.assertEqual(r[0]['match'], 'scott')
        self.assertTrue(r[0]['alt'])
        self.assertEqual(candidates.key('https://lexfridman.com/guest-transcript/'),
                         candidates.key('https://lexfridman.com/guest/?utm_source=rss'))
        self.assertNotEqual(candidates.key(A['url']), candidates.key(A['url'] + '7'))

    def test_same_person_or_same_title_does_not_prove_identity(self):
        r = build(row(title='Interview with Scott Wu', url='https://example.com/a'),
                  row(url='https://example.com/b'))
        self.assertEqual(len(r), 2)
        self.assertTrue(all(not x['match'] and '可能' in x['hint'] for x in r))

    def test_annual_recap_and_shared_link(self):
        r = build(row(), entries=[dict(A, date='2026-07-10')])
        self.assertFalse(r[0]['match'])
        self.assertIn('回顾', r[0]['hint'])
        self.assertFalse(build(row(), entries=[A, dict(A, id='other')])[0]['match'])
        self.assertFalse(candidates.key('https://twimlai.com/podcast/twimlai/'))

    def test_cross_format_grouping_is_conservative_and_order_independent(self):
        a = row()
        b = row(kind='播客', source='No Priors · 播客', url='https://example.com/audio',
                date='2026-12-10', extract=dict(summary='官方节目简介'))
        r = build(a, b)
        self.assertEqual(r, build(b, a))
        self.assertEqual(len(r), 1)
        self.assertEqual(r[0]['alt'], b['url'])
        self.assertIn('待核', r[0]['hint'])
        self.assertIn('官方节目简介', r[0]['summary'])
        for override in (dict(source='Other'), dict(date='2026-12-01'), dict(title='Other show')):
            self.assertEqual(len(build(a, dict(b, **override))), 2)

    def test_video_and_date_filters(self):
        self.assertFalse(candidates.build({}, {}))
        for kw in (dict(extra='YouTube 短片'), dict(title='AI clips'), dict(date='2026-09-22'),
                   dict(date='2026-12-22'), dict(date=''), dict(kind='X 线索'),
                   dict(url='javascript:bad'), dict(url='https://youtube.com/shorts/K-7ml6dpVJo'),
                   dict(url='https://example.com/tutorial', source='DeepMind', title='How to with Lyria')):
            with self.subTest(kw=kw):
                self.assertEqual(build(row(**kw)), [])
        r = build(row(date='2026-09-23', source='PyTorch', title='Release Q&A'))
        self.assertEqual(len(r), 1)
        self.assertTrue(set('title source date url extra summary kind match hint alt'.split()) <= r[0].keys())


if __name__ == '__main__':
    unittest.main()
