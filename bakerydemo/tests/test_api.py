"""keep.md 7. 외부 연동 API (/api/v2/...)

저장본(expected/api-*.json = ../notes/baseline 의 복사)과 키 순서까지 완전히 같아야 한다.
요청은 harness/compare_api.py 로 「그 요청이 저장본과 똑같은 응답을 낸다」는 것을 원본에서 확인한 것만 쓴다
(저장할 때의 요청 문자열이 기록돼 있지 않으므로 응답 내용이 같은 요청을 찾아 쓴다).
"""
import json
from collections import OrderedDict

from .base import PinnedTestCase, expected_path

CONFIRMED = [
    ('api-pages.json', '/api/v2/pages/'),
    ('api-pages-offset20.json', '/api/v2/pages/?limit=20&offset=20'),
    ('api-page-60.json', '/api/v2/pages/60/'),
    ('api-page-62.json', '/api/v2/pages/62/'),
    ('api-page-34.json', '/api/v2/pages/34/'),
    ('api-page-64.json', '/api/v2/pages/64/'),
    ('api-page-69.json', '/api/v2/pages/69/'),
    ('api-pages-blog-all-fields.json', '/api/v2/pages/?type=blog.BlogPage&fields=*'),
    ('api-pages-search-yeast.json', '/api/v2/pages/?search=yeast'),
    ('api-pages-child-of-61.json', '/api/v2/pages/?child_of=61'),
    ('api-images.json', '/api/v2/images/'),
    ('api-documents.json', '/api/v2/documents/'),
]


def load(fname):
    with open(expected_path(fname), 'rb') as f:
        return json.loads(f.read().decode('utf-8'), object_pairs_hook=OrderedDict)


class ApiTests(PinnedTestCase):
    # 7. API: 저장된 응답 12개와 키 이름·값·목록 순서가 모두 같다
    def test_responses_equal_saved_json(self):
        for fname, url in CONFIRMED:
            resp = self.client.get(url)
            self.assertEqual(resp.status_code, 200, url)
            self.assertIn('application/json', resp['Content-Type'], url)
            got = json.loads(resp.content.decode('utf-8'), object_pairs_hook=OrderedDict)
            self.assertEqual(got, load(fname), '%s (%s)' % (fname, url))

    # 7. API: /api/v2/pages/ 요약 — total_count 30, 기본 20개, 항목 키, 첫 항목, 사이트 레코드 주소
    def test_pages_summary(self):
        data = self.client.get('/api/v2/pages/').json()
        self.assertEqual(list(data), ['meta', 'items'])
        self.assertEqual(data['meta'], {'total_count': 30})
        self.assertEqual(len(data['items']), 20)
        first = data['items'][0]
        self.assertEqual(list(first), ['id', 'meta', 'title'])
        self.assertEqual(list(first['meta']), ['type', 'detail_url', 'html_url', 'slug', 'first_published_at', 'locale'])
        self.assertEqual((first['id'], first['title'], first['meta']['type'], first['meta']['slug'],
                          first['meta']['first_published_at'], first['meta']['locale']),
                         (60, 'Welcome to the Wagtail Bakery!', 'base.HomePage', 'home',
                          '2019-02-10T16:24:31.388000Z', 'en'))
        # 요청 호스트가 아니라 사이트 레코드(127.0.0.1:8000)에서 나온다
        self.assertEqual(first['meta']['detail_url'], 'http://127.0.0.1:8000/api/v2/pages/60/')
        self.assertTrue(first['meta']['html_url'].startswith('http://127.0.0.1:8000/'))

    # 7. API: keep.md 의 오류 응답 6종 (상태 코드와 메시지)
    def test_error_responses(self):
        cases = [
            ('/api/v2/pages/?limit=50', 400, 'limit cannot be higher than 20'),
            ('/api/v2/pages/99999/', 404, 'No Page matches the given query.'),
            ('/api/v2/pages/?limit=abc', 400, 'limit must be a positive integer'),
            ('/api/v2/pages/?type=nope.Nope', 400, "type doesn't exist"),
            ('/api/v2/pages/?order=bogus', 400, "cannot order by 'bogus' (unknown field)"),
            ('/api/v2/pages/?type=breads.BreadPage&fields=origin,bread_type', 400, 'unknown fields: bread_type, origin'),
        ]
        for url, status, message in cases:
            resp = self.client.get(url)
            self.assertEqual(resp.status_code, status, url)
            self.assertEqual(resp.json(), {'message': message}, url)

    # 7. API: 빵 원산지·매장 주소 같은 사용자 정의 필드는 노출하지 않는다(400)
    def test_custom_fields_not_exposed(self):
        resp = self.client.get('/api/v2/pages/?type=locations.LocationPage&fields=address,lat_long')
        self.assertEqual(resp.status_code, 400)
        self.assertIn('unknown fields', resp.json()['message'])
