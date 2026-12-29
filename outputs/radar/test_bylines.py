import unittest
from bylines import overlaps,paper_id
def p(n=1,names=('Wei Xu','Li Wu'),kind='论文'):
    return dict(kind=kind,url='https://huggingface.co/papers/2612.'+str(30000+n),extract=dict(authors=names))
class Bylines(unittest.TestCase):
    def test_identity(self):
        self.assertEqual(overlaps([p(),p(2,('Wei Xu','Wei Xu'))]),[])
        self.assertEqual(overlaps([p(),p(1),p(3,kind='视频')]),[])
    def test_versions(self):
        x=p(2);x['url']='https://arxiv.org/abs/2612.30001v3?utm=abc'
        self.assertEqual(paper_id(x),'2612.30001')
        self.assertEqual(overlaps([x,p()]),[])
    def test_normalization(self):
        self.assertEqual(overlaps([p(),p(2,(' WＥi  Xu ','li WU','et al.'))])[0]['names'],['Wei Xu','Li Wu'])
    def test_ambiguous(self):
        self.assertEqual(overlaps([p(i) for i in range(41)]),[])
        self.assertEqual(overlaps([p(1,('Li Wu','et al.')),p(2,('Li Wu','et al.'))]),[])
    def test_bounds(self):
        self.assertEqual(len(overlaps([p(i) for i in range(39)])),30)
        self.assertEqual(overlaps([p(),p(2,['Li Wu']*12+['Wei Xu'])]),[])
        self.assertEqual(overlaps([p(),{}]),[])

