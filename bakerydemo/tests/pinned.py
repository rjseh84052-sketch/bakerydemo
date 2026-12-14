"""원본 데이터로 시작하는 임시 DB를 다루는 도구. 테스트 실행기와 harness/compare_api.py가 같이 쓴다.

원본 DB와 복사 DB는 읽기만 한다. 쓰기는 임시 폴더의 사본에서만 일어난다.
"""
import hashlib
import os
import shutil
import tempfile

from django.conf import settings
from django.db import connections
from django.test.utils import override_settings

ORIGINAL_DB_SHA256 = '3580eb02fd625f1372163abcdc56c02704b6d5d055471b3e18adc261d0556f24'


def sha256_of(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b''):
            h.update(chunk)
    return h.hexdigest()


def original_db_path():
    return os.path.realpath(os.path.join(settings.BASE_DIR, 'bakerydemodb'))


def source_path():
    """테스트 데이터의 출처(복사 DB). 설정에 없거나 원본이면 거부한다."""
    src = getattr(settings, 'PINNED_DB_SOURCE', None)
    if not src:
        raise RuntimeError(
            'PINNED_DB_SOURCE 설정이 없다. 복사 DB 설정으로 실행해야 한다: '
            '$env:PYTHONPATH = "..\\work\\cfg"; $env:DJANGO_SETTINGS_MODULE = "copy_settings"')
    src = os.path.realpath(src)
    if src == original_db_path():
        raise RuntimeError('테스트 데이터 출처가 원본 bakerydemodb다. 복사본(..\\work\\db\\copy.sqlite3)을 써야 한다.')
    if not os.path.isfile(src):
        raise RuntimeError('복사 DB가 없다: %s' % src)
    return src


def original_media_path():
    return os.path.realpath(os.path.join(settings.PROJECT_DIR, 'media'))


def media_source_path():
    """임시 media 의 출처. 원본 bakerydemo/media/ 는 허용하지 않는다(복사본만)."""
    src = os.path.realpath(settings.MEDIA_ROOT)
    if src == original_media_path():
        raise RuntimeError(
            'MEDIA_ROOT 가 원본 bakerydemo/media/ 다. 복사 설정(copy_settings)의 media 복사본을 써야 한다: '
            'harness/SETUP.md 참고')
    if not os.path.isdir(src):
        raise RuntimeError('media 복사본이 없다: %s (harness/SETUP.md 참고)' % src)
    return src


def media_snapshot(root=None):
    """media 폴더 전체의 (상대경로, 크기, 수정시각). root 를 안 주면 settings.MEDIA_ROOT."""
    root = root or settings.MEDIA_ROOT
    snap = {}
    for base, _dirs, files in os.walk(root):
        for name in files:
            p = os.path.join(base, name)
            st = os.stat(p)
            snap[os.path.relpath(p, root)] = (st.st_size, st.st_mtime_ns)
    return snap


def media_diff(before, after):
    added = sorted(set(after) - set(before))
    removed = sorted(set(before) - set(after))
    changed = sorted(k for k in set(before) & set(after) if before[k] != after[k])
    return added, removed, changed


class TempCopy:
    """source 를 임시 폴더로 복사하고 default 연결을 그쪽으로 돌린다. 나갈 때 되돌리고 지운다.

    화면을 그릴 때 Wagtail 이 이미지 변환본(rendition) 파일을 MEDIA_ROOT 에 새로 쓴다. DB 행은 테스트가 되돌리지만
    파일은 남으므로, bakerydemo/media/ 를 임시 폴더로 복사해 MEDIA_ROOT 를 거기로 돌린다(원본 media 는 읽기만).
    """

    def __init__(self, source=None):
        self.source = source or source_path()
        self.media_source = media_source_path()

    def __enter__(self):
        self.hash_before = sha256_of(self.source)
        self.tmpdir = tempfile.mkdtemp(prefix='bakery-pinned-')
        self.path = os.path.join(self.tmpdir, 'pinned.sqlite3')
        shutil.copyfile(self.source, self.path)
        self.media_root = os.path.join(self.tmpdir, 'media')
        shutil.copytree(self.media_source, self.media_root)
        self._media_override = override_settings(MEDIA_ROOT=self.media_root)
        self._media_override.enable()
        conn = connections['default']
        conn.close()
        self._old_name = conn.settings_dict['NAME']
        conn.settings_dict['NAME'] = self.path
        return self

    def __exit__(self, *exc):
        self._media_override.disable()
        conn = connections['default']
        conn.close()
        conn.settings_dict['NAME'] = self._old_name
        shutil.rmtree(self.tmpdir, ignore_errors=True)
        self.hash_after = sha256_of(self.source)
        return False

    def source_unchanged(self):
        return self.hash_before == self.hash_after
