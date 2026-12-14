"""keep.md 1. 메뉴"""
import re

from django.contrib.staticfiles import finders

from .base import PinnedTestCase, main_of, ordered_unique, text_of

MENU = [
    ('/breads/', 'Breads'), ('/locations/', 'Locations'), ('/blog/', 'Blog'),
    ('/gallery/', 'Gallery'), ('/contact-us/', 'Contact Us'), ('/about/', 'About'),
]
H1 = {
    '/': 'Welcome to the Wagtail Bakery!', '/breads/': 'Breads', '/locations/': 'Locations',
    '/blog/': 'Blog', '/gallery/': 'Gallery', '/contact-us/': 'Contact Us', '/about/': 'About',
}


class MenuTests(PinnedTestCase):
    def nav_links(self, html):
        nav = re.search(r'(?s)<nav class="collapse navbar-collapse" id="main-navigation".*?</nav>', html).group(0)
        return re.findall(r'<a href="([^"]+)" role="menuitem">(.*?)</a>', nav)

    # 1. 메뉴: 머리글 메뉴 6개와 순서, 하위(드롭다운) 메뉴 없음
    def test_header_menu_items_and_order(self):
        for url in H1:
            html = self.client.get(url).content.decode()
            self.assertEqual(self.nav_links(html), MENU, url)
            nav = re.search(r'(?s)<nav class="collapse navbar-collapse" id="main-navigation".*?</nav>', html).group(0)
            self.assertEqual(nav.count('<ul'), 1, '하위 메뉴가 없어야 한다: ' + url)

    # 1. 메뉴: 로고 The Wagtail Bakery 는 / 로 연결, 홈은 메뉴 항목이 아니다
    def test_logo_links_home_and_home_is_not_a_menu_item(self):
        html = self.client.get('/blog/').content.decode()
        self.assertIn('<a href="/" class="logo">The Wagtail Bakery</a>', html)
        self.assertNotIn('/', [h for h, _ in self.nav_links(html)])

    # 1. 메뉴: 7개 경로가 모두 200이고 화면 제목(h1)이 같다
    def test_seven_paths_ok_with_h1(self):
        for url, title in H1.items():
            resp = self.client.get(url)
            self.assertEqual(resp.status_code, 200, url)
            h1s = [text_of(x) for x in re.findall(r'(?s)<h1[^>]*>(.*?)</h1>', main_of(resp.content))]
            self.assertEqual(h1s[:1], [title], url)

    # 1. 메뉴: 현재 화면의 메뉴 항목에 active, 홈은 없음
    def test_active_menu_item(self):
        for url, label in MENU:
            html = self.client.get(url).content.decode()
            actives = re.findall(r'<li class="presentation \w+ active">\s*<a href="([^"]+)"', html)
            self.assertEqual(actives, [url], url)
        html = self.client.get('/').content.decode()
        self.assertNotIn('active"', re.search(r'(?s)<nav class="collapse navbar-collapse".*?</nav>', html).group(0))

    # 1. 메뉴: ☰ 단추 마크업과 동작에 쓰는 정적 파일 (실제 클릭은 수동 확인: CONTRACT C-6)
    def test_toggle_button_markup_and_scripts(self):
        html = self.client.get('/blog/').content.decode()
        btn = re.search(r'(?s)<button[^>]*navbar-toggle[^>]*>', html).group(0)
        for part in ('navbar-toggle collapsed', 'data-toggle="collapse"', 'data-target="#main-navigation"',
                     'aria-expanded="false"'):
            self.assertIn(part, btn)
        self.assertIn('/static/js/bootstrap.min.js', html)
        self.assertIn('/static/js/jquery-1.12.4.min.js', html)
        self.assertIsNotNone(finders.find('js/bootstrap.min.js'))
        self.assertIsNotNone(finders.find('js/jquery-1.12.4.min.js'))
