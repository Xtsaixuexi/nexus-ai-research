"""Cross-snapshot PR evidence and result retention tests."""
import unittest
from refresh import outcomes

ROW=dict(url='https://github.com/org/repo/pull/3',pinned=True,
    kind='PR',state='open',first='2026-12-01T00:00:00Z',checked='2026-12-02T00:00:00Z')

class RetentionTests(unittest.TestCase):
    def test_success_survives_eviction_and_does_not_regress(self):
        old=outcomes({},dict(records=[ROW]))
        new=outcomes(dict(outcomes=old),dict(records=[dict(ROW,state='merged',
            checked='2026-12-15T00:00:00Z',merged='2026-12-14T00:00:00Z')]))
        self.assertEqual(new[0]['state'],'merged')
        self.assertEqual(outcomes(dict(outcomes=new),dict(records=[])),new)
        self.assertEqual(outcomes(dict(outcomes=new),dict(records=[ROW])),new)

    def test_no_false_settlement(self):
        self.assertFalse(outcomes({},dict(records=[dict(ROW,checked=''),
            dict(ROW,state='unknown'),dict(ROW,state='merged'),dict(ROW,kind='议题')])))
    
    def test_limited_size(self):
        a=outcomes({},dict(records=[dict(ROW,url=ROW['url']+str(i)) for i in range(2100)]))
        self.assertEqual(len(a),2048)
        self.assertEqual(len(set(r['url'] for r in a)),2048)

