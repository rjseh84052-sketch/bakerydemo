"""keep.md 4. 매장 (영업시간, 주소, 영업 상태 문구)"""
import datetime as real_datetime
import re
from unittest import mock

from .base import PinnedTestCase, main_of, text_of

LOCATIONS = [  # (slug, 화면 제목) — 목록 순서
    ('akranes', 'Akranes'), ('new-york', 'Hof'), ('hofn', 'Höfn'),
    ('reykjavik', 'Reykjavik'), ('wellington', 'Selfoss'), ('london', 'Vik'),
]
DAYS = ['MON', 'TUES', 'WED', 'THUR', 'FRI', 'SAT', 'SUN']
_A = ['9 a.m. - 6 p.m.', '9 a.m. - 8 p.m.', '6 a.m. - 6 p.m.', '9 a.m. - 10 p.m.', '9 a.m. - 6 p.m.', '9 a.m. - 1 p.m.', 'Closed']
HOURS = {
    'akranes': _A, 'hofn': _A, 'reykjavik': _A,
    'new-york': ['8 a.m. - 6 p.m.', '8 a.m. - 8 p.m.', '8 a.m. - 8 p.m.', '8 a.m. - 5 p.m.', '8 a.m. - 5 p.m.', 'Closed', 'Closed'],
    'wellington': ['8 a.m. - 6 p.m.', 'Closed', '9 a.m. - 6 p.m.', '9 a.m. - 6 p.m.', '9 a.m. - 6 p.m.', '7 a.m. - 1 p.m.', 'Closed'],
    'london': ['6 a.m. - 8 p.m.', '5 a.m. - 9 p.m.', '8 a.m. - 6 p.m.', '7 a.m. - 7 p.m.', 'Closed', '7 a.m. - 7 p.m.', '9 a.m. - noon'],
}
ADDRESS = {
    'akranes': 'Skagabraut 43, 300 Akranes, Iceland',
    'new-york': 'Hof 2, Lækjarhús, 785 Öræfi, Iceland',
    'hofn': 'Hafnarbraut, 780 Höfn í Hornafirði, Iceland',
    'reykjavik': 'Laugavegur 36, 101 Reykjavík, Iceland',
    'wellington': 'Eyravegur, 800 Selfoss, Iceland',
    'london': 'Klettsvegi 1, 870 Vík, Iceland',
}


def frozen(dt):
    """locations.models 의 datetime.now() 만 고정한다(앱 코드는 그대로)."""
    fake = mock.Mock(wraps=real_datetime.datetime)
    fake.now.return_value = dt
    return mock.patch('bakerydemo.locations.models.datetime', fake)


class LocationTests(PinnedTestCase):
    # 4. 매장: 목록 순서와 화면 제목(slug 와 제목이 다르다)
    def test_list_order_titles_and_addresses(self):
        resp = self.client.get('/locations/')
        self.assertEqual(resp.status_code, 200)
        main = main_of(resp.content)
        self.assertEqual(re.findall(r'href="/locations/([^/"]+)/"', main)[:0], [])
        slugs = []
        for s in re.findall(r'href="/locations/([^/"]+)/"', main):
            if s not in slugs:
                slugs.append(s)
        self.assertEqual(slugs, [s for s, _ in LOCATIONS])
        t = text_of(main)
        for slug, title in LOCATIONS:
            self.assertIn(title, t)
            self.assertIn(ADDRESS[slug], t, slug)

    # 4. 매장: 영업시간 표시(요일별) 6곳, 주소, 제목
    def test_detail_hours_address_title(self):
        for slug, title in LOCATIONS:
            resp = self.client.get('/locations/%s/' % slug)
            self.assertEqual(resp.status_code, 200, slug)
            main = main_of(resp.content)
            self.assertEqual(text_of(re.search(r'<h1[^>]*>(.*?)</h1>', main, re.S).group(1)), title, slug)
            rows = re.findall(r'<span class="day">(\w+)</span>:\s*<span class="hours">(.*?)</span>', main, re.S)
            self.assertEqual([(d, text_of(h)) for d, h in rows], list(zip(DAYS, HOURS[slug])), slug)
            self.assertIn(ADDRESS[slug], text_of(re.search(r'(?s)<address>.*?</address>', main).group(0)), slug)

    # 4. 매장: 2026-12-14(월) 14:13:08 에 6곳 모두 「This location is currently open」 (keep.md 확인 시각)
    def test_all_open_on_monday_afternoon(self):
        with frozen(real_datetime.datetime(2026, 12, 14, 14, 13, 8)):
            for slug, _t in LOCATIONS:
                t = text_of(main_of(self.client.get('/locations/%s/' % slug).content))
                self.assertIn('This location is currently open', t, slug)
                self.assertNotIn('currently closed', t, slug)

    # 4. 매장: 영업시간 밖 문구. keep.md 에서는 미확인이던 항목이다 — 소스 문구(location_page.html)와
    #    시각을 일요일 03:00 으로 고정해 원본 코드가 내는 화면을 확인한 것이다.
    def test_closed_phrase_on_sunday_night(self):
        with frozen(real_datetime.datetime(2026, 12, 13, 3, 0, 0)):
            for slug, _t in LOCATIONS:
                t = text_of(main_of(self.client.get('/locations/%s/' % slug).content))
                self.assertIn('Sorry, this location is currently closed', t, slug)
                self.assertNotIn('currently open', t, slug)
