"""Offline checks for editorial provenance, matching and suggested comparisons."""
import csv
import unittest
from copy import deepcopy
from datetime import datetime, timedelta
from unittest.mock import patch
from urllib.parse import urlsplit

import curation
import refresh
import weave


STAMP = '2026-12-21T17:00:00+08:00'


def item(url, title, kind='博客', days=0, **fields):
    day = (datetime.fromisoformat(STAMP).date() - timedelta(days=days)).isoformat()
    return dict(dict(url=url, title=title, kind=kind, source='样本', date=day,
                     seen=STAMP, change=''), **fields)


def index(*rows, chapters=(), network=None):
    if network is None:
        network = dict(edges=[], talks=[])
    return weave.build(dict(stamp=STAMP, items=list(rows)), network, chapters)


def csv_rows(name):
    with (curation.ROOT / name).open(encoding='utf-8-sig', newline='') as reader:
        return list(csv.DictReader(reader))


class EditorialTests(unittest.TestCase):
    def test_contacts_and_talks_loaded_from_original_tables(self):
        graph = curation.build()
        contacts = {r['名称']: r for r in csv_rows('AI关注清单.csv')}
        talks = {r['问题']: r for r in csv_rows('公开交流记录.csv')}
        nodes = {n['id']: n for n in graph['nodes']}
        self.assertEqual(len(nodes), len(graph['nodes']))
        self.assertEqual(nodes['mu']['contact'], contacts['李沐 · Mu Li'])
        self.assertEqual(nodes['meta']['contact'], contacts['AI at Meta'])
        self.assertIn('候选', nodes['mu']['contact']['关注重点'])
        for n in nodes.values():
            if n['contact']:
                self.assertEqual(contacts[n['contact']['名称']], n['contact'])
        self.assertEqual(set(talks), {t['问题'] for t in graph['talks']})
        for t in graph['talks']:
            self.assertEqual(t['日期'], talks[t['问题']]['日期'])
            for label, url in t['refs']:
                self.assertIn(label + ' ' + url, talks[t['问题']]['资料及链接'])

    def test_sorting_tables_and_reordering_links_preserves_evidence(self):
        graph = curation.build()

        def sorted_table(name):
            rows = csv_rows(name)[::-1]
            for row in rows:
                if '资料及链接' in row:
                    row['资料及链接'] = ' | '.join(row['资料及链接'].split(' | ')[::-1])
            return rows

        with patch.object(curation, 'table', side_effect=sorted_table):
            after = curation.build()
        self.assertEqual(graph['nodes'], after['nodes'])
        self.assertEqual(graph['edges'], after['edges'])

    def test_missing_duplicate_or_invalid_evidence_fails_closed(self):
        for name, error in [('AI关注清单.csv', 'missing'), ('公开交流记录.csv', 'duplicate'),
                            ('公开交流记录.csv', 'bad link'), ('公开交流记录.csv', 'wrong label')]:
            with self.subTest(name=name, error=error):
                def changed_table(path):
                    rows = csv_rows(path)
                    if path == name:
                        if error == 'missing':
                            rows = [r for r in rows if r['名称'] != 'AI at Meta']
                        elif error == 'duplicate':
                            rows += rows[:1]
                        else:
                            row = next(r for r in rows if '五期目录 ' in r['资料及链接'])
                            replacement = '五期目录 javascript:xyz' if error == 'bad link' else '无关资料 https://'
                            row['资料及链接'] = row['资料及链接'].replace('五期目录 https://', replacement)
                    return rows

                with patch.object(curation, 'table', side_effect=changed_table):
                    with self.assertRaises(ValueError):
                        curation.build()

    def test_claims_have_sources_without_inventing_personal_contact(self):
        graph = curation.build()
        ids = {n['id'] for n in graph['nodes']}
        self.assertTrue(graph['edges'])
        for edge in graph['edges']:
            ends = {edge['a'], edge['b']}
            self.assertEqual(len(ends), 2)
            self.assertTrue(ends <= ids)
            self.assertTrue(all(edge[k].strip() for k in ('verb', 'claim', 'label')))
            link = urlsplit(edge['url'])
            self.assertEqual(link.scheme, 'https')
            self.assertTrue(link.hostname)
            self.assertNotIn(link.hostname, ('x.com', 'twitter.com'))
            self.assertNotEqual(ends, {'mu', 'meta'})
            if edge['talk'] is not None:
                self.assertIn(edge['talk'], range(len(graph['talks'])))
        lookup = {(e['a'], e['b']): e for e in graph['edges']}
        self.assertTrue(lookup['mu', 'aston']['direct'])
        self.assertFalse(lookup['mu', 'llama']['direct'])
        self.assertIn('mli/paper-reading', lookup['mu', 'llama']['url'])
        self.assertIn('开发版', lookup['dino', 'trans']['claim'])


class WeaveTests(unittest.TestCase):
    def test_empty_snapshot_and_single_untagged_record(self):
        result = weave.build({}, {}, [])
        self.assertTrue(all(not result[name] for name in ('rows', 'groups', 'bridges', 'echo')))
        x = item('https://example.org/a', 'Weekly digest')
        del x['change'], x['seen']
        one = index(x)
        self.assertFalse(one['bridges'])
        self.assertFalse(one['rows'][0]['topics'])
        self.assertTrue(all(not g['chapters'] for g in one['groups']))

    def test_canonical_links_and_subset_of_chapters(self):
        pdf = 'https://arxiv.org/pdf/2506.09985v2.pdf'
        chapters = [dict(links=[['论文', 'https://arxiv.org/abs/2506.09985'],
                                ['同一篇', 'https://huggingface.co/papers/2506.09985']])]
        result = index(item(pdf, 'V-JEPA 2', '论文'), chapters=chapters)
        self.assertEqual(result['rows'][0]['chapters'], [0])
        self.assertTrue(all(set(g['chapters']) <= {0} for g in result['groups']))
        self.assertEqual(weave.compact('https://youtu.be/5t1vTLU7s40?t=40'),
                         weave.compact('https://www.youtube.com/watch?v=5t1vTLU7s40&t=76'))
        self.assertNotEqual(weave.compact(pdf), weave.compact('https://example.org/pdf/2506.09985v2.pdf'))

    def test_x_urls_only_map_to_citing_articles_even_on_exact_match(self):
        url = 'https://x.com/AIatMeta/status/123'
        ref = 'https://example.org/roundup'
        x = item(url, 'V-JEPA 2 and AlphaEvolve', 'X 线索', ref=ref,
                 citations=[dict(ref=ref), dict(ref='https://example.org/other')])
        network = dict(edges=[dict(a='jepa', b='meta', url=url)], talks=[dict(refs=[['候选', url]])])
        result = index(x, item('https://example.com/new', 'V-JEPA 2'), network=network,
                       chapters=[dict(links=[['X', url]])])
        row = result['rows'][0]
        self.assertFalse(any(row[k] for k in ('nodes', 'talks', 'topics', 'chapters')))
        self.assertFalse(result['bridges'])
        self.assertTrue(all(0 not in g['pool'] for g in result['groups']))
        self.assertEqual({e['url']: e['pool'] for e in result['echo']},
                         {ref: [0], 'https://example.org/other': [0]})

    def test_repository_is_context_and_title_takes_precedence(self):
        repo = 'https://github.com/facebookresearch/vjepa2/'
        result = index(item(repo + 'pull/32', 'less allocation', 'PR'),
                       item(repo + 'issues/19', 'V-JEPA 2 performance', '议题'),
                       item('https://github.com/facebookresearch-copy/tool', 'launch', '新仓',
                            source='GitHub · 新仓发现 · V-JEPA 2'),
                       item('https://github.com/ggml-org/llama.cpp/pull/9', 'change CMake', 'PR'),
                       item('https://github.com/foo/bar/issues/4', 'Notes', '议题',
                            source='GitHub · facebookresearch/vjepa2'))
        a, b, c, d, e = result['rows']
        self.assertEqual(set(a['nodes']), {'meta', 'jepa'})
        self.assertIn('托管', a['basis'])
        self.assertEqual({field for _, field, _ in a['topics']}, {'仓库'})
        self.assertEqual({field for _, field, _ in b['topics']}, {'标题'})
        self.assertFalse(any(r['topics'] or r['nodes'] for r in (c, d, e)))
        self.assertFalse(result['bridges'])

    def test_recent_window_and_unrelated_repository_activity(self):
        base = 'https://github.com/getzep/graphiti/'
        result = index(item('https://arxiv.org/abs/2612.30091', 'Conversational Memory', '论文'),
                       item(base + 'commit/abc', '@example has signed the CLA in getzep/graphiti', '提交'),
                       item(base + 'pull/123', 'Use a new HTTP client', 'PR'),
                       item('https://example.org/old', 'Graphiti', days=30),
                       item('https://example.org/new', 'Graphiti', days=-1),
                       item('https://example.org/fresh', 'Graphiti', '论文', days=29, change='新增'))
        group = next(g for g in result['groups'] if g['name'] == '长期记忆')
        self.assertNotIn(1, group['pool'])
        self.assertIn(2, group['pool'])
        self.assertNotIn(3, group['pool'])
        self.assertNotIn(4, group['pool'])
        self.assertIn(5, group['pool'])
        self.assertEqual(group['new'], 1)
        self.assertFalse(result['bridges'])

    def test_editorial_reference_can_support_a_repository_only_match(self):
        pr = 'https://github.com/algorithmicsuperintelligence/openevolve/pull/692'
        article = item('https://example.org/review', 'Automated research', '博客')
        change = item(pr, 'Isolate mutable inputs', 'PR')
        self.assertFalse(index(article, change)['bridges'])
        res = index(article, change, chapters=[dict(links=[['PR', pr]])])
        self.assertEqual([{e['a'], e['b']} for e in res['bridges']], [{0, 1}])

    def test_generic_interruptions_and_gated_access_are_not_research(self):
        result = index(item('https://github.com/facebookresearch/dinov3/issues/3',
                            'Request to reconsider rejected DINOv3 access', '议题'),
                       item('https://github.com/example/firmware/issues/5',
                            'Timer interrupt on start', '议题'))
        self.assertFalse(any(r['topics'] for r in result['rows']))
        self.assertIn('dino', result['rows'][0]['nodes'])

    def test_an_alternative_pair_can_bypass_an_unpairable_top_title(self):
        result = index(item('https://a.example/1', 'OpenEvolve', '博客'),
                       item('https://a.example/2', 'OpenEvolve', '视频'),
                       item('https://b.example/3', 'OpenEvolve', '博客'))
        self.assertEqual([{e['a'], e['b']} for e in result['bridges']], [{1, 2}])

    def test_real_snapshot_keeps_references_and_pairs_consistent(self):
        data = refresh.prior(refresh.OUT)
        graph, chapters = curation.build(), refresh.load('cases.json')
        original = deepcopy(graph)
        res = weave.build(data, graph, chapters)
        self.assertEqual(original, graph)
        self.assertEqual(res, weave.build(data, graph, chapters))
        items, rows = data['items'], res['rows']
        self.assertEqual(len(items), len(rows))
        ids = {n['id'] for n in graph['nodes']}
        for i, r in enumerate(rows):
            self.assertTrue(set(r['nodes']) <= ids)
            self.assertTrue(set(r['chapters']) <= set(range(len(chapters))))
            self.assertTrue(set(r['talks']) <= set(range(len(graph['talks']))))
            if items[i]['kind'] == 'X 线索':
                self.assertFalse(any(r[k] for k in ('nodes', 'topics', 'chapters', 'talks')))
        pairs = set()
        for bridge in res['bridges']:
            a, b, j = (bridge[k] for k in ('a', 'b', 'topic'))
            pair = frozenset((a, b))
            self.assertNotIn(pair, pairs)
            pairs.add(pair)
            self.assertNotEqual(rows[a]['org'], rows[b]['org'])
            self.assertNotEqual(items[a]['kind'], items[b]['kind'])
            self.assertTrue(pair <= set(res['groups'][j]['pool']))
            self.assertTrue(any(k == j and field == '标题' for i in pair for k, field, _ in rows[i]['topics']))
            for i in pair:
                self.assertNotRegex(items[i]['title'].lower(), r'signed the cla|rejected dinov3 access')
                self.assertIn(weave.age(items[i], datetime.fromisoformat(data['stamp']).date()), range(30))


if __name__ == '__main__':
    unittest.main()
