"""keep.md 9. 홈 · Gallery · About (제목과 주요 문구)"""
import re

from .base import PinnedTestCase, main_of, text_of


class HomeGalleryAboutTests(PinnedTestCase):
    def h1(self, main):
        return text_of(re.search(r'(?s)<h1[^>]*>(.*?)</h1>', main).group(1))

    # 9. 홈: 빵 배경 이미지, 제목, 소개 문구, 「Learn more about Wagtail」 버튼
    def test_home(self):
        resp = self.client.get('/')
        self.assertEqual(resp.status_code, 200)
        main = main_of(resp.content)
        self.assertEqual(self.h1(main), 'Welcome to the Wagtail Bakery!')
        t = text_of(main)
        self.assertIn('A sample site designed to demonstrate the capabilities of the Wagtail Content Management System.', t)
        self.assertIn('Learn more about Wagtail', t)
        self.assertRegex(resp.content.decode(), r'background-image:url\(\'/media/images/[^\']+\'\)')

    # 9. Gallery: 제목, 소개 문구, 빵 사진 목록(사진이 있다)
    def test_gallery(self):
        resp = self.client.get('/gallery/')
        self.assertEqual(resp.status_code, 200)
        main = main_of(resp.content)
        self.assertEqual(self.h1(main), 'Gallery')
        self.assertIn('Some of our best-baked images, from around the world.', text_of(main))
        self.assertGreaterEqual(len(re.findall(r'<img [^>]*src="/media/images/', main)), 1)

    # 9. About: 단체 사진, 제목, 「Welcome to the Wagtail Demo Site!」 문구
    def test_about(self):
        resp = self.client.get('/about/')
        self.assertEqual(resp.status_code, 200)
        main = main_of(resp.content)
        self.assertEqual(self.h1(main), 'About')
        self.assertIn('Welcome to the Wagtail Demo Site!', text_of(main))
        self.assertRegex(resp.content.decode(), r'/media/images/')
