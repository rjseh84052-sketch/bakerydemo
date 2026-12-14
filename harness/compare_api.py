"""저장된 원본 API 응답(../notes/baseline/api-*.json)과 같은 요청인지 확인하고 비교한다.

사용(저장소 루트, 복사 DB 설정으로):
  $env:PYTHONPATH = "..\\work\\cfg"; $env:DJANGO_SETTINGS_MODULE = "copy_settings"
  .\\.venv\\Scripts\\python.exe -X utf8 harness\\compare_api.py [--expected bakerydemo\\tests\\expected]

파일마다 후보 요청을 하나씩 보내 응답 JSON이 저장본과 완전히 같은 요청을 찾는다(키 이름·값·목록 순서).
- 같은 요청을 찾으면 「요청 확인됨」. 그 요청만 회귀 테스트가 쓴다.
- 못 찾으면 「요청 미확인」. 가장 가까운 후보와 첫 차이를 보여 준다. 비교를 억지로 맞추지 않는다.
쓰기는 임시 폴더의 DB 사본에서만 일어난다(원본·복사 DB는 읽기만).
종료 코드: 모든 파일의 요청이 확인되고 일치하면 0, 아니면 1.
"""
import argparse
import json
import os
import sys

sys.path.insert(0, os.getcwd())

import django  # noqa: E402

django.setup()
from django.test import Client  # noqa: E402
from django.test.utils import setup_test_environment  # noqa: E402

from bakerydemo.tests import pinned  # noqa: E402

# 파일 → 후보 요청(앞에 있는 것이 keep.md 7번의 기록과 가장 가깝다)
CANDIDATES = {
    'api-pages.json': ['/api/v2/pages/'],
    'api-pages-offset20.json': ['/api/v2/pages/?limit=20&offset=20', '/api/v2/pages/?offset=20'],
    'api-page-60.json': ['/api/v2/pages/60/'],
    'api-page-62.json': ['/api/v2/pages/62/'],
    'api-page-34.json': ['/api/v2/pages/34/'],
    'api-page-64.json': ['/api/v2/pages/64/'],
    'api-page-69.json': ['/api/v2/pages/69/'],
    'api-pages-blog-all-fields.json': ['/api/v2/pages/?type=blog.BlogPage&fields=*',
                                       '/api/v2/pages/?fields=*&type=blog.BlogPage'],
    'api-pages-search-yeast.json': ['/api/v2/pages/?search=yeast'],
    'api-pages-child-of-61.json': ['/api/v2/pages/?child_of=61'],
    'api-images.json': ['/api/v2/images/'],
    'api-documents.json': ['/api/v2/documents/'],
}


def first_diff(a, b, path='$'):
    if type(a) is not type(b):
        return '%s: 형식 %s != %s' % (path, type(a).__name__, type(b).__name__)
    if isinstance(a, dict):
        if list(a.keys()) != list(b.keys()):
            sa, sb = set(a), set(b)
            return '%s: 키 차이 (응답에만 %s / 저장본에만 %s)%s' % (
                path, sorted(sa - sb), sorted(sb - sa), '' if sa != sb else ' — 키 순서만 다름')
        for k in a:
            d = first_diff(a[k], b[k], '%s.%s' % (path, k))
            if d:
                return d
        return None
    if isinstance(a, list):
        if len(a) != len(b):
            return '%s: 길이 %d != %d' % (path, len(a), len(b))
        for i, (x, y) in enumerate(zip(a, b)):
            d = first_diff(x, y, '%s[%d]' % (path, i))
            if d:
                return d
        return None
    return None if a == b else '%s: %r != %r' % (path, a, b)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--expected', default=os.path.join('bakerydemo', 'tests', 'expected'))
    args = ap.parse_args()
    setup_test_environment()
    results = {}
    with pinned.TempCopy() as tc:
        client = Client()
        for fname, urls in CANDIDATES.items():
            path = os.path.join(args.expected, fname)
            with open(path, 'rb') as f:
                saved = json.loads(f.read().decode('utf-8'))
            best = None
            for url in urls:
                resp = client.get(url)
                try:
                    got = json.loads(resp.content.decode('utf-8'))
                except ValueError:
                    got = None
                d = 'JSON 아님(HTTP %d)' % resp.status_code if got is None else first_diff(got, saved)
                if resp.status_code == 200 and d is None:
                    best = (url, None)
                    break
                if best is None:
                    best = (url, d)
            results[fname] = best
    unchanged = tc.source_unchanged()
    bad = 0
    for fname, (url, diff) in results.items():
        if diff is None:
            print('요청 확인됨  %-34s <- %s' % (fname, url))
        else:
            bad += 1
            print('요청 미확인  %-34s 가장 가까운 후보 %s\n             첫 차이: %s' % (fname, url, diff))
    print('요약: 확인됨 %d / %d, 미확인 %d' % (len(results) - bad, len(results), bad))
    print('출처 DB 변경 없음: %s' % unchanged)
    return 0 if bad == 0 and unchanged else 1


if __name__ == '__main__':
    sys.exit(main())
