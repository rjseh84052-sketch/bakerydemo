"""keep.md 3. 빵"""
import re

from .base import PinnedTestCase, main_of, text_of

# (slug, 목록 제목, 원산지, 종류) — keep.md 3번. 목록 순서(-first_published_at)
BREADS = [
    ('bolani', 'Bolani', 'Afghanistan', 'Flatbread'),
    ('black-bread', 'Black bread', 'Scandinavia', 'Rye bread'),
    ('bhakri', 'Bhakri', 'India Pakistan', 'Unleavened Flatbread'),
    ('bazin', 'Bazin', 'Libya', 'Unleavened bread'),
    ('bammy', 'Bammy', 'Jamaica', 'Flatbread'),
    ('baguette-french-stick-french-bread', 'Baguette', 'France', 'Yeast bread'),
    ('bagel', 'Bagel', 'Polish/Ashkenazi Jewish', 'Yeast bread'),
    ('arepa', 'Arepa', 'South America (Northern)', 'Cornbread'),
    ('appam-hoppers', 'Appam', 'India (Kerala) Sri Lanka', 'Varies widely'),  # DB 줄바꿈이 화면에서 한 칸 공백
    ('anpan', 'Anpan', 'Japan', 'Sweet bun'),
    ('anadama-bread', 'Anadama', 'United States (New England)', 'Yeast bread'),
]


class BreadTests(PinnedTestCase):
    # 3. 빵: /breads/ 11개가 한 쪽에 순서대로, 카드에 Origin 과 Type
    def test_list_order_and_card_origin_type(self):
        resp = self.client.get('/breads/')
        self.assertEqual(resp.status_code, 200)
        html = main_of(resp.content)
        cards = re.findall(r'(?s)<a href="/breads/([^/"]+)/" class="[^"]*bread-list-item">(.*?)</a>', html)
        self.assertEqual([c[0] for c in cards], [b[0] for b in BREADS])
        for (slug, body), (_s, title, origin, btype) in zip(cards, BREADS):
            self.assertEqual(text_of(re.search(r'<h2>(.*?)</h2>', body).group(1)), title, slug)
            self.assertEqual(text_of(re.search(r'<span>Origin</span>(.*?)</li>', body, re.S).group(1)), origin, slug)
            self.assertEqual(text_of(re.search(r'<span>Type</span>(.*?)</li>', body, re.S).group(1)), btype, slug)
        t = text_of(html)
        self.assertIn('previous 1 (current) next', t)

    # 3. 빵: ?page=2 와 ?page=abc 도 200으로 같은 1쪽
    def test_list_page_params_show_first_page(self):
        first = [m for m in re.findall(r'href="/breads/([^/"]+)/"', main_of(self.client.get('/breads/').content))]
        for q in ('?page=2', '?page=abc'):
            resp = self.client.get('/breads/' + q)
            self.assertEqual(resp.status_code, 200, q)
            self.assertEqual(re.findall(r'href="/breads/([^/"]+)/"', main_of(resp.content)), first, q)

    # 3. 빵: 상세 화면의 원산지와 종류 11개, 재료(Ingredients) 구역은 없음
    def test_detail_origin_type_and_no_ingredients(self):
        for slug, title, origin, btype in BREADS:
            resp = self.client.get('/breads/%s/' % slug)
            self.assertEqual(resp.status_code, 200, slug)
            main = main_of(resp.content)
            self.assertEqual(text_of(re.search(r'<h1[^>]*>(.*?)</h1>', main, re.S).group(1)), title, slug)
            self.assertEqual(text_of(re.search(r'<h4>Origin</h4>\s*<p>(.*?)</p>', main, re.S).group(1)), origin, slug)
            self.assertEqual(text_of(re.search(r'<h4>Type</h4>\s*<p>(.*?)</p>', main, re.S).group(1)), btype, slug)
            self.assertNotIn('Ingredients', text_of(main), slug)
