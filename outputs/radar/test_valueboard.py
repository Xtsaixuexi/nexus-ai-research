import unittest
from copy import deepcopy
from unittest.mock import patch
from datetime import datetime
import refresh, interviews, valueboard, deltas
class ValueTests(unittest.TestCase):
    def test_inputs(self):
        values=refresh.load('value.json')
        a=interviews.data()
        valueboard.validate(a,values)
        for t in a['entries']:
            self.assertFalse(set(t['hosts']).intersection(t['guests']))
        for bad in ['011110','10030','1212']:
            v=deepcopy(values)
            v['ratings']['sm'][1]=bad
            with self.assertRaises(ValueError):valueboard.validate(a,v)
        values['ratings'].pop('sm')
        with self.assertRaises(ValueError):valueboard.validate(a,values)
    def test_relevance(self):
        x=dict(source='test',url='https://example.org',date='2026-12-21',title='Tool call in sdk',kind='PR')
        rows=[x,dict(x,date='2026-12-14'),dict(x,title='fix typo in tool call'),dict(x,kind='X 线索'),
              dict(x,title='docs: tool call'),dict(x,date='2026-12-15',title='What is a world model?'),
              dict(x,date='2026-12-22'),dict(x,kind='数据集')]
        r=valueboard.signals(rows,refresh.load('value.json')['ideas'],'2026-12-21T02:00:00+08:00')
        self.assertEqual([t['ids'] for t in r],[['tool'],['world']])
    def test_combined(self):
        t=datetime.fromisoformat('2026-12-21T20:00:00+08:00')
        x=dict(source='A',url='https://example.org/p/test',date='2026-12-10',title='Meet the team',kind='博客')
        y=dict(x,kind='播客',source='B',extract=dict(url='https://example.org/feed',summary='节目简介'))
        z=refresh.combine([x,y],[],{},t)
        self.assertEqual(z['live'],1)
        self.assertEqual(z['items'][0]['extract']['summary'],'节目简介')
        self.assertEqual(len(z['items'][0]['citations']),2)
    def test_rebuild(self):
        d=refresh.prior(refresh.OUT)
        v=valueboard.dataset(d)
        self.assertTrue(set(r['match'] for r in v['casts'] if r['match'])<=set(v['ratings']))
        self.assertEqual(len(v['ratings']),len(v['entries']))
        self.assertTrue(all(x['at']<=v['asof'] for x in v['events']))
        self.assertTrue(all(x['ref'] for x in v['xrows']))
        self.assertNotIn('</script>',refresh.pack({'q':'</script><script>'}))

