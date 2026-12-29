"""Offline integration tests for the manual reader. Run python -B test_pipeline.py."""
import copy
import json
import sys
import unittest
from datetime import datetime, timedelta
from pathlib import Path
from unittest.mock import Mock, patch

HERE = Path(__file__).resolve().parent
for folder in (HERE, HERE.parent, HERE / 'v2' / 'radar'):
    if all((folder / name).is_file() for name in ('refresh.py', 'evidence.py', 'lifecycle.py')):
        sys.path.insert(0, str(folder))
        break

import evidence
import lifecycle
import refresh as app


NOW = datetime(2026, 12, 21, 13, 0, tzinfo=app.TZ)
STAMP = NOW.isoformat(timespec='seconds')


def sample(path='intro', days=0, **overrides):
    row = dict(url='https://example.org/' + path, source='Example',
               title='Graphiti', kind='博客', topic='记忆与图谱',
               date=(NOW.date() - timedelta(days=days)).isoformat())
    return {**row, **overrides}


def read_state(page):
    handle = Mock()
    handle.exists.return_value = True
    handle.read_text.return_value = page
    return app.prior(handle)


class MergeTests(unittest.TestCase):
    def test_date_precision_and_local_midnight(self):
        plain = app.tidy(sample(date='2026-12-20'), NOW)
        self.assertEqual(plain['date'], '2026-12-20')
        iso = app.tidy(sample(date='2026-12-20T16:01:23Z'), NOW)
        self.assertEqual(iso['date'], '2026-12-21T00:01:23+08:00')
        self.assertIsNone(app.tidy(sample(date='2026-12-21T06:10:00Z'), NOW))
        self.assertIsNone(app.tidy(sample(days=-1), NOW))

    def test_keys_strip_trackers_keep_distinct_queries(self):
        base = app.key(sample('story?id=45'))
        self.assertEqual(base, app.key(sample('story/?utm_medium=social&id=45#abc')))
        self.assertNotEqual(base, app.key(sample('story?id=46')))
        self.assertNotEqual(base, app.key(sample('story')))

    def test_status_id_ends_on_a_path_boundary(self):
        post = 'https://x.com/example/status/1234'
        self.assertEqual(app.key(sample(url=post)), 'x:1234')
        self.assertEqual(app.key(sample(url=post + '/photo/1')), 'x:1234')
        self.assertNotEqual(app.key(sample(url=post + 'abcd')), 'x:1234')

    def test_blank_title_is_rejected_before_counters(self):
        for value in (None, '', '  ', '\t\n', '　'):
            with self.subTest(title=value):
                self.assertIsNone(app.tidy(sample(title=value), NOW))

    def test_paper_ids_merge_with_order_independent_attribution(self):
        arxiv = sample(url='https://arxiv.org/abs/2601.12345v2', kind='论文',
                       source='arXiv · cs.CL', title='Graphiti paper', days=1)
        hf = sample(url='https://huggingface.co/papers/2601.12345', kind='论文',
                    source='Hugging Face', extra='GitHub getzep/graphiti')
        self.assertEqual(app.key(hf), app.key(sample(url='https://arxiv.org/pdf/2601.12345v2.pdf')))
        rows = app.combine([hf, arxiv, hf], [], {}, NOW)
        self.assertEqual(rows, app.combine([arxiv, hf], [], {}, NOW))
        self.assertEqual(rows['live'], 1)
        item, = rows['items']
        self.assertEqual(item['title'], arxiv['title'])
        self.assertEqual(item['paper'], '2601.12345')
        self.assertEqual(item['repo'], 'https://github.com/getzep/graphiti')
        self.assertEqual({c['source'] for c in item['citations']}, {arxiv['source'], hf['source']})
        self.assertEqual(item['change'], '')

    def test_x_posts_merge_by_id_but_keep_public_citations(self):
        a = sample(kind='X 线索', source='栏目 A', ref='https://example.org/story',
                   url='https://twitter.com/name/status/1200099?s=20')
        b = sample(kind='X 线索', source='栏目 B', ref='https://example.net/other',
                   url='https://x.com/renamed/status/1200099')
        first = app.combine([a], [], {}, NOW)
        second = app.combine([b, b], [], first, NOW + timedelta(hours=1))
        third = app.combine([a, b], [], second, NOW + timedelta(hours=2))
        item, = second['items']
        self.assertEqual(item['change'], '补充来源')
        self.assertEqual(item['first'], STAMP)
        self.assertEqual({c['ref'] for c in item['citations']}, {a['ref'], b['ref']})
        self.assertEqual(third['items'][0]['change'], '')
        self.assertEqual(len(third['items'][0]['citations']), 2)
        self.assertFalse(third['themes'])

    def test_changed_rows_stale_rows_and_run_counters(self):
        base = app.combine([sample(), sample('other')], [], {}, NOW)
        saved = copy.deepcopy(base)
        latest = app.combine([sample(title='Graphiti v2'), sample('new')], [], base,
                             NOW + timedelta(hours=1))
        self.assertEqual(base, saved)
        self.assertEqual(latest['previous'], STAMP)
        self.assertEqual(latest['live'], 2)
        by_id = {x['url'].split('/')[-1]: x for x in latest['items']}
        self.assertEqual(by_id['intro']['before']['title'], 'Graphiti')
        self.assertEqual(by_id['intro']['change'], '变更')
        self.assertEqual(by_id['other']['seen'], STAMP)
        self.assertEqual(by_id['other']['change'], '')
        self.assertEqual(by_id['new']['change'], '新增')
        run = latest['runs'][-1]
        self.assertEqual((run['count'], run['added'], run['changed']), (2, 1, 1))

    def test_expiry_uses_last_observation_and_history_cap(self):
        base = app.combine([sample(days=100)], [], {}, NOW)
        base['runs'] = [dict(stamp=str(i)) for i in range(60)]
        latest = app.combine([sample('other')], [], base, NOW + timedelta(days=89))
        self.assertEqual(len(latest['items']), 2)
        self.assertEqual(len(latest['runs']), 60)
        self.assertEqual(latest['runs'][0]['stamp'], '1')
        final = app.combine([sample('other')], [], latest, NOW + timedelta(days=90))
        self.assertEqual([x['url'] for x in final['items']], [sample('other')['url']])

    def test_invalid_rows_are_accounted_for(self):
        bad = [sample(url='http://example.org/'), sample(date='unknown'), sample(days=-1)]
        stat = dict(source='Example', group='测试', count=len(bad) + 1, error='')
        data = app.combine([*bad, sample()], [stat], {}, NOW)
        self.assertEqual(data['live'], 1)
        self.assertEqual(data['stats'][0]['count'], 1)
        self.assertTrue(data['stats'][0]['error'])
        self.assertEqual(data['runs'][-1]['fail'], 1)
        with self.assertRaises(RuntimeError):
            app.combine(bad, [], data, NOW + timedelta(hours=1))


class EvidenceTests(unittest.TestCase):
    def test_github_root_is_not_an_owner(self):
        for suffix in ['', '/', '?q=graphiti']:
            row = sample(url='https://github.com' + suffix)
            self.assertEqual(evidence.publisher(row), 'github.com')
        row = sample(url='https://github.com/openai/project', ref='https://github.com/mli/paper-reading')
        self.assertEqual(evidence.publisher(row), 'Boson / 李沐')

    def test_unrelated_names_do_not_count_as_publishers(self):
        for host in ['github.com/openai-labs-demo/repo', 'openai.com.example.org',
                     'fakeopenai.com', 'www.openai-news.example.net']:
            with self.subTest(host=host):
                row = sample(url='https://' + host, source='OpenAI')
                self.assertNotEqual(evidence.publisher(row), 'OpenAI')
        for host, label in [
            ('github.com/OpenAI/openai-agents-python', 'OpenAI'),
            ('openai.com/news/', 'OpenAI'), ('engineering.fb.com/', 'Meta'),
            ('deepmind.google/blog/', 'Google'), ('www.boson.ai/blog', 'Boson / 李沐'),
        ]:
            with self.subTest(host=host):
                self.assertEqual(evidence.publisher(sample(url='https://' + host)), label)

    def test_seven_and_thirty_calendar_days(self):
        items = [sample(str(age), age, seen=STAMP, change='') for age in (-1, 0, 6, 7, 29, 30)]
        report = evidence.index(dict(stamp=STAMP, items=items))
        mem = next(theme for theme in report if theme['code'] == 'MEM')
        self.assertEqual(sorted(x['age'] for x in mem['pool']), [0, 6, 7, 29])
        self.assertEqual(mem['days'], [1, 0, 0, 0, 0, 0, 1])
        self.assertEqual(mem['count'], 2)
        self.assertTrue(all(items[m['i']]['title'] == m['word'] for m in mem['pool']))

    def test_same_publisher_is_one_group_across_media(self):
        rows = [sample(title='V-JEPA', kind='PR', url='https://github.com/facebookresearch/vjepa2/pull/7'),
                sample(title='V-JEPA', kind='议题', url='https://github.com/facebookresearch/vjepa2/issues/8'),
                sample(title='V-JEPA', kind='视频', url='https://www.youtube.com/watch?v=test', source='AI at Meta'),
                sample(title='V-JEPA', kind='X 线索', url='https://x.com/other/status/789')]
        result = app.combine(rows, [], {}, NOW)
        world = next(theme for theme in result['themes'] if theme['code'] == 'WORLD')
        self.assertEqual((world['count'], world['groups'], world['types']), (3, 1, 2))
        self.assertEqual({m['org'] for m in world['pool']}, {'Meta'})
        self.assertEqual({m['type'] for m in world['pool']}, {'提案与反馈', '视频'})

    def test_editorial_metadata_does_not_create_hits(self):
        row = sample(title='Weekly digest', topic='长期记忆', extra='Graphiti', note='Meta V-JEPA')
        result = app.combine([row], [], {}, NOW)
        self.assertEqual(result['themes'], [])


class PageTests(unittest.TestCase):
    def test_untrusted_json_round_trip_and_template_integrity(self):
        title = '中文 </script><script>dummy()</script> & " @@STATE@@ @@LIBRARY@@'
        data = app.combine([sample(title=title)], [], {}, NOW)
        packed = app.pack(data)
        self.assertEqual(data, json.loads(packed))
        self.assertFalse(any(ch in packed for ch in '<>&'))
        page = app.render(data)
        self.assertNotIn('<script>dummy()</script>', page)
        self.assertEqual(read_state(page), data)
        marker = '<script id="lib" type="application/json">'
        self.assertEqual(page.count(marker), 1)
        lib = json.loads(page.split(marker, 1)[1].split('</script>', 1)[0])
        self.assertIn('network', lib)
        self.assertTrue(lib['cases'])
        self.assertTrue(lib['bench'])
        self.assertTrue(lib['window'])
        self.assertEqual(page.count('\nnxStart()\n'), 1)

    def test_untrusted_links_and_outbound_host_filter(self):
        for url in ['javascript:void(0)', 'https://account@example.org/', 'https://bad host/', 'file:///x']:
            with self.subTest(url=url):
                self.assertIsNone(app.tidy(sample(url=url), NOW))
                self.assertNotIn('ref', app.tidy(sample(ref=url), NOW))
        with patch.object(app, 'HOSTS', {'github.com'}, create=True):
            app.check('https://github.com/team/repo')
            with self.assertRaises(ValueError):
                app.check('https://github.com.example.org/')

    def test_concurrent_refresh_does_not_replace_newer_snapshot(self):
        output = Mock()
        pending = output.with_suffix.return_value
        pending.exists.return_value = True
        output.exists.return_value = True
        output.read_text.side_effect = [app.render({}), app.render(dict(stamp='newer'))]
        pending.read_text.side_effect = lambda **kw: pending.write_text.call_args.args[0]
        rows = [sample(date='2020-01-01')]
        with patch('catalog.build',return_value=dict(rows=[],stats=[])), patch.object(app, 'OUT', output), patch.object(app, 'collect', return_value=(rows, [])), \
                patch.object(lifecycle, 'collect', return_value=dict(records=[{}])), patch('builtins.print'):
            with self.assertRaises(RuntimeError):
                app.run()
        pending.write_text.assert_called_once()
        pending.replace.assert_not_called()
        output.write_text.assert_not_called()


if __name__ == '__main__':
    unittest.main(verbosity=2)

