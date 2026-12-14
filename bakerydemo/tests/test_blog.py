"""keep.md 2. 블로그 (글 순서, 태그 목록, 태그별 글과 순서)"""
import re

from .base import PinnedTestCase, main_of, ordered_unique, text_of

POSTS = ['icelandic-baking', 'desserts-benefits', 'bread-circuses', 'joy-baking-soda', 'sliced-bread', 'wild-yeast']
TITLES = ['The Great Icelandic Baking Show', 'Desserts with Benefits', 'Bread and Circuses',
          'The Joy of (Baking) Soda', 'The Greatest Thing Since Sliced Bread', 'Tracking Wild Yeast']
LISTED_TAGS = ['baking', 'dessert', 'fermentation', 'fire', 'grain', 'sandwich', 'soda', 'yeast']
# 태그 화면의 글 순서는 날짜순이 아니라 페이지 트리 순서다(keep.md 2번 표 그대로)
BY_TAG = {
    'yeast': ['wild-yeast', 'bread-circuses', 'joy-baking-soda'],
    'fermentation': ['wild-yeast', 'icelandic-baking'],
    'grain': ['icelandic-baking', 'joy-baking-soda'],
    'baking': ['sliced-bread'],
    'soda': ['joy-baking-soda'],
    'sandwich': ['sliced-bread'],
    'dessert': ['desserts-benefits'],
    'fire': ['bread-circuses'],
    'pineapple': [], 'bike': [], 'economics': [], 'europe': [], 'pie': [],
}


def post_slugs(content):
    return ordered_unique(re.findall(r'href="/blog/(?!tags/)([^/"]+)/"', main_of(content)))


class BlogTests(PinnedTestCase):
    # 2. 블로그: /blog/ 글 순서(-date_published) 6개
    def test_blog_index_post_order(self):
        resp = self.client.get('/blog/')
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(post_slugs(resp.content), POSTS)
        titles = re.findall(r'<h2 class="blog-list-title">(.*?)</h2>', resp.content.decode())
        self.assertEqual(titles, TITLES)
        self.assertIn('Wagtail Bakeries Blog', re.search(r'<title>(.*?)</title>', resp.content.decode(), re.S).group(1))

    # 2. 블로그: /blog/ 에 보이는 태그 8개(이름순), 링크 형태 /blog/tags/<slug> (끝 슬래시 없음)
    def test_blog_index_tags(self):
        html = self.client.get('/blog/').content.decode()
        links = re.findall(r'<li><a href="(/blog/tags/[^"]+)">([^<]+)</a></li>', html)
        self.assertEqual(links, [('/blog/tags/%s' % t, t) for t in LISTED_TAGS])

    # 2. 블로그: 끝 슬래시 없는 태그 링크를 따라가면 /blog/tags/baking/ 으로 이동해 200
    def test_tag_link_without_slash_redirects_to_slash(self):
        resp = self.client.get('/blog/tags/baking', follow=True)
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp.redirect_chain[-1][0], '/blog/tags/baking/')

    # 2. 블로그: 태그별 글 목록과 순서 (13개 태그 모두)
    def test_posts_by_tag_and_order(self):
        for tag, expected in BY_TAG.items():
            resp = self.client.get('/blog/tags/%s/' % tag)
            self.assertEqual(resp.status_code, 200, tag)
            self.assertEqual(post_slugs(resp.content), expected, tag)
            self.assertIn('Viewing all blog posts by %s' % tag, text_of(main_of(resp.content)), tag)

    # 2. 블로그: 없는 태그 → 302 /blog/ 와 안내 문구, /blog/tags/ → 302 /blog/
    def test_unknown_tag_redirects_with_message(self):
        resp = self.client.get('/blog/tags/nope/')
        self.assertEqual((resp.status_code, resp['Location']), (302, '/blog/'))
        resp = self.client.get('/blog/tags/nope/', follow=True)
        self.assertEqual(resp.status_code, 200)
        self.assertIn('There are no blog posts tagged with "nope"', text_of(resp.content))
        resp = self.client.get('/blog/tags/')
        self.assertEqual((resp.status_code, resp['Location']), (302, '/blog/'))

    # 2. 블로그: 글 /blog/wild-yeast/ 제목, 작성자 Roberta Johnson, 태그 단추 yeast · fermentation
    def test_post_detail_wild_yeast(self):
        resp = self.client.get('/blog/wild-yeast/')
        self.assertEqual(resp.status_code, 200)
        main = main_of(resp.content)
        self.assertEqual([text_of(x) for x in re.findall(r'(?s)<h1[^>]*>(.*?)</h1>', main)][:1], ['Tracking Wild Yeast'])
        self.assertIn('Roberta Johnson', text_of(main))
        self.assertEqual(ordered_unique(re.findall(r'href="/blog/tags/([^/"]+)', main)), ['yeast', 'fermentation'])
