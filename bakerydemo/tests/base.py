"""회귀 테스트 공통 도구.

기대값은 ../notes/keep.md 와 ../notes/baseline/ 에서 옮긴 것이다(근거는 각 테스트 위 주석).
이 테스트는 복사 DB 설정으로만 의미가 있다:
  $env:PYTHONPATH = "..\\work\\cfg"; $env:DJANGO_SETTINGS_MODULE = "copy_settings"
기본 manage.py test(빈 DB)로 돌리면 setUp 에서 원인을 알려 주고 실패한다.
"""
import html
import os
import re

from django.db import connection
from django.test import TestCase

EXPECTED_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'expected')


def expected_path(name):
    return os.path.join(EXPECTED_DIR, name)


def main_of(content):
    h = content.decode('utf-8') if isinstance(content, bytes) else content
    m = re.search(r'(?s)<main.*?</main>', h)
    return m.group(0) if m else h


def text_of(content):
    """태그, script, svg를 지우고 공백을 하나로 줄인 화면 글자."""
    h = content.decode('utf-8') if isinstance(content, bytes) else content
    h = re.sub(r'(?s)<script.*?</script>|<style.*?</style>|<svg.*?</svg>|<!--.*?-->', ' ', h)
    h = re.sub(r'<[^>]+>', ' ', h)
    return re.sub(r'\s+', ' ', html.unescape(h)).strip()


def ordered_unique(items):
    seen, out = set(), []
    for i in items:
        if i not in seen:
            seen.add(i)
            out.append(i)
    return out


class PinnedTestCase(TestCase):
    """원본 데이터가 든 임시 DB에서 돈다. 빈 DB면 실패로 알린다."""

    def setUp(self):
        from wagtail.core.models import Page
        name = str(connection.settings_dict['NAME'])
        if not name.endswith('pinned.sqlite3') or not Page.objects.filter(pk=60).exists():
            self.fail(
                '원본 데이터가 든 임시 DB가 아니다(DB=%s). 복사 DB 설정으로 실행해야 한다: '
                '$env:PYTHONPATH = "..\\work\\cfg"; $env:DJANGO_SETTINGS_MODULE = "copy_settings"' % name)

    def page(self, url, **kw):
        resp = self.client.get(url, **kw)
        return resp
