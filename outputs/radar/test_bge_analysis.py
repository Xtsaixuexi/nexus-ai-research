"""Offline replay, data integrity and empty-section tests; no runtime or embeddings needed."""
import math
from pathlib import Path
from types import SimpleNamespace
import sys
import unittest
from unittest.mock import patch

import bge_analysis as ba
import front_bge as b
import front_topics
import refresh

ROOT = Path(__file__).resolve().parent.parent

class AnalysisTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.doc=ba.read(ba.FILE)
        cls.report=ba.summarize(cls.doc)

    def test_dimensions(self):
        d,r=self.doc,self.report
        self.assertEqual(sum(x['n'] for x in r['types']),r['n'])
        self.assertEqual(sum(x['wins'] for x in r['types']),sum(len(g['cases']) for g in r['groups']))
        self.assertEqual(r['pairs'],len(d['questions'])*len(d['rows']))
        self.assertEqual(len(d['rows']),r['base']+r['feed']+r['refs'])
        self.assertEqual(len(set(i['url'] for i in d['rows'])),r['urls'])
        self.assertLess(d['stats']['err'],2e-5)
        self.assertLess(d['fixed_max_diff'],2e-5)
        self.assertEqual(d['matrix_hash'],ba.fingerprint([d['questions'],d['rows'],d['scores']]))

    def test_replay(self):
        d,r=self.doc,self.report
        pos=0
        changed=0
        for g in r['groups']:
            self.assertEqual(g['full']['hit1'],sum(c['full']==1 for c in g['cases']))
            self.assertEqual(g['full']['hit5'],sum(c['full']<=5 for c in g['cases']))
            for c in g['cases']:
                self.assertLessEqual(c['fixed'],c['full'])
                self.assertLessEqual(c['unique'],c['full'])
                changed+=int(c['unique']!=c['full'])
                s=d['scores'][pos]
                target=next(i for i,v in enumerate(d['rows']) if v['id']==c['gold'])
                # Independent rank formula, lower row index wins ties.
                ahead=sum(v>s[target] or (v==s[target] and j<target) for j,v in enumerate(s))
                self.assertEqual(ahead+1,c['full'])
                self.assertAlmostEqual(c['margin'],s[target]-max(v for i,v in enumerate(s) if i!=target))
                pos+=1
        self.assertEqual(changed,r['duplicateImpact'])
        self.assertEqual(len(r['topics']),len(d['questions'])-pos)

    def test_staleness(self):
        snap=refresh.prior(refresh.OUT)
        historical=ba.report(ROOT,dict(snap,stamp='2000-01-01T00:00:00+08:00'))
        self.assertFalse(historical['current'])
        self.assertEqual(historical['stamp'],self.doc['stamp'])
        modified=dict(snap,items=[dict(snap['items'][0],title='Different')]+snap['items'][1:])
        self.assertFalse(ba.report(ROOT,modified)['current'])

    def test_invalid_score(self):
        d=self.doc
        bad=dict(d,scores=[[math.nan]+d['scores'][0][1:]]+d['scores'][1:])
        with self.assertRaises(ValueError):
            ba.summarize(bad)
        with self.assertRaises(ValueError):
            ba.summarize(dict(d,scores=d['scores'][:-1]))

    def test_snapshot_homepage(self):
        row=dict(url='https://example.org',date='2026-12-22',title='Project',kind='博客')
        self.assertTrue(refresh.safeurl(row['url']))
        self.assertEqual(b._snapshot({'items':[row]})[0]['url'],row['url'])
        for bad in ('http://example.org','https://a@b.org','https://example.org/a\nb'):
            with self.assertRaises(ValueError):
                b._url(bad)

    def test_empty_section_and_offsets(self):
        class Starts(list):
            def __add__(self,offset):
                return [x+offset for x in self]
        class Stub:
            lang='zh'
            def encode(self,texts,isquery,cacheable):
                if not texts or cacheable:
                    raise AssertionError('empty input or unexpected disk cache')
                return list(range(2*len(texts))), Starts(range(0,2*len(texts),2))
        np=SimpleNamespace(concatenate=lambda parts:[i for arr in parts for i in arr])
        with patch.dict(sys.modules,{'numpy':np}):
            for cuts in [(0,1),(1,1),(1,2),(0,0)]:
                matrix,indices=b._Memory(Stub(),cuts).encode(['a','b'],False)
                self.assertEqual((len(matrix),indices),(4,[0,2]))
            with self.assertRaises(ValueError):
                b._Memory(Stub(),(2,1)).encode(['a','b'],False)
        for f in (b._documents,b._snapshot_vectors,b._ref_vectors):
            f.cache_clear()

    def test_atomic_topics(self):
        from tempfile import TemporaryDirectory
        with TemporaryDirectory() as folder:
            destination=Path(folder)/'front_topics.json'
            destination.write_text('old',encoding='utf8')
            data=dict(stamp='x',rows=[])
            with patch.object(front_topics,'FILE',destination),patch.object(front_topics,'build',return_value=data),\
                    patch.object(front_topics.refresh,'prior',return_value=data),patch.object(sys,'argv',['topics']),\
                    patch.object(front_topics.os,'replace',side_effect=OSError('synthetic')):
                with self.assertRaises(OSError):
                    front_topics.main()
            self.assertEqual(destination.read_text(encoding='utf8'),'old')
            self.assertEqual(list(destination.parent.iterdir()),[destination])

