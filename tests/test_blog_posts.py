import unittest

from scripts.sync_blog_posts import START, END, build_list, update_readme


class FeedTests(unittest.TestCase):
    def feed(self, link='https://jacks-aiblog.tistory.com/2'):
        return f'<rss><channel><item><title>학습 [예제]</title><link>{link}</link><pubDate>Fri, 13 Nov 2026 20:30:00 +0900</pubDate></item></channel></rss>'

    def test_replaces_only_the_selected_section(self):
        source = '소개\n' + START + '\n이전 글\n' + END + '\n프로젝트'
        result = update_readme(source, build_list(self.feed()))
        self.assertIn('학습 \\[예제\\]', result)
        self.assertTrue(result.startswith('소개\n'))
        self.assertTrue(result.endswith('\n프로젝트'))
        self.assertNotIn('이전 글', result)

    def test_untrusted_link_empty_feed_and_missing_markers_fail_closed(self):
        for value in [self.feed('https://evil.test/2'), '<rss><channel/></rss>']:
            with self.subTest(value=value), self.assertRaises(ValueError):
                build_list(value)
        with self.assertRaises(ValueError):
            update_readme('소개만 있습니다', '새 글')

    def test_blog_page_links_are_skipped_not_fatal(self):
        item = lambda t, l: f'<item><title>{t}</title><link>{l}</link><pubDate>Fri, 20 Nov 2026 12:00:00 +0900</pubDate></item>'
        data = '<rss><channel>' + item('소개', 'https://jacks-aiblog.tistory.com/pages/about') + item('글', 'https://jacks-aiblog.tistory.com/8') + '</channel></rss>'
        result = build_list(data)
        self.assertIn('/8)', result)
        self.assertNotIn('pages/about', result)

    def test_double_encoded_titles_become_plain_characters(self):
        # 티스토리 RSS는 제목을 두 번 인코딩해 보내기도 한다.
        for raw in ['이름&amp;amp;middot;위치', '이름&amp;middot;위치', '이름·위치']:
            with self.subTest(raw=raw):
                self.assertIn('[이름·위치]', build_list(self.feed().replace('학습 [예제]', raw)))
        result = build_list(self.feed().replace('학습 [예제]', '&amp;amp;lt;b&amp;amp;gt; &amp;amp;#91;x&amp;amp;#93;'))
        self.assertIn('&lt;b&gt; \\[x\\]', result)


if __name__ == '__main__':
    unittest.main()
