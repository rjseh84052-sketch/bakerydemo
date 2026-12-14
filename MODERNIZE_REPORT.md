# bakerydemo 현대화 보고서 (전후 비교)

2022년 `bakerydemo`를 **Wagtail 2.16.3 · Django 4.0.10 · Python 3.10**에서 **Wagtail 8.1.1 · Django 6.0.11 · Python 3.12.16**으로 올리고, 사용자에게 보이는 기능이 그대로인지 회귀 테스트와 직접 확인으로 비교했다. 더 자세한 근거(실행한 명령과 출력, 미확인 항목)는 저장소 밖 작업 노트 `notes/report.md`에 있다.

## 1. 요약

| 항목 | 결과 |
|---|---|
| 업그레이드 방식 | 단계별이 아니라 **직행**(2.16 → 8.1). 마이그레이션 60개 적용, 오류 없음 |
| `manage.py check` / `migrate --check` | 이슈 0 / 미적용 없음 (원본도 같음) |
| 회귀 테스트 38개 | **37개 통과, 1개 실패(검색)**. 원본은 38개 모두 통과. 건너뛴 테스트 0개, 테스트 이름 38개 동일 |
| API 비교(`harness/compare_api.py`) | 12 / 12 일치 (원본도 12 / 12) |
| 데이터 | 페이지 31, 이미지 37 등 앱 데이터 행 수 모두 같음 (`test_data` 4개 통과) |
| 모바일 메뉴 ☰ (C-6) | 사용자가 새 환경에서 직접 확인해 통과, Gallery 링크 이동도 정상 |
| 원본 보존 | 원본 DB sha256 `3580eb02…`, 원본 `.venv`, 원본 `bakerydemo/media`(148개) 변경 없음 |

## 2. 전후 비교

| | 전 (baseline) | 후 |
|---|---|---|
| Python | 3.10.22 | 3.12.16 |
| Django | 4.0.10 | 6.0.11 |
| Wagtail | 2.16.3 | 8.1.1 |
| django-modelcluster / taggit / Pillow | 5.3 / 2.1.0 / 9.5.0 | 6.5.1 / 6.1.0 / 13.0.0 |
| 관리자 모델 화면 | `wagtail.contrib.modeladmin` | `wagtail-modeladmin` 2.5.0 (`wagtail_modeladmin`) |
| Font Awesome | `wagtailfontawesome` 1.1.4 패키지 | 정적 파일 직접 제공(4.7.0, `LICENSE.txt` 포함) |
| debug-toolbar | 3.x | 9.0.0 |
| 마이그레이션 | base 0006, blog 0003까지 | + base 0007, blog 0004 |

## 3. 바뀐 내용

| 문제 | 변경 | 파일 |
|---|---|---|
| P-01 `wagtail.core` 제거 | `wagtail.core.*` → `wagtail.*` | `base/{blocks,models}.py`, `blog/models.py`, `breads/models.py`, `locations/models.py`, `base/templatetags/navigation_tags.py`, `base/management/commands/load_initial_data.py`, `search/views.py`, `urls.py`, `settings/base.py` |
| P-02 패널 | `edit_handlers` → `panels`, Image/StreamField/SnippetChooserPanel → `FieldPanel` | 위 모델 파일 |
| P-03 과거 마이그레이션 | 임포트 경로만 수정(내용 변경 없음) | `base` 0001·0002, `blog` 0001·0003, `breads` 0001·0003, `locations` 0001·0003 |
| P-05 modeladmin | `wagtail_modeladmin`으로 교체 | `base/wagtail_hooks.py`, `settings/base.py` |
| P-06 Font Awesome | 정적 CSS·글꼴 직접 제공 | `templates/includes/head.html`, `static/wagtailfontawesome/`(신규) |
| P-07 `Query` | `wagtail.contrib.search_promotions.models` | `search/views.py` |
| P-08~P-10 | 버전 범위, `WAGTAILADMIN_BASE_URL` | `requirements/base.txt`, `settings/dev.py` |
| 스키마 변경 | 새 마이그레이션 2개(`makemigrations`가 만든 내용 그대로) | `base/migrations/0007_alter_formfield_choices_and_more.py`, `blog/migrations/0004_alter_blogpagetag_tag.py` |

- `base` 0007: 문의 폼의 `choices`·`default_value`를 TextField로, `from_address`는 EmailField, `to_address`는 검증기가 붙은 CharField로.
- `blog` 0004: `BlogPageTag.tag`의 `related_name`을 `'%(app_label)s_%(class)s_items'`로.
- StreamField 본문은 별도 변환 마이그레이션 없이 8.1의 마이그레이션 체인에서 JSON으로 바뀌고, 데이터 테스트로 확인했다.
- `settings/base.py`의 `DEFAULT_AUTO_FIELD`와 `blog/models.py`의 `get_posts()` 정렬은 바꾸지 않았다.
- 테스트·기대값·`harness/`·`CLAUDE.md`는 baseline과 차이 0줄이다(`git diff --stat refs/tags/baseline -- bakerydemo/tests harness CLAUDE.md`).

## 4. 최종 검증 결과 (2026-12-14)

### 4.1 회귀 테스트 38개: 37 통과 / 1 실패

```
Found 38 test(s).   Ran 38 tests   FAILED (failures=1)
FAIL: test_bread_hits_as_run_on_original (bakerydemo.tests.test_search.SearchTests)   test_search.py:68
AssertionError: Lists differ: ['Black bread'] != ['Bagel', 'Black bread']  : bread
```

| keep.md 기능 | 테스트 | 원본 | 현재 | 사용자가 보는 결과 |
|---|---|---|---|---|
| 메뉴 | 5 | 통과 | 통과 | 같음 (☰는 사용자가 직접 확인) |
| 블로그 | 6 | 통과 | 통과 | 같음 |
| 빵 | 3 | 통과 | 통과 | 같음 |
| 매장 | 4 | 통과 | 통과 | 같음 |
| 검색 | 6 | 통과 | 5 통과, **1 실패** | **달라짐**(아래) |
| 문의 | 3 | 통과 | 통과 | 같음 |
| API | 4 | 통과 | 통과 | 같음 |
| 데이터 | 4 | 통과 | 통과 | 같음 |
| 홈·Gallery·About | 3 | 통과 | 통과 | 같음 |

### 4.2 실패 1개의 원인: 검색 오탐 제거 (결정: 8.1 동작 유지, 테스트·기대값은 수정하지 않음)

실패한 테스트의 기대값은 **원본(2.16.3)의 오탐까지 그대로 고정**하고 있다. 2.16.3의 SQLite 검색은 항목 종류를 거르지 않아서, 빵 페이지 번호와 같은 번호의 **이미지 색인**이 빵 결과에 섞였다. 8.1은 종류를 거르므로 그 엉뚱한 결과만 사라진다(`notes/problems.md` P-20).

| 질의 | 기대(원본) | 현재(8.1) |
|---|---|---|
| `bread` | Bagel, Black bread | Black bread |
| `soda` | Bammy | 없음 |
| `baking` | Bammy | 없음 |
| `Akranes` | Bazin | 없음 (Location Akranes만) |
| `Bolani` | Appam, Bolani | Bolani |
| `Bhakri` | Baguette, Bhakri | Bhakri |

- 빵 제목 검색, 블로그·매장 검색, API 검색(`?search=yeast`)을 포함한 나머지 19개 질의는 기대값과 같다. 진짜 검색 결과가 사라진 경우는 없다.
- 이 차이는 **알려진 차이이며 앱 코드 결함이 아니다.** 이 실패를 없애려면 테스트 기대값을 8.1 동작에 맞춰 고쳐야 하는데, 이번 작업에서는 기준점 테스트를 수정하지 않기로 했으므로 **1개 실패가 남는 것이 최종 상태**다.

### 4.3 점검과 API, 데이터

| 확인 | 결과 |
|---|---|
| `manage.py check` | `System check identified no issues (0 silenced).` |
| `manage.py migrate --check` | 종료 코드 0 |
| `harness/compare_api.py` | `확인됨 12 / 12, 미확인 0`, `출처 DB 변경 없음: True` |
| `test_data` 4개 | 통과 (페이지 31, 이미지 37, 목록 동일) |
| 앱 데이터 행 수 | 글 6, 빵 11, 매장 6, 영업시간 42, 태그 13, 글-태그 12, People 4, 빵 종류 18, 원산지 25, 재료 5, 문의 제출 1 — 원본과 모두 같음 |
| 관리자 화면(임시 사본, 200 확인) | 대시보드, 페이지, 이미지, 문의 제출 목록과 상세, People, 푸터 문구, 빵 종류·원산지·재료, 스니펫, 페이지 편집 |
| 지원 중단 경고 | Django·Wagtail의 `Deprecation` 경고 0건 |

### 4.4 알려진 상태와 한계
- **이미지 404 사건(해결)**: `/breads/`, `/gallery/` 이미지 URL 23개가 404였다. 코드가 아니라 복사본 media에 변환 이미지 파일이 빠져 있던 것이 원인이다. 38개 테스트는 이미지 URL을 보지 않아 이 문제를 잡지 못했다.
- **작업 DB 상태**: 작업 DB(`target.sqlite3`)에는 화면 점검 중 변환 이미지 기록 5개가 더 생겼다(53 → 58). 캐시 성격이고 테스트 결과와 사용자 데이터에는 영향이 없으며, 결정에 따라 초기화하지 않고 그대로 둔다.
- **미확인(직접 확인 필요)**: 실제 시계 기준의 `currently closed` 문구(시각 고정 테스트는 통과), 매장 지도(Google 키 필요), 화면 모양의 육안 비교, 10건을 넘는 검색의 쪽 나눔.
- **운영 배포 파일**(`production.py`, `Dockerfile`, `runtime.txt`, `.travis.yml` 등)은 이번 범위 밖이라 수정하지 않았다. 배포 전에 따로 올려야 한다.
- 이 저장소만으로는 **원본 DB와 media가 없다**(git이 추적하지 않는다). 아래 5절 참고.

## 5. 다른 PC에서 업그레이드 환경 실행하기

### 5.1 준비물

| 준비물 | 설명 |
|---|---|
| 이 저장소 (브랜치 `upgrade-wagtail-8.1`의 커밋) | 업그레이드된 앱 코드, `requirements/base.txt`, 새 마이그레이션 2개, 정적 Font Awesome |
| Python 3.12 | 이번에는 3.12.16으로 확인했다 |
| 원본 DB `bakerydemodb` | git에 없다. 원본 PC에서 가져온다. sha256 `3580eb02fd625f1372163abcdc56c02704b6d5d055471b3e18adc261d0556f24`를 확인한다 |
| 원본 media (`bakerydemo/media/`, `original_images/` 39개와 변환 이미지 `images/`) | git에 없다(`.gitignore`만 추적). 변환 이미지가 없으면 화면에 이미지가 404로 나온다(4.4절) |
| 저장소 밖 설정 2개 (`work/cfg/target_settings.py`, `work/cfg/target_compat.py`) | **저장소에 포함되지 않는다.** 아래 5.4절에 내용을 적었다. 테스트와 보호 장치용이다 |

저장소 폴더 바로 위에 `work/`를 만들어 쓴다(저장소 안에 두지 않는다).

```
<상위 폴더>\
    bakerydemo\          ← 저장소 루트(manage.py)
    work\
        cfg\target_settings.py, target_compat.py
        db\target-pristine.sqlite3 (원본 복사, 읽기만), target.sqlite3 (작업용)
        media-target\    ← 원본 media의 복사본
```

### 5.2 환경 만들기 (PowerShell, 저장소 루트에서)

```powershell
py -3.12 -m venv .venv-target
.\.venv-target\Scripts\python.exe -m pip install -r requirements\base.txt
.\.venv-target\Scripts\python.exe -c "import sys,django,wagtail;print(sys.version.split()[0],django.get_version(),wagtail.__version__)"
# 기대: 3.12.x 6.0.x 8.1.x
```
- `requirements.txt`가 아니라 `requirements\base.txt`로만 설치한다(`requirements.txt`는 운영 패키지를 끌어온다).
- 이번에 쓴 패키지 버전은 Django 6.0.11, wagtail 8.1.1, wagtail-modeladmin 2.5.0, django-taggit 6.1.0, django-modelcluster 6.5.1, django-debug-toolbar 9.0.0이다.

### 5.3 DB와 media 복사본 만들기

```powershell
New-Item -ItemType Directory -Force ..\work\cfg, ..\work\db | Out-Null
(Get-FileHash .\bakerydemodb -Algorithm SHA256).Hash              # 3580EB02… 이어야 한다
Copy-Item .\bakerydemodb ..\work\db\target-pristine.sqlite3       # 원본 복사(이후 읽기만)
Copy-Item .\bakerydemodb ..\work\db\target.sqlite3                # 작업 DB
Copy-Item -Recurse .\bakerydemo\media ..\work\media-target        # media 복사본(원본 media는 읽기만)
(Get-FileHash .\bakerydemodb -Algorithm SHA256).Hash              # 복사 뒤에도 같아야 한다
```
원본 `bakerydemodb`와 원본 media는 쓰지 않는다. 마이그레이션과 서버는 **작업 DB(`target.sqlite3`)에서만** 한다.

### 5.4 저장소 밖 설정 파일 2개 (`..\work\cfg\`)

`target_settings.py` — DB와 media가 작업용 복사본이 아니면 시작을 막는다.

```python
import os
import sys

from django.core.exceptions import ImproperlyConfigured

from bakerydemo.settings.dev import *  # noqa: F401,F403
from bakerydemo.settings.dev import BASE_DIR, PROJECT_DIR

_WORK = os.path.realpath(os.path.join(BASE_DIR, '..', 'work'))
DATABASES['default']['NAME'] = os.path.join(_WORK, 'db', 'target.sqlite3')  # noqa: F405
MEDIA_ROOT = os.path.join(_WORK, 'media-target')
PINNED_DB_SOURCE = DATABASES['default']['NAME']  # noqa: F405
TEST_RUNNER = 'bakerydemo.tests.runner.PinnedDataRunner'

_name = os.path.realpath(DATABASES['default']['NAME'])  # noqa: F405
if os.path.dirname(_name) != os.path.join(_WORK, 'db') or os.path.basename(_name) != 'target.sqlite3':
    raise ImproperlyConfigured('DB 가 target.sqlite3 가 아니다: %s' % _name)
if os.path.realpath(MEDIA_ROOT) != os.path.join(_WORK, 'media-target') or \
        os.path.realpath(MEDIA_ROOT) == os.path.realpath(os.path.join(PROJECT_DIR, 'media')):
    raise ImproperlyConfigured('MEDIA_ROOT 가 media-target 이 아니다: %s' % MEDIA_ROOT)

if sys.argv[1:2] == ['test']:  # 테스트 때만 wagtail.core 별칭을 켠다
    import target_compat  # noqa: F401
```

`target_compat.py` — 기준점 테스트가 옛 임포트 경로 `wagtail.core`를 쓰므로(테스트는 수정 금지), 테스트 때만 `wagtail.core*`를 `wagtail*`로 연결한다.

```python
import importlib
import importlib.abc
import importlib.util
import sys


class _Alias(importlib.abc.Loader):
    def __init__(self, target):
        self.target = target

    def create_module(self, spec):
        return importlib.import_module(self.target)

    def exec_module(self, module):
        pass


class _Finder(importlib.abc.MetaPathFinder):
    def find_spec(self, fullname, path=None, target=None):
        if fullname == 'wagtail.core' or fullname.startswith('wagtail.core.'):
            real = 'wagtail' + fullname[len('wagtail.core'):]
            return importlib.util.spec_from_loader(fullname, _Alias(real))
        return None


if not any(isinstance(f, _Finder) for f in sys.meta_path):
    sys.meta_path.insert(0, _Finder())
```

### 5.5 마이그레이션과 실행

```powershell
$env:PYTHONPATH = "..\work\cfg"; $env:DJANGO_SETTINGS_MODULE = "target_settings"

# 마이그레이션 직전 확인: 실제 DB 경로와 MEDIA_ROOT가 work\db\target.sqlite3, work\media-target 인지 눈으로 본다
.\.venv-target\Scripts\python.exe -X utf8 -c "import django;django.setup();from django.conf import settings as s;print(s.DATABASES['default']['NAME']);print(s.MEDIA_ROOT)"

.\.venv-target\Scripts\python.exe -X utf8 manage.py migrate           # 60개 적용(2.16 → 8.1 직행), 오류 없어야 한다
.\.venv-target\Scripts\python.exe -X utf8 manage.py check
.\.venv-target\Scripts\python.exe -X utf8 manage.py migrate --check   # 종료 코드 0
.\.venv-target\Scripts\python.exe -X utf8 manage.py test              # 기대: Found 38 / 37 통과 / 실패 1(검색, 4.2절)
.\.venv-target\Scripts\python.exe -X utf8 harness\compare_api.py      # 기대: 확인됨 12 / 12

# 서버(8040). 서버는 작업 DB에 세션·검색 기록을 쓸 수 있다. 끄기: Ctrl+C
.\.venv-target\Scripts\python.exe -X utf8 manage.py runserver 127.0.0.1:8040 --noreload
```
- 마이그레이션은 **원본의 복사본**에 한 번만 한다. 다시 하려면 `target-pristine.sqlite3`를 `target.sqlite3`로 다시 복사한 뒤 실행한다.
- `-X utf8`은 Windows 콘솔에서 한글 출력 오류를 막는다.
- 테스트 실행기(`PinnedDataRunner`)는 작업 DB와 media를 **임시 폴더에 복사해서** 시험하고, 끝나면 출처 DB 해시가 그대로인지 `PINNED-DATA 확인`으로 알려 준다.
- 모바일 메뉴 직접 확인: `http://127.0.0.1:8040/blog/`에서 브라우저 창을 좁힌 뒤 ☰를 눌러 Breads, Locations, Blog, Gallery, Contact Us, About이 열리고 다시 누르면 닫히는지 본다.

### 5.6 확인하지 못한 경로 (미확인)
- **원본 DB 없이 새로 만드는 방법**(`migrate` 후 `load_initial_data`로 fixture를 넣는 길)은 이번에 실행해 보지 않았다. 새 DB 경로를 검증하려면 먼저 요청하고, 같은 DB 경로 확인 절차를 거친다. fixture가 원본 DB와 같은지도 확인하지 않았다.
- 위 절차는 이번에 Git Bash로 실행한 명령(`cp`, `sha256sum` 등)을 PowerShell 명령으로 옮겨 적은 것이라, PowerShell 형태 그대로는 다시 실행해 보지 않았다. 다른 OS에서는 경로 구분자와 가상환경 경로를 바꿔야 한다.

## 6. 커밋 대상

수정 22개: `bakerydemo/base/{blocks,models,wagtail_hooks}.py`, `base/templatetags/navigation_tags.py`, `base/management/commands/load_initial_data.py`, `bakerydemo/blog/models.py`, `breads/models.py`, `locations/models.py`, `search/views.py`, `urls.py`, `settings/{base,dev}.py`, `templates/includes/head.html`, `requirements/base.txt`, 과거 마이그레이션 8개(임포트 경로만).
신규: 마이그레이션 2개, `bakerydemo/static/wagtailfontawesome/`(css, fonts 6개, `LICENSE.txt`), `MODERNIZE_REPORT.md`.
제외: 저장소 루트의 빈 파일 `baseline`, `git`, `main`.
