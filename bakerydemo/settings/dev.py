from .base import *  # noqa: F403, F401

DEBUG = True

EMAIL_BACKEND = 'django.core.mail.backends.console.EmailBackend'

# BASE_URL required for notification emails
BASE_URL = 'http://localhost:8000'
# Wagtail 5.0부터 BASE_URL 대신 WAGTAILADMIN_BASE_URL을 쓴다(wagtailadmin.W003)
WAGTAILADMIN_BASE_URL = BASE_URL

ALLOWED_HOSTS = ['*']
