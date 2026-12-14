# 다른 PC에서 원본 회귀 테스트를 돌리는 준비

이 문서는 복사 DB, media 복사본, `copy_settings.py`를 만들고 **원본 환경**(Python 3.10 · Django 4.0.10 · Wagtail 2.16.3)에서 회귀 테스트 38개를 돌리는 방법이다. 경로는 저장소 루트(`manage.py`가 있는 폴더)에서 상대 경로로 쓴다. PowerShell 기준이다.

커밋하지 않는 것: 실제 DB 파일(`bakerydemodb`, `copy.sqlite3`), media 이미지 파일, 개인 PC의 절대 경로. 아래 `..\work\`는 **저장소 밖**(저장소 루트의 바로 위 폴더 안)에 둔다. 저장소 안에 두지 않는다.

## 0. 구성

```
<저장소 루트>\            ← manage.py, bakerydemo\, harness\ ... (git)
..\work\                  ← 저장소 밖, git에 넣지 않는다
    cfg\copy_settings.py  ← 아래 2번
    db\copy.sqlite3       ← 원본 bakerydemodb의 복사본
    media\                ← 원본 media의 복사본
```

## 1. 원본 환경 (`.venv`)

- 원본 `.venv`는 Python 3.10에 `requirements/base.txt`로 만든 것이다. 설치된 패키지 목록은 `harness/original-freeze.txt`(Django 4.0.10, wagtail 2.16.3, setuptools 81.0.0 등 38개)다.
- 새 PC에서 만든다면 `py -3.10 -m venv .venv`, `.\.venv\Scripts\python.exe -m pip install -r requirements\base.txt` 다음에 목록이 `original-freeze.txt`와 같은지 비교한다. `requirements.txt`는 운영 패키지까지 끌어오므로 쓰지 않는다.
- 이 단계는 목표 버전 업그레이드가 아니다. 목표용 `.venv-target`은 따로 만든다.

## 2. 복사 DB, media 복사본, `copy_settings.py`

### 2-1. 원본 DB와 원본 media 구하기
원본 `bakerydemodb`(sqlite 한 파일)는 git에 없다. 원본이 있는 PC나 키트에서 가져와 저장소 루트에 둔다. 먼저 해시를 확인한다.

```powershell
(Get-FileHash .\bakerydemodb -Algorithm SHA256).Hash
# 기대: 3580EB02FD625F1372163ABCDC56C02704B6D5D055471B3E18ADC261D0556F24
```

원본 `bakerydemo\media\`도 이미지가 git에 없다(`.gitignore`만 있다). 원본 PC의 `original_images\`(39개)를 가져온다. 파일은 `bakerydemo\base\fixtures\media\original_images\`에도 같은 이름으로 39개가 있다.

### 2-2. 복사하기 (원본은 읽기만 한다)

```powershell
New-Item -ItemType Directory -Force ..\work\cfg, ..\work\db | Out-Null
Copy-Item .\bakerydemodb ..\work\db\copy.sqlite3
(Get-FileHash ..\work\db\copy.sqlite3 -Algorithm SHA256).Hash     # 위와 같아야 한다

# media 복사본: original_images 와, 이미 있는 images\ 변환본(있으면)만. 원본 media 는 읽기만 한다.
Copy-Item -Recurse .\bakerydemo\media ..\work\media
```

- 원본 media의 `images\` 안에 서버가 새로 만든 변환본이 많이 쌓여 있다면(무작위 글자가 붙은 이름) 그 파일은 복사본에 없어도 된다. 테스트는 변환본이 없으면 임시 폴더에서 새로 만든다.
- 복사 뒤 원본 `bakerydemodb`의 해시가 그대로인지 다시 확인한다.

### 2-3. `..\work\cfg\copy_settings.py`

```python
import os

from bakerydemo.settings.dev import *  # noqa: F401,F403
from bakerydemo.settings.dev import BASE_DIR

_WORK = os.path.abspath(os.path.join(BASE_DIR, '..', 'work'))
DATABASES['default']['NAME'] = os.path.join(_WORK, 'db', 'copy.sqlite3')  # noqa: F405

# 원본 bakerydemo/media 를 쓰지 않는다(실행기가 원본이면 거부한다).
MEDIA_ROOT = os.path.join(_WORK, 'media')

# 테스트 데이터의 출처. 원본 bakerydemodb 는 허용하지 않는다(실행기가 거부한다).
PINNED_DB_SOURCE = DATABASES['default']['NAME']  # noqa: F405
TEST_RUNNER = 'bakerydemo.tests.runner.PinnedDataRunner'
```

- 원본 설정(`bakerydemo/settings/`)은 수정하지 않는다. DB와 media 경로, 테스트 실행기만 바꾼다.
- 서버(`runserver`)도 이 설정으로 띄우면 `..\work\db\copy.sqlite3`와 `..\work\media\`에만 쓴다(원본 `bakerydemodb`, `bakerydemo\media\`에는 쓰지 않는다).

## 3. 원본 환경에서 테스트 실행

```powershell
$env:PYTHONPATH = "..\work\cfg"; $env:DJANGO_SETTINGS_MODULE = "copy_settings"
.\.venv\Scripts\python.exe -X utf8 manage.py check
.\.venv\Scripts\python.exe -X utf8 manage.py test
```

기대 결과:

```
System check identified no issues (0 silenced).
Found 38 test(s).
Ran 38 tests in <몇 초>
OK
PINNED-DATA 확인: 출처 DB sha256 동일(3580eb02fd62…), 원본 media 파일 N개·media 복사본 M개 그대로(쓰기는 임시 폴더에서만)
```

- 테스트는 실행마다 `copy.sqlite3`와 media 복사본을 **임시 폴더**로 다시 복사해서 거기에서만 쓰고, 끝나면 지운다. 매번 같은 데이터로 시작한다.
- `PYTHONPATH`/`DJANGO_SETTINGS_MODULE` 없이 돌리면 모든 테스트가 「원본 데이터가 든 임시 DB가 아니다」로 실패한다. 빈 DB에 데이터가 있다고 가정하지 않기 위한 것이다.
- `PINNED-DATA 실패`가 나오면 출처 DB나 media가 실행 중에 바뀐 것이다. 멈추고 원인을 찾는다.
- 다른 PC에서 데이터가 원본과 다르면(`test_data.py`·`test_blog.py` 등이 실패하면) 복사 DB가 원본이 아닌 것이다. 테스트를 고치지 않는다.

### DB를 구할 수 없을 때(선택, 미확인)
원본 DB 파일이 없으면 fixture(`bakerydemo/base/fixtures/bakerydemo.json`)로 복사 DB를 새로 만들 수 있을 것이다(`copy_settings`로 `manage.py migrate` 후 `loaddata`). 그러나 fixture가 원본 DB와 같은지는 확인하지 못했고, 검색 색인 상태는 원본과 다를 수 있다(검색 테스트가 실패할 수 있다). 이 경로는 쓰지 않는 것을 권한다.

## 4. 저장소 안 파일과 용도

| 파일 | 용도 |
|---|---|
| `bakerydemo/tests/` | 회귀 테스트 38개, `runner.py`(임시 DB·media), `pinned.py`(복사 도구), `expected/`(기준 응답 JSON 12개와 `db-summary.txt`) |
| `harness/compare_api.py` | 저장된 API 응답과 같은 요청인지 확인하고 비교한다. `python -X utf8 harness\compare_api.py`(복사 설정으로) |
| `harness/CONTRACT.md` | 완료 기준과 확인 명령 |
| `harness/original-freeze.txt` | 원본 `.venv`의 패키지 목록(38개) |
