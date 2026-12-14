"""keep.md 8. 데이터 (페이지 31개 · 이미지 37개 등) — ../notes/baseline/db-summary.txt 와 비교

검색 기록, 세션, 로그, 마이그레이션 기록은 비교에서 제외한다.
"""
import ast
import re

from taggit.models import Tag
from wagtail.contrib.forms.models import FormSubmission
from wagtail.core.models import Page
from wagtail.images import get_image_model

from bakerydemo.base.models import People
from bakerydemo.blog.models import BlogPage, BlogPageTag
from bakerydemo.breads.models import BreadIngredient, BreadPage, BreadType, Country
from bakerydemo.locations.models import LocationOperatingHours, LocationPage

from .base import PinnedTestCase, expected_path


def section(title_prefix):
    with open(expected_path('db-summary.txt'), encoding='utf-8') as f:
        lines = f.read().splitlines()
    start = next(i for i, l in enumerate(lines) if l.startswith('## ' + title_prefix))
    rows = []
    for l in lines[start + 1:]:
        if l.startswith('## '):
            break
        if l.startswith('('):
            rows.append(ast.literal_eval(l))
    return rows


class DataTests(PinnedTestCase):
    # 8. 데이터: 페이지 31개(루트 포함), 이미지 37개
    def test_page_and_image_counts(self):
        self.assertEqual(Page.objects.count(), 31)
        self.assertEqual(get_image_model().objects.count(), 37)

    # 8. 데이터: 글 6 · 빵 11 · 매장 6 · 영업시간 42 · 태그 13 · 글-태그 12 · 작성자 4 · 빵 종류 18 · 원산지 25 · 재료 5 · 제출 1
    def test_other_row_counts(self):
        expected = [
            (BlogPage, 6), (BreadPage, 11), (LocationPage, 6), (LocationOperatingHours, 42), (Tag, 13),
            (BlogPageTag, 12), (People, 4), (BreadType, 18), (Country, 25), (BreadIngredient, 5),
            (FormSubmission, 1),
        ]
        for model, n in expected:
            self.assertEqual(model.objects.count(), n, model.__name__)

    # 8. 데이터: 페이지 목록(id, url_path, title, live, show_in_menus)이 db-summary.txt 와 같다
    def test_page_list_matches_summary(self):
        rows = section('페이지')
        self.assertEqual(len(rows), 31)
        got = [(p.id, p.url_path, p.title, int(p.live), int(p.show_in_menus))
               for p in Page.objects.all().order_by('id')]
        self.assertEqual(sorted((r[0], r[1], r[2], r[3], r[4]) for r in rows), got)

    # 8. 데이터: 이미지 목록(id, 제목, 파일, 크기)이 db-summary.txt 와 같다
    def test_image_list_matches_summary(self):
        rows = section('이미지')
        self.assertEqual(len(rows), 37)
        got = [(i.id, i.title, i.file.name, i.width, i.height) for i in get_image_model().objects.order_by('id')]
        self.assertEqual(sorted(r[:5] for r in rows), got)
