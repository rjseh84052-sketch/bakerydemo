"""keep.md 6. 문의 (/contact-us/)"""
import re

from django.core import mail
from wagtail.contrib.forms.models import FormSubmission

from .base import PinnedTestCase, main_of, text_of

VALID = {
    'subject': 'baseline-test subject', 'your_name': 'baseline-test',
    'your_email': 'baseline-test@example.com', 'purpose': 'Question', 'body': 'baseline-test body line',
}


class ContactTests(PinnedTestCase):
    # 6. 문의: 양식 칸 5개(subject, your_name, your_email, purpose, body) 모두 필수, 기본값 you@example.com
    def test_form_fields(self):
        html = main_of(self.client.get('/contact-us/').content)
        names = re.findall(r'<(?:input|select|textarea)[^>]*\bname="(\w+)"', html)
        self.assertEqual([n for n in names if n != 'csrfmiddlewaretoken'],
                         ['subject', 'your_name', 'your_email', 'purpose', 'body'])
        self.assertIn('email goes nowhere', text_of(html))
        self.assertIn('you@example.com', html)
        self.assertEqual(re.findall(r'<option value="([^"]*)"', html), ['Comment', 'Question', 'Feedback'])

    # 6. 문의: 모두 비우면 200, 같은 양식, This field is required., 메일 없음, 제출 기록 안 늘어남
    def test_empty_submission_is_rejected(self):
        before = FormSubmission.objects.count()
        resp = self.client.post('/contact-us/', {})
        self.assertEqual(resp.status_code, 200)
        self.assertIn('This field is required.', text_of(resp.content))
        self.assertNotIn("Thanks! We've received", text_of(resp.content))
        self.assertEqual(len(mail.outbox), 0)
        self.assertEqual(FormSubmission.objects.count(), before)

    # 6. 문의: 올바른 제출 → 200 같은 URL, 감사 문구, 메일 제목·보낸이·받는이, 제출 1건 증가
    def test_valid_submission_shows_thanks_and_sends_mail(self):
        before = FormSubmission.objects.count()
        resp = self.client.post('/contact-us/', VALID)
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp.redirect_chain if hasattr(resp, 'redirect_chain') else [], [])
        t = text_of(main_of(resp.content))
        self.assertIn("Thanks! We've received your message and will get back to you shortly.", t)
        self.assertEqual([x for x in re.findall(r'<h1[^>]*>(.*?)</h1>', main_of(resp.content), re.S)][0].strip(), 'Contact Us')
        self.assertEqual(len(mail.outbox), 1)
        m = mail.outbox[0]
        self.assertEqual((m.subject, m.from_email, m.to),
                         ('Contact message from Wagtail Demo site', 'you@example.com', ['us@example.com']))
        for v in VALID.values():
            self.assertIn(v, m.body)
        self.assertEqual(FormSubmission.objects.count(), before + 1)
        saved = FormSubmission.objects.order_by('-id').first().get_data()
        for k, v in VALID.items():
            self.assertEqual(saved[k], v)
