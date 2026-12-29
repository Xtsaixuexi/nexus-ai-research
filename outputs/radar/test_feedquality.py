"""Offline tests for the 4 public adapters. Put next to the adapters or in tests/."""
import json
from pathlib import Path
from datetime import datetime, timezone
from email.utils import format_datetime
import sys, unittest
p=Path(__file__).resolve().parent
for path in [p,p.parent,p.parent/'radar']:
    if (path/'ghfeed.py').exists():
        sys.path.insert(0,str(path))
        break
import ghfeed, researchfeed, extra, webfeed

class Tests(unittest.TestCase):
    def test_release_card_scoping(self):
        def release(tag,stamp,badge=''):
            return (f'<section id="release-{tag}"><a href="/org/repo/releases/tag/{tag}">{tag}</a>{badge}'
                    f'released this <relative-time datetime="{stamp}"></relative-time>'
                    '<relative-time datetime="2021-01-01T01:11:11Z"></relative-time>'
                    f'<a href="/org/repo/releases/tag/{tag}">Read more</a></section>')
        raw=(release('a','2026-01-03T00:00:00Z')+release('b','2026-01-04T00:00:00Z','<span>Pre-release</span>')).encode()
        rows=list(ghfeed.parse(raw,'org/repo','发布'))
        self.assertEqual([x[2:] for x in rows],[('b','预发布'),('a','正式发布')])
        self.assertEqual(rows[0][1][:10],'2026-01-04')
        with self.assertRaises(ValueError):
            list(ghfeed.parse(raw.replace(b'released this',b'missing'), 'org/repo','发布'))
    def test_open_only(self):
        def obj(n,state,kind='pull'):
            return dict(title='x < y > z',state='REPO_PULL_REQUEST_STATE_'+state,permalink=f'https://github.com/org/repo/{kind}/{n}',createdAt=f'2026-01-0{n}T00:00:00Z')
        data={'payload':{'repoPullsDashboardContentRoute':{'results':[obj(1,'OPEN'),obj(2,'CLOSED'),obj(3,'OPEN','issues'),obj(4,'OPEN')]}}}
        raw=('<script data-target="react-app.embeddedData">'+json.dumps(data)+'</script>').encode()
        items=ghfeed.stream(dict(repo='org/repo',topic='test'),'PR',lambda url:raw)
        self.assertEqual([i['url'].split('/')[-1] for i in items],['4','1'])
        self.assertEqual(items[0]['title'],'x < y > z')
    def test_credit_is_not_a_link(self):
        data=('https://x.com/AIatMeta/status/9999999999999999'
              '<a href="https://example.org/?u=https://x.com/AIatMeta/status/111111111111111111">not X</a>'
              '<a href="https://x.com/AIatMeta/status/2222222222222222">example</a>'
              '<a href="https://twitter.com/AIatMeta/status/2222222222222222">duplicate URL</a>'
              '<a href="https://x.com/AIatMeta/status/3333333333333333/photo/1">second post</a>')
        found=extra.choose_links([(datetime.now(timezone.utc),'https://example.org/','hello',data)])
        self.assertEqual([x[-1] for x in found],['2222222222222222','3333333333333333'])
    def test_article_timestamp_and_bad_rows(self):
        stamp=format_datetime(datetime.now(timezone.utc))
        data=(f'<rss xmlns:content="urn:rss"><channel><item><title>bad</title></item>'
              '<item><title>broken</title><link>https://test.invalid</link><pubDate>zzz</pubDate></item>'
              f'<item><title>Report</title><link>https://example.org/r</link><pubDate>{stamp}</pubDate>'
              '<content:encoded><![CDATA[<a href="https://x.com/AIatMeta/status/2222222222222222">link</a>]]></content:encoded>'
              '</item></channel></rss>').encode()
        rows,status=extra.one(extra.sources[0],lambda url:data)
        self.assertFalse(any(x['error'] for x in status))
        self.assertEqual(rows[1]['ref'],rows[0]['url'])
        self.assertEqual(rows[1]['date'],rows[0]['date'])
    def test_date_and_code(self):
        data=json.dumps([{'publishedAt':'2026-01-03T19:00:00.000Z','paper':dict(id='2601.12345',title='Agent memory',publishedAt='2026-01-04T00:00:00.000Z',githubRepo='https://github.com/org/repo')}]).encode()
        item=next(researchfeed.records(dict(type='papers'),data))
        self.assertEqual(item[2],'2026-01-04')
        self.assertIn('GitHub org/repo',item[-1])
        self.assertEqual(researchfeed.topic('GPU memory usage'),'低算力')
        self.assertEqual(researchfeed.topic('Vector Quantization for Time Series'),'研究方法')
        self.assertEqual(researchfeed.topic('conversational memory'),'长期记忆')
    def test_hn_github_filter(self):
        data=json.dumps({'hits':[dict(title='Show HN: Local agent memory',objectID='42',url='https://github.com/o/p',created_at='2026-01-01T12:00:00Z')]}).encode()
        item=next(researchfeed.records(dict(type='hn'),data))
        self.assertIn('GitHub o/p',item[-1])
    def test_empty_video_titles(self):
        channel='UC_test'
        def entry(code,title,owner):
            return (f'<entry><videoId>{code}</videoId><channelId>{owner}</channelId><title>{title}</title>'
                    '<published>2025-01-01T00:00:00Z</published></entry>')
        raw=('<feed>'+entry('abcdefghi00','| AI at Meta',channel)+entry('abcdefghi01','A good title',channel)+entry('abcdefghi02','Other channel','UC_other')+'</feed>').encode()
        data=[dict(channel=channel,source='AI at Meta · YouTube',topic='试验',why='试验',url='https://www.youtube.com/@AIatMeta',feed='https://www.youtube.com/feeds/videos.xml')]
        rows,status=webfeed.collect(data,lambda url:raw)
        self.assertEqual(len(rows),1)
        self.assertEqual(rows[0]['title'],'A good title')
        self.assertEqual(status[0]['count'],1)
    def test_no_unverified_fallback(self):
        config=dict(channel='ABC',source='Test',topic='试验',why='试验',url='https://www.youtube.com/@Test',feed='https://www.youtube.com/feeds/videos.xml')
        def fetch(url):
            if url==config['feed']:raise ValueError('no atom')
            if url==config['url']:return b'"videoId":"abcdefghi00"'
            return b'<title>Unrelated - YouTube</title>"externalChannelId":"XYZ","publishDate":"2025-01-01T12:00:00Z","channelId":"ABC"'
        rows,status=webfeed.collect([config],fetch)
        self.assertFalse(rows)
        self.assertTrue(status[0]['error'])
if __name__=='__main__':unittest.main(verbosity=2)
