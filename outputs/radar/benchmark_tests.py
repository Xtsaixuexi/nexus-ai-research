"""Run python benchmark_tests.py in the exported benchmark folder. Offline only."""
import copy
import csv
import json
import tempfile
import unittest
from datetime import datetime
from pathlib import Path
from statistics import median
import benchmark as b


class DistributionTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d=json.loads(Path(__file__).with_name('benchmark.json').read_text(encoding='utf8'))

    def test_frozen_selection(self):
        s=b.validate(self.d)
        self.assertEqual((s['refs'],s['sampled'],s['n'],s['excluded']),(820,64,48,16))
        self.assertEqual(len(set(r['pr'] for r in self.d['rows']+self.d['excluded'])),64)
        for cohort in self.d['evidence']:
            refs=cohort['orderedRefs']
            self.assertEqual(len(set(refs)),len(refs))
            numbers=[r['number'] for r in cohort['pulls']]
            self.assertEqual(numbers,[refs[i*(len(refs)-1)//15] for i in range(16)])

    def test_hours_recalculated_without_report_code(self):
        def stamp(s):return datetime.strptime(s,'%Y-%m-%dT%H:%M:%SZ')
        hours=[]
        for row in self.d['rows']:
            a,b_,c=map(stamp,[row['opened'],row['merged'],row['released']])
            self.assertLessEqual(a,b_)
            self.assertLessEqual(b_,c)
            self.assertEqual(row['leadHours'],round((c-a).total_seconds()/3600,4))
            hours.append((c-a).total_seconds()/3600)
        self.assertEqual(round(median(hours),4),179.4925)
        self.assertEqual(sum(x>=24 for x in hours),45)
        self.assertEqual(sum(x>=72 for x in hours),43)

    def test_closed_is_not_merged(self):
        closed=self.d['evidence'][-1]['pulls']
        self.assertTrue(all(p['closedTime'] and p['mergedTime'] is None and p['state']=='CLOSED' for p in closed))
        self.assertEqual(self.d['cohorts'][-1]['n'],0)
        self.assertIsNone(self.d['cohorts'][-1]['medianHours'])

    def test_bad_values(self):
        changed=copy.deepcopy(self.d)
        changed['rows'][0]['opened']='2026-12-04T04:00:00Z'
        with self.assertRaises(ValueError):b.validate(changed)
        changed=copy.deepcopy(self.d)
        changed['evidence'][0]['pulls'][0]['number']+=1
        with self.assertRaises(ValueError):b.validate(changed)

    def test_date_out_of_order(self):
        evidence=copy.deepcopy(self.d['evidence'])
        evidence[0]['pulls'][0]['mergedTime']='2026-12-08T00:00:00Z'
        result=b.compile_report(evidence,self.d['observed'])
        self.assertEqual(len(result['rows']),47)
        self.assertEqual(result['excluded'][0]['number'],51833)

    def test_release_local_links_only(self):
        body='released this <relative-time datetime="2026-12-10T00:00:00Z"><div data-test-selector="body-content">'
        body+='<a href="/irrelevant/project/pull/555">not ours</a>'
        body+='<a href="/x/y/issues/30" data-hovercard-url="/x/y/pull/30/hovercard">#30</a>'
        body+=''.join('<a href="https://github.com/x/y/pull/'+str(n)+'">PR</a>' for n in range(30,48))
        body+='<div data-view-component="true" class="Box-footer"><a href="/x/y/pull/99">outside</a></div>'
        release,values=b.release_info(body,'x/y')
        self.assertEqual(values,list(range(30,48)))
        self.assertEqual(release,'2026-12-10T00:00:00Z')
        with self.assertRaises(ValueError):b.release_info(body.replace('released this','tagged this'),'x/y')

    def test_csv(self):
        with tempfile.TemporaryDirectory() as path:
            csv_path=Path(path)/'tmp.csv'
            b.as_csv([dict(self.d['rows'][0],title='=1+1')],csv_path)
            with csv_path.open(encoding='utf-8-sig') as f:
                self.assertEqual(next(csv.DictReader(f))['title'],"'=1+1")


if __name__=='__main__':
    unittest.main()
