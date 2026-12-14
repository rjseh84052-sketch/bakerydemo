# CONTRACT — bakerydemo 업그레이드 완료 기준 (검증 기준)

작성 2026-12-14. 이 문서는 「무엇이 되면 끝인가」를 정한다. 경로는 저장소 루트(`manage.py`가 있는 `bakerydemo/`) 기준이고, `../`는 저장소 밖(키트 `modernize/`)이다. 명령은 PowerShell, 저장소 루트에서 실행한다.

근거: `../notes/request.md`(요청), `../notes/keep.md`(원본 동작 기록), `../notes/baseline/`(원본 API 응답 12개와 `db-summary.txt`), `CLAUDE.md`(작업 규칙), `.claude/settings.json`(권한).

## 0. 우선순위와 규칙

1. **`CLAUDE.md`와 이 문서가 `upgrade-wagtail` 등 어떤 스킬보다 먼저다.** 스킬 지시가 이 둘과 부딪치면 스킬을 따르지 않고 사용자에게 알린다. 이 문서와 `CLAUDE.md`가 서로 부딪쳐도 멈추고 묻는다.
2. **Git 커밋, 태그, 브랜치 만들기와 전환, push는 사용자가 한다.** Claude는 커밋할 파일 목록만 보고한다.
3. **기준점 커밋 뒤에는 테스트와 기대값을 고정한다.** 테스트가 실패하면 앱 코드와 설정을 고치고, 테스트·기대값·비교 파일은 고치지 않는다. 기대값이 틀렸다고 보이면 근거와 함께 보고만 한다.
4. 원본 `.venv/`와 원본 `bakerydemodb`는 보존한다. 업그레이드는 새 가상환경(`.venv-target`, Python 3.12)과 DB 복사본에서만 시도한다.
5. 확인하지 못한 것은 「미확인」이다. 미확인은 통과로 세지 않는다.

`upgrade-wagtail` 스킬과 달라지는 점:

| 스킬이 말하는 것 | 이 저장소에서는 |
|---|---|
| 브랜치를 만들고 단계마다 커밋 | 커밋·브랜치는 사용자가 한다. 커밋할 때가 되면 멈추고 알린다 |
| 동작이 정말 바뀌었으면 테스트를 고친다 | 기준점 뒤에는 테스트·기대값을 고치지 않는다. 동작이 바뀌었다는 판단도 사용자에게 보고하고 결정을 받는다 |
| 릴리스를 한 번에 하나씩 | 먼저 목표 버전을 새 가상환경에서 한 번에 시도한다. 막히면 단계별 업그레이드로 넘어가기 전에 사용자에게 알린다(`../notes/problems.md` 「대안」) |

## 1. 목표 버전

| | 원본(`.venv`) | 목표(`.venv-target`) |
|---|---|---|
| Python | 3.10.22 | 3.12.x |
| Django | 4.0.10 | 6.x(6.0 또는 6.1) |
| Wagtail | 2.16.3 | 8.1(8.1.1이 최신) |

## 2. 유지할 기능과 완료 증거

기준은 `../notes/keep.md`의 원본 결과다. 「증거」 열이 이 기능을 끝났다고 말할 수 있는 근거다.

| # | 기능 | 지킬 것(keep.md) | 증거 |
|---|---|---|---|
| 1 | 메뉴 | 머리글 메뉴 6개와 순서(Breads, Locations, Blog, Gallery, Contact Us, About), 로고→`/`, 7개 경로 200 | 회귀 테스트 + **모바일 메뉴 직접 확인(C-6)** |
| 2 | 블로그 | 글 순서 6개, 태그별 글 목록과 순서(트리 순서, 날짜순 아님), 없는 태그 302 `/blog/` | 회귀 테스트 |
| 3 | 빵 | 11개의 순서, 원산지·종류 | 회귀 테스트 |
| 4 | 매장 | 6곳 순서, 영업시간, 주소, 영업 상태 문구(영업 중) | 회귀 테스트(시각 고정이 가능한 범위). `currently closed` 문구는 미확인 |
| 5 | 검색 | 원본 결과 표(keep.md 5번 정정판: 빵은 이름으로 나오고 본문 단어로는 안 나오며, 같은 번호 이미지 때문에 엉뚱한 빵이 섞이는 오탐까지 원본 동작) | 회귀 테스트 |
| 6 | 문의 | 필수 검증, 감사 화면 문구, 메일 제목·보낸이·받는이, 제출 건수 증가 | 회귀 테스트 |
| 7 | 외부 연동 API | `/api/v2/pages/` 응답의 항목 이름과 값(`detail_url`의 `127.0.0.1:8000` 포함) | **API 응답 비교(C-4)** + 회귀 테스트 |
| 8 | 데이터 | **페이지 31개(루트 포함), 이미지 37개 보존** | **데이터 확인(C-5)** |
| 9 | 홈·Gallery·About | 제목과 주요 문구 | 회귀 테스트(문구만 확인한 항목) |

## 3. 완료 확인 명령과 기대 결과

두 터미널 모두 먼저 입력한다(`CLAUDE.md` 「명령」). 원본 비교는 `copy_settings`, 목표 시도는 `target_settings`를 쓴다.

```powershell
$env:PYTHONPATH = "..\work\cfg"
$env:DJANGO_SETTINGS_MODULE = "copy_settings"     # 목표 쪽에서는 "target_settings"
```

### C-1 원본 보존 (매번, 작업 전후)

| 명령 | 기대 결과 |
|---|---|
| `(Get-FileHash .\bakerydemodb -Algorithm SHA256).Hash` | `3580eb02fd625f1372163abcdc56c02704b6d5d055471b3e18adc261d0556f24`(대소문자 무시) |
| `.\.venv\Scripts\python.exe -I -X utf8 -c "import sys,wagtail,django;print(sys.version.split()[0],wagtail.__version__,django.get_version())"` | `3.10.22 2.16.3 4.0.10` |
| `(Get-ChildItem .\bakerydemo\media\original_images -File).Count` | `39`. 파일별 sha256은 `../notes/media-inventory.md`와 비교한다(예전 통합 해시 `33f90d3f…`는 계산식을 몰라 쓰지 않는다) |
| `(Get-ChildItem .\bakerydemo\media -Recurse -File).Count` | `148`(원본 이미지 39 + 처음부터 있던 16 + 서버·테스트 점검 때 생긴 변환본 93). **이 값에서 늘어나면 안 된다.** 구분은 `../notes/media-inventory.md` |
| `git status --short` | 앱 코드·설정·`requirements/`가 의도하지 않게 바뀐 줄이 없다 |

### C-2 목표 환경

| 명령 | 기대 결과 |
|---|---|
| `.\.venv-target\Scripts\python.exe -I -X utf8 -c "import sys,wagtail,django;print(sys.version.split()[0],wagtail.__version__,django.get_version())"` | `3.12.x 8.1.x 6.x.y` |
| `.\.venv-target\Scripts\python.exe -X utf8 manage.py check` | `System check identified no issues (0 silenced).` |
| `.\.venv-target\Scripts\python.exe -X utf8 manage.py migrate --check` (DB 복사본 설정으로) | 종료 코드 0(적용 안 된 마이그레이션 없음) |

### C-3 같은 회귀 테스트가 원본과 업그레이드 후에 모두 통과

회귀 테스트는 **38개**다(`bakerydemo/tests/`).

| 파일 | 개수 | 기능 |
|---|---|---|
| `test_menu.py` | 5 | 메뉴 |
| `test_blog.py` | 6 | 블로그, 태그 순서 |
| `test_breads.py` | 3 | 빵 |
| `test_locations.py` | 4 | 매장(영업 중·영업시간 밖 문구는 시각 고정) |
| `test_search.py` | 6 | 검색 |
| `test_contact.py` | 3 | 문의 |
| `test_api.py` | 4 | API(저장된 JSON 12개와 오류 응답) |
| `test_data.py` | 4 | 데이터 |
| `test_static_pages.py` | 3 | 홈 · Gallery · About |

테스트는 복사 DB 설정으로 돈다. 준비는 `harness/SETUP.md`. 테스트가 쓰는 DB와 media는 실행마다 만드는 임시 사본이다.

| 명령 | 기대 결과 |
|---|---|
| `.\.venv\Scripts\python.exe -X utf8 manage.py test` (기준점 전, 원본) | `Found 38 test(s)`, `Ran 38 tests … OK`, `PINNED-DATA 확인: …` 줄, 종료 코드 0 |
| `.\.venv-target\Scripts\python.exe -X utf8 manage.py test` (업그레이드 후, 목표 DB 복사본 설정) | **같은 38개**, `OK`, `failures=0`, `errors=0`, `skipped`·`expected failures` 없음 |
| `git diff --stat <기준점> -- bakerydemo/tests harness` | 출력 없음(기준점 뒤 테스트와 기대값 변경 0) |

- 「같은 테스트」는 파일이 같다는 뜻이다. 기준점 이후 테스트 파일·기대값 파일이 한 줄도 바뀌지 않아야 한다.
- 목표 버전 쪽 `target_settings`는 `copy_settings`와 같은 모양이되 마이그레이션을 마친 DB 복사본을 `PINNED_DB_SOURCE`로 하고, 같은 `TEST_RUNNER`를 쓴다(§6).
- 검색 테스트는 빵 검색의 오탐(예: `soda`에 Bammy)까지 원본 동작으로 고정한다. 목표 버전에서 검색 엔진이 바뀌어 결과가 달라지면 테스트가 실패한다. 그때 테스트를 고치지 않고 「원본과 달라졌다」고 보고하고 사용자가 결정한다(`../notes/keep.md` 5번, `../notes/problems.md` P-20).

### C-4 API 응답 비교

목표 서버(`target_settings`, DB 복사본, `127.0.0.1:8040`)에서 받은 응답을 `../notes/baseline/`과 비교한다. 쿼리는 `../notes/keep.md` 7번 기준이다.

| 기준 파일 | 요청 |
|---|---|
| `api-pages.json` | `/api/v2/pages/` |
| `api-pages-offset20.json` | `/api/v2/pages/?limit=20&offset=20` |
| `api-page-60.json` `-62` `-34` `-64` `-69` | `/api/v2/pages/<id>/` |
| `api-pages-blog-all-fields.json` | `/api/v2/pages/?type=blog.BlogPage&fields=*` |
| `api-pages-search-yeast.json` | `/api/v2/pages/?search=yeast` |
| `api-pages-child-of-61.json` | `/api/v2/pages/?child_of=61` |
| `api-images.json` / `api-documents.json` | `/api/v2/images/` / `/api/v2/documents/` |

- 기대 결과: 12개 모두 JSON으로 읽어 키 이름과 값 전체가 같다(`total_count` 30, 기본 20개, `detail_url`·`html_url`은 `http://127.0.0.1:8000/…`, 이미지 37건, 문서 0건). 차이가 하나라도 있으면 실패이고, 무엇이 어떻게 다른지 그대로 보고한다. 차이를 스스로 「허용되는 변화」로 판단해 넘기지 않는다.
- 오류 응답도 같아야 한다: `?limit=50` → 400 `limit cannot be higher than 20`, `/api/v2/pages/99999/` → 404 `No Page matches the given query.`, `?limit=abc` → 400 `limit must be a positive integer`, `?type=nope.Nope` → 400 `type doesn't exist`, `?order=bogus` → 400 `cannot order by 'bogus' (unknown field)`, `?type=breads.BreadPage&fields=origin,bread_type` → 400 `unknown fields: bread_type, origin`.
- 도구는 아직 없다(§6). 비교를 쓰기 전에, 원본 서버에서 같은 요청이 baseline 파일과 같은지 먼저 확인한다. 저장할 때의 정확한 쿼리 문자열이 파일에 기록돼 있지 않기 때문이다.

### C-5 데이터 보존: 페이지 31개, 이미지 37개

`bakerydemo/tests/test_data.py`가 확인한다(테스트 4개). 목표 환경에서는 마이그레이션을 마친 DB 복사본을 출처로 한 임시 사본에서 같은 테스트를 돌린다.

```powershell
$env:PYTHONPATH = "..\work\cfg"; $env:DJANGO_SETTINGS_MODULE = "target_settings"   # 원본 쪽은 copy_settings
.\.venv-target\Scripts\python.exe -X utf8 manage.py test bakerydemo.tests.test_data -v 2
```

| 테스트 | 기대 결과 |
|---|---|
| `test_page_and_image_counts` | `wagtailcore_page` **31**(루트 포함), 이미지 **37** |
| `test_other_row_counts` | 글 6 · 빵 11 · 매장 6 · 영업시간 42 · 태그 13 · 글-태그 12 · 작성자 4 · 빵 종류 18 · 원산지 25 · 재료 5 · 제출 기록 1 |
| `test_page_list_matches_summary` | 페이지 31개의 (id, url_path, title, live, show_in_menus)가 `bakerydemo/tests/expected/db-summary.txt`(= `../notes/baseline/db-summary.txt`)와 같다 |
| `test_image_list_matches_summary` | 이미지 37개의 (id, 제목, 파일, 가로, 세로)가 같다 |

- 기대 출력: `Ran 4 tests … OK`.
- 비교에서 제외: 검색 기록, 세션, 로그 기록, 마이그레이션 기록, 검색 색인 항목 수, 이미지 변환본(rendition) 행.
- 파일 쪽은 C-1의 `original_images` 39개(파일별 sha256 비교)로 본다. 위 테스트는 DB만 본다.

### C-6 모바일 메뉴 직접 확인 (사람이 한다)

자동 테스트로 대신하지 않는다. 마크업이 같아도 `bootstrap.min.js`·`jquery`가 동작하지 않으면 깨지기 때문이다.

1. 목표 서버를 8040에서 켠다(DB 복사본).
2. 브라우저로 `http://127.0.0.1:8040/blog/`를 열고 창을 좁혀 ☰ 단추가 보이게 한다.
3. ☰를 한 번 누른다 → Breads, Locations, Blog, Gallery, Contact Us, About 링크 6개가 나타난다.
4. 다시 누른다 → 링크가 숨겨진다.
5. 브라우저 개발자 도구의 콘솔에 오류가 없다.

- 기록: 사용자가 날짜, 브라우저, 결과를 알려 주면 그때 반영한다. **사용자가 확인하기 전에는 「미확인」이고, Claude가 통과로 적지 않는다.**

## 4. 변경 허용 범위

`CLAUDE.md` 「단계와 편집 범위」, 「폴더별 편집 범위」와 같다. 요약은 아래이고, 어긋나면 `CLAUDE.md`를 따른다.

| 대상 | 고정 단계(기준점 전) | 업그레이드 단계(기준점 후) |
|---|---|---|
| `bakerydemo/{base,blog,breads,locations,search}/`, `bakerydemo/api.py`, `bakerydemo/urls.py` | 금지 | `../notes/problems.md` 항목을 풀기 위해 허용 |
| `bakerydemo/*/migrations/` | 금지 | 임포트 경로 수정만. 새 마이그레이션과 내용 변경은 먼저 보고 |
| `bakerydemo/settings/{base,dev}.py` | 금지 | 허용. `base.py:91`의 `DEFAULT_AUTO_FIELD`는 지우지 않는다 |
| `bakerydemo/templates/`, `bakerydemo/static/` | 금지 | 필요한 최소 수정만 |
| `requirements/base.txt` | 금지 | 허용(설치는 확인 창을 거친다) |
| 운영 전용(`production.py`, `requirements/production.txt`, `runtime.txt`, `Dockerfile`, `Procfile`, `app.json`, `docker-compose.yml`, `.travis.yml`, `vagrant/`) | 금지 | 지시가 있을 때만 |
| `bakerydemo/base/fixtures/` | 금지 | 금지 |
| `bakerydemo/tests/`, `harness/` (이 문서, 비교 도구, 기대값 파일) | **새로 추가만** | **수정·삭제·skip 금지.** 새 파일 추가도 먼저 묻는다 |
| `bakerydemodb`, `bakerydemo/media/`, `.venv/`, `../notes/baseline/` | 읽기 전용 | 읽기 전용 |
| `../notes/keep.md` | 사용자 요청이 있을 때만 | 같음 |
| `../notes/problems.md` | 상태 갱신 | 상태 갱신 |
| `../work/` | 복사 DB와 설정 파일만(§5) | 같음 |
| `.claude/`, `CLAUDE.md` | 사용자가 바꾼다 | 사용자가 바꾼다 |
| `tatus --short`, `NVIDIA Corporation/` | 그대로 둔다 | 그대로 둔다 |

## 5. 기준점과 Git

- 사용자가 기준점 커밋(권장 태그 이름 `baseline`)을 한다. 기준점에는 `bakerydemo/tests/`, `harness/`, `.claude/settings.json`, `CLAUDE.md`가 들어가야 한다. 지금은 모두 아직 추적되지 않은 파일이다.
- 기준점 전에 원본 `.venv`에서 `manage.py test`가 전부 통과하고 C-1이 맞아야 한다. 그 N과 원본 DB 해시를 보고에 적는다.
- 기준점 뒤 테스트 보호는 사용자가 `.claude/settings.json`의 deny에 규칙을 더해 켠다(보고 참고). 그 변경도 사용자가 커밋한다.
- 작업이 끝나면 Claude는 `CLAUDE.md` 「결과 보고 형식」 6항목으로 보고하고, 커밋 대기 파일 목록을 준다.

## 6. 준비 상태 (이 문서의 명령이 돌려면 필요)

| 필요한 것 | 상태 | 쓰이는 곳 |
|---|---|---|
| `..\work\cfg\copy_settings.py`, `..\work\db\copy.sqlite3`, `..\work\media\` | **있음**(2026-12-14). 다른 PC에서 만드는 법은 `harness/SETUP.md`. 저장소 밖이라 git에 없다 | 원본 쪽 서버·테스트 |
| `bakerydemo/tests/` 회귀 테스트 38개 | **있음**, 원본 `.venv`에서 통과 | C-3, C-5 |
| `harness/compare_api.py` | **있음**. 저장된 JSON 12개 모두 같은 요청을 찾았고 일치 | C-4 |
| `harness/check_data.py` | **만들지 않는다.** `test_data.py`가 대신한다(C-5) | |
| `harness/original-freeze.txt` | **있음**. 원본 `.venv` 패키지 38개 | C-1 |
| `..\work\cfg\target_settings.py`, `..\work\db\target.sqlite3`, 목표용 media 복사본 | 없음. 복사는 시도마다 원본에서 새로 한다(마이그레이션은 되돌릴 수 없다) | 목표 시도 |
| `.venv-target`(Python 3.12) | 없음 | C-2~C-6 |
| 기준 데이터 출처 | **복사 DB**로 결정. 테스트가 `test_data.py`로 31/37과 목록을 확인한다 | 테스트 |
| media 계산식 | 예전 통합 해시의 식은 모른다. 파일별 sha256 기록으로 대체(`../notes/media-inventory.md`) | C-1 |

## 7. 합격 판정

아래가 모두 사실이고 각각 실행 결과가 있어야 완료다.

1. C-1 전후가 맞다. 원본 DB와 `.venv`가 그대로다.
2. C-2 목표 환경이 `3.12.x / 8.1.x / 6.x`이고 `check`와 `migrate --check`가 통과한다.
3. C-3 같은 테스트 파일이 원본과 목표에서 같은 N으로 모두 통과하고, 기준점 뒤 테스트·기대값 변경이 0이다.
4. C-4 API 응답 12개와 오류 응답이 baseline과 같다.
5. C-5 페이지 31개, 이미지 37개와 목록이 보존됐다.
6. C-6 모바일 메뉴를 사용자가 직접 확인했다.

완료로 세지 않는 것: `currently closed` 문구, 나머지 글 5개 상세, 10건 초과 검색의 쪽 나눔, 관리자 화면의 문의 제출 목록, 지도(모두 `../notes/keep.md`에서 미확인). 이들은 보고에 「미확인」으로 남긴다.
