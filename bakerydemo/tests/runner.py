"""테스트 실행기: 원본 데이터가 든 복사 DB를 실행마다 새 임시 DB로 복사해서 시작한다.

Django 기본 실행기는 빈 DB를 만들고 마이그레이션을 돌린다. 여기서는 그렇게 하지 않는다.
- 데이터 출처: settings.PINNED_DB_SOURCE (복사 DB). 원본 bakerydemodb 는 거부한다.
- 각 테스트는 TestCase 의 트랜잭션 안에서 돌고 되돌려지므로 서로 영향을 주지 않는다.
- 끝나면 출처 DB의 sha256 과 원본 bakerydemo/media/·media 복사본 전체가 그대로인지 확인하고, 다르면 실패로 센다.
"""
import sys

from django.test.runner import DiscoverRunner

from . import pinned


class PinnedDataRunner(DiscoverRunner):
    def run_tests(self, test_labels, **kwargs):
        self._copy = pinned.TempCopy()  # 출처 DB·media 복사본이 없거나 원본이면 여기서 거부한다
        # 원본 media 와 media 복사본 둘 다 실행 전후로 그대로여야 한다
        self._roots = {'원본 bakerydemo/media': pinned.original_media_path(),
                       'media 복사본': self._copy.media_source}
        self._media_before = {k: pinned.media_snapshot(v) for k, v in self._roots.items()}
        failures = super().run_tests(test_labels, **kwargs)
        problems = []
        if not self._copy.source_unchanged():
            problems.append('데이터 출처 DB의 sha256이 실행 전후로 다르다')
        for label, root in self._roots.items():
            added, removed, changed = pinned.media_diff(self._media_before[label], pinned.media_snapshot(root))
            if added or removed or changed:
                problems.append('%s가 바뀌었다: 추가 %s 삭제 %s 변경 %s' % (label, added[:5], removed[:5], changed[:5]))
        if problems:
            for p in problems:
                print('PINNED-DATA 실패:', p, file=sys.stderr)
            failures += len(problems)
        else:
            print('PINNED-DATA 확인: 출처 DB sha256 동일(%s…), 원본 media 파일 %d개·media 복사본 %d개 그대로(쓰기는 임시 폴더에서만)'
                  % (self._copy.hash_before[:12], len(self._media_before['원본 bakerydemo/media']),
                     len(self._media_before['media 복사본'])))
        return failures

    def setup_databases(self, **kwargs):
        self._copy.__enter__()
        from django.db import connections
        conn = connections['default']
        return [(conn, self._copy._old_name, False)]

    def teardown_databases(self, old_config, **kwargs):
        self._copy.__exit__(None, None, None)
