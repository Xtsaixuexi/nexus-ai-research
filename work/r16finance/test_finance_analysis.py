"""Offline financial analysis tests. No calls to external services."""
import copy
import json
import unittest
from pathlib import Path
from unittest.mock import patch
import finance_analysis as fa

ROOT=Path(__file__).resolve().parent.parent
if not (ROOT/fa.PANEL).is_file():
    ROOT=ROOT.parent/'outputs'

class TestFinanceAnalysis(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data=fa.compute(ROOT)
        cls.source={k:fa._csv(ROOT,k) for k in (fa.PANEL,fa.DETAIL)}

    def test_audit_counts_and_finite_output(self):
        json.dumps(self.data,allow_nan=False)
        a=self.data['audit']
        self.assertEqual(a['values'],4*a['rows'])
        self.assertEqual(a['direct']+a['derived'],a['values'])
        self.assertEqual(a['direct']+2*a['derived'],a['terms'])
        self.assertEqual(a['capDerived'],sum(bool(r['prevUrl']) for b in self.data['panel'].values() for r in b))
        self.assertEqual(a['secChecked'],40)

    def test_per_company_recovery(self):
        for t,bank in self.data['panel'].items():
            for i,r in enumerate(bank):
                self.assertEqual(r['net'],r['ocf']-r['cash'])
                self.assertEqual(r['method']=='累计值相减',bool(r['prevUrl']))
                if i<fa.HISTORY:
                    self.assertNotIn('actual',r)
                    continue
                self.assertLess(r['cut'],r['asof'])
                self.assertEqual(r['cut'],bank[i-1]['asof'])
                for key,j in [('actual',i),('momentum',i-1),('season',i-4)]:
                    self.assertEqual(r[key],int(bank[j]['ratio']>bank[j-1]['ratio']),(t,r['q'],key))

    def test_aggregate_identity_and_exclusion(self):
        q=self.data['latest']
        self.assertAlmostEqual(q['ratio'],100*q['cash']/q['sales'])
        self.assertEqual(q['cashDelta']+q['netDelta'],q['ocfDelta'])
        self.assertEqual(sum(c['cashDelta'] for c in self.data['companies']),q['cashDelta'])
        for c in self.data['companies']:
            self.assertEqual(c['net']+c['withoutNet'],q['net'])
        # A reproducible reference to the archived cohort, independent of later additions.
        old=next(q for q in self.data['quarters'] if q['q']=='2026Q3')
        self.assertEqual((old['cash'],old['sales'],old['net'],old['negative']),(201923,486401,-26426,3))
        amazon=next(r for r in self.data['panel']['AMZN'] if r['q']==old['q'])
        self.assertEqual(old['net']-amazon['net'],8411)

    def test_balanced_accuracy_and_replay_counts(self):
        d=self.data
        for rule in d['rules']:
            self.assertEqual(rule['tp']+rule['tn'],rule['hits'])
            self.assertEqual(rule['fp']+rule['tn'],rule['down'])
            self.assertEqual(rule['tp']+rule['fn'],rule['up'])
            self.assertEqual(rule['n'],sum(q['n'] for q in d['quarters']))
            self.assertEqual(rule['n'],sum(q['n'] for q in d['companies']))
            self.assertAlmostEqual(rule['balanced'],50*(rule['tp']/rule['up']+rule['tn']/rule['down']))
        if d['latest']['q']=='2026Q3':
            self.assertEqual([(r['hits'],r['tn']) for r in d['rules']],[(24,0),(21,1),(19,0)])
            self.assertEqual([w['n'] for w in d['windows']],[56,44,28,12])

    def test_one_class_balanced_undefined_and_strict_direction(self):
        self.assertIsNone(fa._rule([dict(actual=1,always=1)],'always','')['balanced'])
        self.assertEqual(fa._up(dict(cash=1,sales=3),dict(cash=2,sales=6)),0)
        self.assertEqual(fa._up(dict(cash=10**17+1,sales=10**18),dict(cash=1,sales=10)),1)

    def test_no_future_feature_and_rejected_late_source(self):
        bank=copy.deepcopy(self.data['panel']['MSFT'])
        i=fa.HISTORY
        before=fa._trial(bank,i)
        bank[i]['cash']=0 if before['actual'] else bank[i]['sales']*100
        after=fa._trial(bank,i)
        self.assertNotEqual(before.pop('actual'),after.pop('actual'))
        self.assertEqual(before,after)
        bank[i-4]['asof']=bank[i]['asof']
        with self.assertRaises(ValueError):
            fa._trial(bank,i)

    def test_reject_duplicate_or_missing_quarter(self):
        bad=copy.deepcopy(self.source)
        bad[fa.PANEL].append(bad[fa.PANEL][0])
        with patch.object(fa,'_csv',side_effect=lambda p,k:bad[k]):
            with self.assertRaisesRegex(ValueError,'重复'):
                fa.compute(ROOT)
        bad={k:[r for r in rows if r['自然季度']!='2023Q2'] for k,rows in self.source.items()}
        with patch.object(fa,'_csv',side_effect=lambda p,k:bad[k]):
            with self.assertRaisesRegex(ValueError,'缺季'):
                fa.compute(ROOT)

    def test_reject_tampering_with_valid_totals(self):
        for field,value in [('期间起','2021-01-01'),('XBRL 标签','Revenues'),('计算符号','1'),
                            ('原表值 百万美元','0'),('SEC 文件','https://www.sec.gov/')]:
            bad=copy.deepcopy(self.source)
            part=next(r for r in bad[fa.DETAIL] if r['公司']=='META' and r['指标']=='cap' and r['计算符号']=='-1')
            part[field]=value
            with self.subTest(field=field),patch.object(fa,'_csv',side_effect=lambda p,k:bad[k]):
                with self.assertRaises(ValueError):
                    fa.compute(ROOT)

    def test_reject_unmatched_previous_link(self):
        bad=copy.deepcopy(self.source)
        row=next(r for r in bad[fa.PANEL] if r['差额用前季文件'])
        row['差额用前季文件']=row['文件']
        with patch.object(fa,'_csv',side_effect=lambda p,k:bad[k]):
            with self.assertRaisesRegex(ValueError,'前季凭证'):
                fa.compute(ROOT)

if __name__=='__main__':
    unittest.main()
