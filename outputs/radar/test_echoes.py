import unittest
import echoes

def event(repo='a',author='Writer',kind='议题',hour='2026-12-21T13:00:00+08:00',title='Weekly eval of package v1.3.0 found two missing fields'):
    return dict(extra=author,url='https://github.com/team/'+repo+'/issues/88',date=hour,kind=kind,title=title)

def find(*items):
    return echoes.find(dict(stamp='2026-12-21T23:00:00+08:00',items=list(items)))

class CrossRepoTests(unittest.TestCase):
    def test_same_author_version_change_diff_repo_and_exact_seconds(self):
        a=event()
        b=event(repo='b',author='writer',hour='2026-12-21T13:00:56+08:00',title=a['title'].replace('v1.3.0','2.1'))
        p=find(b,a)[0]
        self.assertEqual((p['i'],p['j'],p['seconds']),(1,0,56))
        self.assertEqual(p['n'],len(p['terms']))

    def test_blocking(self):
        for b in [event(),event('b','A2'),event('b',''),event('b',kind='PR'),
                  event('b',hour='2026-12-20T12:59:59+08:00'),event('b',title='some other issue')]:
            self.assertEqual(find(event(),b),[])

    def test_cannot_match_on_a_tiny_phrase_or_day_only(self):
        self.assertFalse(find(event(title='typo'),event('b',title='typo')))
        self.assertFalse(find(event(),event('b',hour='2026-12-21')))
        self.assertTrue(find(event(),event('b',hour='2026-12-20T13:00:00+08:00')))

