"""Offline tests for manual podcast ingestion. No audio or HTTP required."""
import unittest
from datetime import datetime, timezone, timedelta
from email.utils import format_datetime
from unittest.mock import Mock
import podcasts

SPEC = dict(source='A · 播客', url='https://example.com/show',
            feed='https://example.com/rss', topic='自动科研', match='A')
NOW = datetime(2026, 12, 21, tzinfo=timezone.utc)


def rss(*episodes):
    return ('<rss xmlns:i="urn:itunes" xmlns:p="urn:podcast"><channel>'
            '<title>A Podcast</title><link>https://example.com/show</link>' +
            ''.join(episodes) + '</channel></rss>').encode()


def ep(days=1, title='AI', duration='00:22:30', href=None, extra=''):
    url = 'https://example.com/' + str(days) if href is None else href
    when = format_datetime(NOW - timedelta(days=days))
    return (f'<item><title>{title}</title><link>{url}</link><pubDate>{when}</pubDate>'
            f'<i:duration>{duration}</i:duration>{extra}</item>')


def parse(raw, **settings):
    fetch = Mock(return_value=raw)
    rows, stat = podcasts._source(dict(SPEC, **settings), fetch, NOW)
    fetch.assert_called_once_with(SPEC['feed'])
    assert len(rows) == stat['count']
    return rows


class PodcastTests(unittest.TestCase):
    def test_real_publish_date_order_limit_and_reposts(self):
        rows = parse(rss(*[ep(d) for d in (100, 89, -1, 3, 7, 4, 1, 2, 1, 6)]))
        self.assertEqual([r['url'].split('/')[-1] for r in rows], ['1', '2', '3', '4', '6'])
        self.assertEqual(rows[0]['date'], (NOW-timedelta(days=1)).isoformat())
        self.assertEqual(len(parse(rss(ep(90), ep(89), ep(-1)))), 1)

    def test_trailers_clips_and_short_episodes(self):
        rows = parse(rss(ep(1, 'AI Trailer'), ep(2, 'Clips from AI'), ep(3, duration='599'),
                         ep(4, duration='10:00'), ep(5, duration='bad'),
                         ep(6, extra='<i:episodeType>trailer</i:episodeType>')))
        self.assertEqual([r['url'] for r in rows], ['https://example.com/4'])

    def test_multiple_episode_urls_with_only_one_homepage(self):
        rows = parse(rss(*[ep(i, href=SPEC['url'] if i == 1 else '',
                              extra=f'<enclosure type="audio/mpeg" url="https://audio.example/{i}.mp3"/>')
                           for i in (1, 2)]))
        self.assertEqual(len({r['url'] for r in rows}), 2)
        self.assertTrue(all('直接音频' in r['extra'] for r in rows))

    def test_atom_published_only_and_explicit_guest(self):
        entry = ('<entry><title>AI</title><link href="https://example.com/one?utm_medium=rss"/>'
                 '<updated>2026-12-20T00:00:00Z</updated><author><name>Editor</name></author>'
                 '<p:person role="guest">Pat</p:person><summary>16:05 00:00 Intro 02:10 AI 04:50 News 11:13 End</summary>')
        rows = parse(('<feed xmlns="http://www.w3.org/2005/Atom" xmlns:p="urn:podcast"><title>A</title>'
                      + entry + '<published>2026-12-18T11:00:00Z</published></entry>'
                      + entry.replace('one?', 'two?') + '</entry></feed>').encode())
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]['url'], 'https://example.com/one')
        self.assertIn('2026-12-18', rows[0]['date'])
        self.assertIn('标注嘉宾 Pat', rows[0]['extra'])
        self.assertIn('00:00、02:10、04:50、11:13', rows[0]['extra'])
        self.assertEqual(rows[0]['extract']['authors'], [])

    def test_mixed_channel_and_unsafe_links(self):
        rows = parse(rss(ep(1, 'F1 racing'), ep(2, 'Claude Code'), ep(3, href='javascript:bad'),
                         ep(4, href='https://somebody@fake.example/post')), mixed=True)
        self.assertEqual([r['title'] for r in rows], ['Claude Code'])

    def test_source_failures_are_isolated(self):
        specs = [dict(SPEC, feed=f'https://example.org/{i}') for i in range(4)]
        def fetch(url):
            if url.endswith('0'):
                raise TimeoutError('no data')
            if url.endswith('1'):
                return b'<!DOCTYPE xml><rss/>'
            if url.endswith('2'):
                return rss(ep()).replace(b'A Podcast', b'Unrelated')
            today = format_datetime(datetime.now(timezone.utc)-timedelta(days=1))
            return rss(ep().replace(format_datetime(NOW-timedelta(days=1)), today))
        rows, stats = podcasts.collect(specs, fetch)
        self.assertEqual([bool(s['error']) for s in stats], [True, True, True, False])
        self.assertEqual([r['kind'] for r in rows], ['播客'])


if __name__ == '__main__':
    unittest.main()
