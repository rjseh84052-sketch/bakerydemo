"""keep.md 5. 검색

빵 검색은 세 가지로 동작한다(keep.md 5번, 2026-12-14 정정):
 1. 빵 이름(제목)으로는 검색된다.
 2. 본문 단어로는 검색되지 않는다(색인의 빵 본문이 비어 있다).
 3. 같은 번호의 이미지 색인 항목 때문에 엉뚱한 빵이 섞여 나온다(2.16.3 SQLite 검색이 항목 종류를 거르지 않음).
테스트는 둘로 나눈다.
 - test_blog_and_location_results_match_keep_md: 블로그·매장 줄(빵 줄은 빼고 비교)
 - test_bread_hits_as_run_on_original: 빵 줄. 오탐(3)도 지금 원본 동작이라 그대로 고정한다.
   목표 버전에서 이 테스트가 깨지면 테스트를 고치지 말고 사용자에게 보고한다.
"""
import re

from .base import PinnedTestCase, main_of, text_of

BLOG = {
    'Tracking Wild Yeast': 'Blog post:', 'Bread and Circuses': 'Blog post:',
    'The Great Icelandic Baking Show': 'Blog post:', 'The Joy of (Baking) Soda': 'Blog post:',
    'The Greatest Thing Since Sliced Bread': 'Blog post:',
}


def results(client, query):
    h = client.get('/search/', {'q': query}).content.decode()
    rows = re.findall(r'<h4>\s*(.*?)\s*<a href="([^"]+)">(.*?)</a>', h, re.S)
    return [(re.sub(r'\s+', ' ', k).strip(), href, text_of(t)) for k, href, t in rows], h


class SearchTests(PinnedTestCase):
    def kinds(self, query, kind=None):
        rows, _ = results(self.client, query)
        return [(k, t) for k, _h, t in rows if kind is None or k != kind]

    # 5. 검색: keep.md 표의 블로그·매장 결과(빵 줄은 제외하고 비교)와 대소문자 무관
    def test_blog_and_location_results_match_keep_md(self):
        expected = {
            'yeast': [('Blog post:', 'Tracking Wild Yeast')],
            'YEAST': [('Blog post:', 'Tracking Wild Yeast')],
            'soda': [('Blog post:', 'Bread and Circuses'), ('Blog post:', 'The Great Icelandic Baking Show'),
                     ('Blog post:', 'The Joy of (Baking) Soda')],
            'baking': [('Blog post:', 'Tracking Wild Yeast'), ('Blog post:', 'Bread and Circuses'),
                       ('Blog post:', 'The Great Icelandic Baking Show'), ('Blog post:', 'The Joy of (Baking) Soda')],
            'bread': [('Blog post:', 'Bread and Circuses'), ('Blog post:', 'The Great Icelandic Baking Show'),
                      ('Blog post:', 'The Joy of (Baking) Soda'),
                      ('Blog post:', 'The Greatest Thing Since Sliced Bread')],
            'Greatest': [('Blog post:', 'The Greatest Thing Since Sliced Bread')],
            'Reykjavik': [('Location:', 'Reykjavik')], 'Akranes': [('Location:', 'Akranes')],
            'Hof': [('Location:', 'Hof')], 'Vik': [('Location:', 'Vik')], 'Selfoss': [('Location:', 'Selfoss')],
        }
        for q, exp in expected.items():
            self.assertEqual(self.kinds(q, kind='Bread'), exp, q)

    # 5. 검색: 빵 결과 — keep.md 5번의 정정된 표(빵 이름으로 나옴, 본문으로 안 나옴, 이미지 번호 겹침 오탐)
    def test_bread_hits_as_run_on_original(self):
        expected = {
            # (1) 빵 이름으로 검색된다
            'bagel': ['Bagel'], 'anadama': ['Anadama'], 'Anpan': ['Anpan'], 'Black': ['Black bread'],
            'Appam': ['Appam'], 'Arepa': ['Arepa'], 'Baguette': ['Baguette'], 'Bammy': ['Bammy'], 'Bazin': ['Bazin'],
            # (3) 같은 번호의 이미지 항목 때문에 섞여 나오는 빵(이미지 42 Baking Soda, 39 Rye Bread, 49 Akranes, 36 Afghan Bolani, 40 Bhakri)
            'bread': ['Bagel', 'Black bread'], 'soda': ['Bammy'], 'baking': ['Bammy'], 'Akranes': ['Bazin'],
            'Bolani': ['Appam', 'Bolani'], 'Bhakri': ['Baguette', 'Bhakri'],
            'yeast': [], 'YEAST': [], 'Greatest': [], 'Reykjavik': [], 'Hof': [], 'Vik': [], 'Selfoss': [],
            # (2) 본문·원산지·종류의 말은 검색되지 않는다(색인의 빵 본문이 비어 있다)
            'Afghanistan': [], 'flatbread': [], 'bun': [],
        }
        for q, exp in expected.items():
            rows, _ = results(self.client, q)
            self.assertEqual([t for k, _h, t in rows if k == 'Bread'], exp, q)
        # 빵이 같이 나오면 빵이 블로그·매장보다 먼저 나온다(페이지 트리 순서)
        rows, _ = results(self.client, 'bread')
        self.assertEqual([k for k, _h, _t in rows], ['Bread', 'Bread'] + ['Blog post:'] * 4)

    # 5. 검색: 결과 링크와 종류 표기
    def test_result_links(self):
        rows, _ = results(self.client, 'yeast')
        self.assertEqual(rows, [('Blog post:', '/blog/wild-yeast/', 'Tracking Wild Yeast')])
        rows, _ = results(self.client, 'Reykjavik')
        self.assertEqual(rows, [('Location:', '/locations/reykjavik/', 'Reykjavik')])

    # 5. 검색: 없는 말은 No results found, 빈 질의와 q 없음은 결과 없음 200
    def test_no_results_and_empty_queries(self):
        resp = self.client.get('/search/', {'q': 'zzzz'})
        self.assertEqual(resp.status_code, 200)
        self.assertIn('No results found', text_of(main_of(resp.content)))
        for url in ('/search/?q=', '/search/', '/search'):
            resp = self.client.get(url, follow=True)
            self.assertEqual(resp.status_code, 200, url)
            rows = re.findall(r'<h4>', main_of(resp.content))
            self.assertEqual(rows, [], url)

    # 5. 검색: page=2 · page=999 · page=abc 는 1쪽과 같은 결과 200
    def test_page_params_show_first_page(self):
        base, _ = results(self.client, 'bread')
        for extra in ('&page=2', '&page=999', '&page=abc'):
            resp = self.client.get('/search/?q=bread' + extra)
            self.assertEqual(resp.status_code, 200, extra)
            rows = re.findall(r'<h4>\s*(.*?)\s*<a href="([^"]+)">', resp.content.decode(), re.S)
            self.assertEqual([h for _k, h in rows], [h for _k, h, _t in base], extra)

    # 5. 검색: 머리글 검색 상자는 /search 로 GET 전송
    def test_header_search_form(self):
        html = self.client.get('/').content.decode()
        form = re.search(r'(?s)<form action="([^"]*)" method="([^"]*)" class="search".*?name="q"', html)
        self.assertEqual((form.group(1), form.group(2)), ('/search', 'get'))
