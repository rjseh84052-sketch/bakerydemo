# bakerydemo 현대화 — 작업 규칙

이 저장소(2022년 bakerydemo)를 Wagtail 8.1 · Django 6 · Python 3.12로 올린다. 응답은 한국어로 한다. 근거 문서는 저장소 밖 `../notes/`에 있다: `request.md`(요청), `keep.md`(원본 동작 기록), `gap.md`(차이 분석), `problems.md`(문제 목록). 작업 전에 해당 항목을 읽는다.

## 저장소 구조와 경로 표기

경로는 **저장소 루트**(`manage.py`가 있는 `bakerydemo/` 폴더, git 루트) 기준이다. `../`로 시작하면 저장소 밖(키트 폴더 `modernize/`)이다. 루트 안에 같은 이름의 앱 패키지 폴더 `bakerydemo/`가 또 있으니 헷갈리지 않는다.

| 경로 | 내용 |
|---|---|
| `bakerydemo/` | 앱 패키지: `settings/`(`base.py`, `dev.py`, `production.py`), `urls.py`, `api.py`, `base/` `blog/` `breads/` `locations/` `search/`, `templates/`, `static/`, `media/` |
| `requirements/`, `runtime.txt`, `Dockerfile`, `Procfile`, `app.json`, `docker-compose.yml`, `.travis.yml`, `vagrant/` | 루트의 의존성·배포 파일 |
| `bakerydemodb`, `.venv/` | 루트의 원본 DB와 원본 가상환경 (git이 무시) |
| `bakerydemo/media/` | 이미지 파일. `.gitignore`만 추적되고 내용은 git이 추적하지 않는다 |
| `readme.md` | 저장소 자체 안내(원본). 키트 안내 `../README.md`와 다르다 |
| `../notes/` | 저장소 밖: `request.md`, `keep.md`, `gap.md`, `problems.md`, `baseline/` |
| `../setup/`, `../.tools/`, `../optional-skills/`, `../.claude/`, `../README.md` | 저장소 밖 키트 |
| `../work/` | **아직 없음.** 복사 DB 서버용 파일을 둘 자리(아래 "명령" 절) |

## 목표 버전

| | 현재(원본 `.venv`) | 목표 |
|---|---|---|
| Wagtail | 2.16.3 | 8.1 (8.1.1이 최신) |
| Django | 4.0.10 | 6.x (6.0 또는 6.1) |
| Python | 3.10.22 | 3.12 |

## 유지할 기능 (올린 뒤에도 그대로)

메뉴(홈과 위 메뉴, 좁은 화면의 ☰) · 블로그(글 순서, 태그별 글) · 빵(원산지, 종류) · 매장(영업시간, 영업 상태 문구) · 검색 · 문의(감사 화면) · 외부 연동 API(`/api/v2/pages/` 항목 이름과 값) · 데이터(DB의 페이지와 이미지).
- 기준은 `../notes/keep.md`에 적힌 원본 결과다. 기억이나 추측이 아니라 그 표와 `../notes/baseline/`의 JSON과 비교한다.
- 검색은 원본 결과가 기준이다(`../notes/keep.md` 5번 정정판). 빵은 이름으로는 검색되고 본문 단어로는 검색되지 않으며, 같은 번호의 이미지 색인 때문에 엉뚱한 빵이 섞여 나오는 오탐도 원본 동작이다. 본문 검색 불가와 오탐은 별도 개선 항목이다(`../notes/problems.md` P-20). 비교 중에 `update_index`를 실행하지 않는다.
- 태그 화면은 원본의 글 목록과 순서(날짜순이 아니라 페이지 트리 순서)를 유지한다. `bakerydemo/blog/models.py`의 `get_posts()` 정렬을 바꾸지 않는다.

## 보존 대상 (쓰기, 삭제, 덮어쓰기 금지)

- 원본 `.venv/`: 패키지 설치, 업그레이드, 삭제를 하지 않는다.
- 원본 DB `bakerydemodb`(git이 무시한다): sha256이 `3580eb02fd625f1372163abcdc56c02704b6d5d055471b3e18adc261d0556f24`인 채로 둔다. 작업 전후로 `(Get-FileHash .\bakerydemodb -Algorithm SHA256).Hash`(대소문자 무시)를 비교한다.
- `bakerydemo/media/`(git이 내용을 추적하지 않으므로 지우면 되돌릴 수 없다), `../notes/baseline/`.
- 업그레이드는 **새 가상환경(Python 3.12)과 DB 복사본**에서만 시도하고 검증한다. 새 가상환경은 `.venv*/` 패턴이 git에서 무시되는 이름(예: `.venv-target`)으로 루트에 만들고, 패키지는 `requirements/base.txt` 기준으로만 설치한다(`requirements.txt`는 운영 패키지를 끌어온다).

## 명령 (원본 `.venv`, 저장소 루트에서, PowerShell)

**복사 DB 서버와 테스트는 서로 다른 터미널에서 실행한다.** 서버 터미널은 켜 둔 채로 두고(끄기: 그 터미널에서 Ctrl+C), 점검과 테스트는 다른 터미널에서 돌린다. 환경 변수는 터미널마다 따로 정하므로 두 터미널 모두 아래 두 줄(`PYTHONPATH`, `DJANGO_SETTINGS_MODULE`)을 먼저 입력한다.

```powershell
# 공통: 복사 DB 설정 지정 (copy_settings.py가 준비된 뒤에만 쓴다)
$env:PYTHONPATH = "..\work\cfg"; $env:DJANGO_SETTINGS_MODULE = "copy_settings"

# [터미널 A] 서버(8040)
.\.venv\Scripts\python.exe -X utf8 manage.py runserver 127.0.0.1:8040 --noreload

# [터미널 B] 점검과 테스트 (테스트는 현재 0개. 원본 동작 고정 단계에서 새로 만든다)
.\.venv\Scripts\python.exe -X utf8 manage.py check
.\.venv\Scripts\python.exe -X utf8 manage.py test
```
- **`copy_settings.py`는 아직 준비가 필요한 파일이다.** 지금은 파일도 `..\work\cfg\` 폴더도 없다. 서버와 테스트를 돌리기 전에 먼저 만들어야 하고, 만들기 전에는 서버 명령을 실행하지 않는다.
  - 위치: 저장소 밖 `..\work\cfg\copy_settings.py`. 원본 설정(`bakerydemo/settings/`)은 수정하지 않는다.
  - 내용: `from bakerydemo.settings.dev import *` 다음에 `DATABASES['default']['NAME']`만 복사본 경로(예: `..\work\db\copy.sqlite3`)로 바꾼다. 복사본은 원본 `bakerydemodb`를 복사해 만들고, 만든 뒤 원본 sha256이 그대로인지 확인한다.
- `../README.md`(키트)의 `manage.py runserver 8040`은 원본 DB에 쓴다(검색 기록, 세션, 문의 제출). 쓰지 않는다. 저장소의 `readme.md`에는 8040 명령이 없다.
- `-X utf8`은 Windows 콘솔(cp949)에서 한글과 `ö` 같은 글자의 출력 오류를 막는다.
- Django 테스트 DB는 비어 있으므로 기준 데이터를 fixture(`bakerydemo/base/fixtures/bakerydemo.json`)에서 가져올지 DB 복사본에서 가져올지는 테스트를 쓸 때 정한다. fixture가 원본 DB와 같은지는 미확인이다.

## 단계와 편집 범위

| 단계 | 하는 일 | 앱 코드 · 설정 · requirements | 테스트와 기대값 |
|---|---|---|---|
| 1. 고정 (기준점 커밋 전) | 원본 `.venv`에서 원본 동작을 테스트로 고정한다. 전부 통과해야 한다 | **수정 금지** | 새로 추가한다 |
| 기준점 커밋 | 사용자가 커밋한다 | - | 여기서 동결 |
| 2. 업그레이드 | 새 가상환경 + DB 복사본에서 목표 버전을 시도한다 | `../notes/problems.md`의 항목을 풀기 위한 수정 허용 | **수정 금지** |

**기준점 커밋 이후**
- 테스트 실패는 앱 코드나 설정을 고쳐서 푼다. 테스트나 기대값을 고쳐서 풀지 않는다. 기존 테스트의 수정, 삭제, `skip`/`xfail` 처리, 비교를 느슨하게 만드는 일(순서 무시, 일부 키만 비교 등)을 모두 하지 않는다.
- 기대값 자체가 틀렸다고 보이면 고치지 말고 근거와 함께 사용자에게 보고한다. 새 테스트 추가도 먼저 묻는다.
- 막히면 단계별 업그레이드(`../notes/problems.md` "대안")로 넘어가기 전에 사용자에게 알린다.

## 폴더별 편집 범위

| 경로 | 고정 단계 | 업그레이드 단계 |
|---|---|---|
| `bakerydemo/{base,blog,breads,locations,search}/`, `bakerydemo/api.py`, `bakerydemo/urls.py` | 금지 | 허용 (P-01~P-08) |
| `bakerydemo/*/migrations/` | 금지 | 임포트 경로 수정만. 새 마이그레이션 생성과 기존 마이그레이션 내용 변경은 먼저 보고 |
| `bakerydemo/settings/` (`base.py`, `dev.py`) | 금지 | 허용. 단 `bakerydemo/settings/base.py:91`의 `DEFAULT_AUTO_FIELD`는 지우지 않는다 |
| `bakerydemo/templates/`, `bakerydemo/static/` | 금지 | 필요한 최소 수정만 (예: P-06의 `bakerydemo/templates/includes/head.html`) |
| `requirements/base.txt` | 금지 | 허용 |
| `bakerydemo/settings/production.py`, `requirements/production.txt`, `runtime.txt`, `Dockerfile`, `Procfile`, `app.json`, `docker-compose.yml`, `.travis.yml`, `vagrant/` | 금지 | **운영 전용**(`../notes/problems.md` C 절). 지시가 없으면 수정하지 않는다 |
| `bakerydemo/base/fixtures/` | 금지 | 금지 (C-06은 별도 지시가 있을 때) |
| 테스트 파일 | 추가만 | 수정 금지 |
| `bakerydemodb`, `bakerydemo/media/`, `.venv/` | 읽기 전용 | 읽기 전용 |
| `tatus --short`, `NVIDIA Corporation/` (루트에 있는 이상한 이름의 파일과 빈 폴더) | 그대로 둔다. `tatus --short`는 커밋 대상에서 제외(`.git/info/exclude`에 등록됨) | 같음 |
| `../notes/` | 문서만. `keep.md`와 `baseline/`은 사용자 요청이 있을 때만 수정 | `problems.md`의 상태 갱신은 허용 |
| `../work/` | 복사 DB 서버용 파일(`cfg/copy_settings.py`, `db/`)만 만든다. 아직 없음 | 같음 |
| `../setup/`, `../.tools/`, `../optional-skills/`, `../.claude/`, `../README.md` | 수정 금지 | 수정 금지 |

## Git

- **커밋, 태그, 브랜치 만들기와 전환, push는 사용자가 한다.** Claude는 `git commit`, `git tag`, `git branch`, `git checkout`/`switch`, `git reset`, `git stash`, `git push`를 실행하지 않는다.
- 읽기 전용 명령(`git status`, `git diff`, `git log`)만 쓴다. 작업이 끝나면 커밋할 파일 목록을 보고한다.
- 기준점은 사용자가 커밋(필요하면 태그)한 것이다. 태그 `legacy-start`는 원본 그대로의 시작점이다.
- `../notes/`와 `../work/`는 저장소 밖이라 git에 잡히지 않는다.

## 결과 보고 형식

작업을 마칠 때마다 아래 순서로 짧게 보고한다. 실행해 보지 않은 것은 "미확인"으로 적고, 통과는 실행 결과가 있을 때만 쓴다.

1. **한 일**: 바꾼 파일 목록(저장소 루트 기준 경로)과 이유(`../notes/problems.md`의 P-번호)
2. **실행한 명령과 결과**: 명령, 통과/실패 개수, 실패하면 오류 핵심
3. **keep.md 기능별 상태**: 메뉴 · 블로그 · 빵 · 매장 · 검색 · 문의 · API · 데이터 각각 통과 / 실패 / 미확인
4. **원본 보존 확인**: 원본 DB sha256 동일 여부, 원본 `.venv` 미변경
5. **막힌 것과 결정이 필요한 것**
6. **커밋 대기 파일**: 사용자가 커밋할 목록
