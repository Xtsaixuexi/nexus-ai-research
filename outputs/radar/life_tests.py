"""Offline tests for lifecycle.py. Run via python -B life_tests.py."""
import json
import unittest
from unittest.mock import patch
from datetime import datetime,timedelta,timezone

import lifecycle as lc

ROOT = 'https://github.com/team/repo/'
PR=ROOT+'pull/10'
ISSUE=ROOT+'issues/9'
RELEASE=ROOT+'releases/tag/v1.2'
BEGIN='2026-12-01T01:05:07Z'
END='2026-12-03T00:00:00Z'
TAG='2026-12-03T11:35:03Z'

def wrap(payload):
    return '<script data-target="react-app.embeddedData">'+json.dumps(dict(payload=payload))+'</script>'

def pr(state='OPEN',num=10):
    share=dict(ownerLogin='team',name='repo')
    detail=dict(state=state,number=num,createdTime=BEGIN,title='issue #47 is merged',author=dict(login='kev'))
    if state in ('CLOSED','MERGED'):
        detail.update(closedTime=END)
    if state=='MERGED':
        detail.update(mergedTime=END,mergeCommitSha='a'*40)
    body=wrap(dict(pullRequestsLayoutRoute=dict(repository=share,pullRequest=detail)))
    body+='<div class="comment-body js-comment-body markdown-body"><div><a href="'+ISSUE+'">#9</a></div></div>'
    body+='<a href="/team/repo/issues/3">A link outside the opening comment</a>'
    return body.encode()

def issue():
    # The closedBy collection can contain an open proposal and does not prove closure.
    obj=dict(number=9,state='OPEN',url=ISSUE,title='Problem',createdAt=BEGIN,updatedAt=END,
             closedByPullRequestsReferences=dict(nodes=[dict(url=PR,state='OPEN')]))
    return wrap(dict(issueViewerRoute=dict(data=dict(repository=dict(issue=obj))))).encode()

def release(href=PR,date=TAG):
    return ('<meta property="og:url" content="'+RELEASE+'"><relative-time datetime="'+date+'"></relative-time>'
            '<div data-test-selector="body-content" class="markdown-body"><a href="'+href+'">#10</a></div>').encode()

def failed(url):
    raise TimeoutError('offline')

def clock(day):
    class Clock(datetime):
        @classmethod
        def now(cls,tz=None):
            return datetime(2026,12,2,tzinfo=timezone.utc)+timedelta(days=day)
    return patch.object(lc,'datetime',Clock)

class LifecycleTests(unittest.TestCase):
    def test_structured_state_only(self):
        row=lc.parse(PR,pr('DRAFT'))
        self.assertTrue(row['draft'])
        self.assertEqual(row['state'],'open')
        self.assertEqual(row['relations'],[dict(type='mentions',url=ISSUE)])
        self.assertEqual(lc.parse(PR,pr('CLOSED'))['state'],'closed')
        self.assertEqual(lc.parse(PR,pr('CLOSED'))['merged'],'')
        with self.assertRaises(ValueError):lc.parse(PR,pr('WEIRD'))
        with self.assertRaises(ValueError):lc.parse(PR,pr(num=9))
        with self.assertRaises(ValueError):lc.parse(PR.replace('team','other'),pr())
        with self.assertRaises(ValueError):lc.parse(PR,b'<html>merged</html>')

    def test_explicit_release_link_after_merge(self):
        for state,href,tag,matched in [('MERGED',PR,TAG,True),('MERGED',PR,BEGIN,False),
                                       ('MERGED',ROOT+'pull/44',TAG,False),('CLOSED',PR,TAG,False)]:
            raw={PR:pr(state),RELEASE:release(href,tag)}
            d=lc.collect([], [dict(links=[['a',PR],['b',RELEASE]])],raw.__getitem__,{})
            row=d['records'][0]
            self.assertEqual(bool(row.get('released')),matched)
            if matched:
                self.assertEqual(row['release'],RELEASE)
                self.assertTrue(row['commit'].endswith('a'*40))
                self.assertEqual(row['merged'],END)

    def test_linked_does_not_mean_closed(self):
        raw={PR:pr(),ISSUE:issue()}
        result=lc.collect([], [dict(links=[['a',ISSUE]])],raw.__getitem__,{})
        self.assertEqual(result['attempted'],2)
        self.assertEqual(result['records'][0]['state'],'open')
        self.assertEqual(result['records'][0]['relations'],[dict(url=PR,type='linked')])

    def test_budget_and_bounded_fanout(self):
        urls=[ROOT+'pull/'+str(i) for i in range(1,81)]
        rows=[dict(url=u) for u in urls]+[dict(url='https://github.com/abc/../pull/1'),dict(url='http://notgithub.example/')]
        called=[]
        def read(u):
            called.append(u)
            return pr(num=int(u.split('/')[-1]))
        result=lc.collect(rows,[dict(links=[['a',u] for u in urls[:40]])],read,{})
        self.assertEqual(len(called),len(set(called)))
        self.assertLessEqual(len(called),24)
        self.assertTrue(set(called)<=set(urls))
        self.assertLessEqual(sum(r['tracked'] for r in result['records']),8)

    def test_reopen_and_failed_deadline(self):
        with clock(0):current=lc.collect([dict(url=PR)],[],lambda u:pr(),{})
        deadline=current['records'][0]['trackUntil']
        self.assertEqual(deadline,'2027-01-02T00:00:00Z')
        for day,state,change,tracked in [(1,'CLOSED','open→closed',True),(3,'OPEN','closed→open',True),
                                         (8,'CLOSED','open→closed',True),(31,None,'',True),
                                         (32,'CLOSED','',False)]:
            with clock(day):
                current=lc.collect([],[],(lambda u:pr(state)) if state else failed,current)
            row=current['records'][0]
            self.assertEqual(row['trackUntil'],deadline)
            self.assertEqual(row['tracked'],tracked)
            self.assertEqual(row['change'],change)
            self.assertEqual(row['fresh'],state is not None)
            if not state:
                self.assertTrue(row['error'])
                self.assertEqual(row['state'],'closed')
                self.assertEqual(row['checked'],'2026-12-10T00:00:00Z')
        with clock(33):
            self.assertEqual(lc.collect([],[],failed,current)['attempted'],0)

    def test_merged_is_terminal(self):
        with clock(0):first=lc.collect([dict(url=PR)],[],lambda u:pr(),{})
        with clock(2):second=lc.collect([],[],lambda u:pr('MERGED'),first)
        self.assertFalse(second['records'][0]['tracked'])
        self.assertEqual(second['records'][0]['change'],'open→merged')
        with clock(5):self.assertEqual(lc.collect([],[],failed,second)['attempted'],0)

    def test_unknown_when_offline(self):
        r=lc.collect([dict(url=PR)],[],failed,{})['records'][0]
        self.assertEqual(r['state'],'unknown')
        self.assertFalse(r['fresh'])
        self.assertFalse(r['tracked'])
        self.assertEqual(r['checked'],'')

if __name__=='__main__':
    unittest.main(verbosity=2)
