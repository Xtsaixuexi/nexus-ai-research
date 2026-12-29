import unittest
from test_weave import item,index,STAMP
from researchfeed import topic
import evidence,curation
class TopicChecks(unittest.TestCase):
    def test_geometry(self):
        self.assertEqual(topic('Delta Memory for Streaming 3D Reconstruction'),'视觉表征')
        self.assertEqual(topic('versioned memory for support'),'长期记忆')
    def test_representation(self):
        for title in ('Time series vector quantization','Vector-quantisation for forecasting','视频向量量化'):
            r=item('https://arxiv.org/abs/2612.30100',title,'论文')
            self.assertEqual(topic(title),'研究方法')
            self.assertNotIn('低比特推理',[g['name'] for g in index(r)['groups'] if g['pool']])
            self.assertNotIn('EDGE',[g['code'] for g in evidence.index(dict(stamp=STAMP,items=[r]))])
        self.assertEqual(topic('Weight vector quantization for inference'),'低算力')
    def test_admin(self):
        r=item('https://github.com/facebookresearch/dinov3/issues/123','Request access for DINOv3','议题')
        self.assertFalse(evidence.index(dict(stamp=STAMP,items=[r])))
    def test_direction(self):
        graph=curation.build()
        self.assertTrue({('jepa','pt'),('dino','pt')}<={(r['a'],r['b']) for r in graph['edges'] if r['verb']=='代码依赖'})
