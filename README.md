# 기분 터미널 테마

기분별·재미용 터미널 색 테마 모음. Orca, Warp, iTerm2, macOS 터미널, Ghostty, Windows Terminal용 파일을 받을 수 있다.

**페이지:** https://chae-sumin.github.io/mood-terminal-themes/

**라이선스:** MIT (`LICENSE`). 테마 색과 코드 모두 출처만 남기면 자유롭게 쓸 수 있다. 페이지가 불러오는 JSZip(MIT)과 폰트(IBM Plex Sans KR, JetBrains Mono, OFL)는 CDN에서 불러오며 레포에 포함하지 않는다. 데일리 날씨 자료는 기상청 단기예보(공공데이터포털, 공공누리 제1유형)와 Open-Meteo(CC BY 4.0)

## 폴더 구조

| 경로 | 내용 |
|---|---|
| `themes/*.yaml` | **테마 원본** (Warp 형식). 모든 결과물은 여기서 만들어진다 |
| `tools/themes-meta.py` | 페이지에 올릴 테마 목록·순서·설명. **여기에 없는 테마는 페이지와 Orca 플러그인에 안 들어간다** |
| `tools/build-all.sh` | 전체 빌드 (아래 결과물을 모두 다시 만듦) |
| `tools/build-themes-json.py` | yaml → `site/themes.json` |
| `tools/apple-terminal.swift` | 테마마다 macOS 터미널(.terminal) 프로필 파일을 따로 만든다 → `site/apple/<slug>.terminal` (데일리는 `site/daily-apple/`, 커밋 안 함). 색을 sRGB로 정확히 저장, macOS 필요 |
| `tools/build-orca-plugin.js` | `site/index.html`의 생성 코드로 Orca 플러그인 폴더 생성 |
| `tools/build-pages.sh` | `site/` → `_site/` (GitHub Pages용 문서 뼈대와 SEO 태그 추가, `sitemap.xml` 생성). GitHub Actions가 실행한다 |
| `tools/weather.py` | 데일리용 오늘 날씨 (기상청 → Open-Meteo 예비, 재시도). 클라우드 예약 작업이 쓴다 |
| `tools/seo.py` | 페이지별 SEO 조각: `<title>`·설명·OG·JSON-LD, 크롤러용 정적 테마 목록, sitemap. `build-pages.sh`가 호출한다 |
| `tools/make-og.py` → `site/og.png` | 공유 미리보기 이미지(1200×630). macOS + Chrome으로 직접 실행하고 png를 커밋한다 |
| `tools/make-preview.py` → `preview.html` | 로컬 미리보기 (`themes/`의 모든 yaml 표시, 레포에는 안 올림) |
| `tools/cvd-check.py` | 색각 검사. 적색맹·녹색맹·청색맹 시뮬레이션에서 색끼리 차이(ΔE2000)와 대비를 출력 (`python3 tools/cvd-check.py themes/파일.yaml`). `--simulate deutan 원본.yaml`은 그 시야로 바꾼 yaml을 출력 |
| `tools/preview-theme.sh` | 터미널에서 테마 색 출력 (`tools/preview-theme.sh themes/파일.yaml`, 트루컬러 터미널 앱에서 실행) |
| `site/index.html`, `site/themes.json`, `site/og.png`, `site/apple/` | 공유 페이지. `apple/`은 macOS 터미널 파일 (받기를 누를 때만 가져옴) |
| `daily/YYYY-MM-DD.yaml`, `.json` | 데일리 테마 원본(yaml)과 그날 날씨·설명(json). 아래 "데일리 테마" 참고 |
| `tools/build-daily-json.py` | `daily/` → `site/daily.json` (커밋 안 함. GitHub Actions가 만든다) |
| `orca-plugin/mood-terminal-themes/` | Orca 플러그인. **Orca가 이 경로에서 설치했으므로 옮기거나 지우지 않는다** |
| `.github/workflows/pages.yml` | `main`에 push하면 페이지 배포 |

## 테마 규칙

- **파일 이름**: 소문자-하이픈. 분류 접두사를 붙인다.
  - `mood-<기분>-<이름>.yaml`: 기분별 테마 (매일 쓰기 좋은, 가독성 우선)
  - `fun-<이름>.yaml`: 재미용 테마 (콘셉트 우선). 페이지에서 `fun-` 접두사로 따로 묶인다
  - `cvd-<이름>.yaml`: 색각 테마. 색약(색각 이상)을 위한 테마와, 기존 테마를 색약 시야로 바꾼 체험용(`cvd-view-<시야>-<원본>`, 시야는 `redgreen`(적록색맹, 녹색맹 시뮬레이션으로 대표) / `blueyellow`(청색맹)). 페이지에서 "색각 테마"로 따로 묶인다
  - 접두사 없는 것(`after-hours-lamp`, `abyssal-bioluminescence`)은 기분별 묶음에 들어간다
- **`name`**: `Mood · 이름`, `Fun · 이름`, `CVD · 이름` 형식. 페이지 카드에서는 접두사를 떼고 보여준다
- **yaml 형식**: `accent`, `cursor`, `background`, `foreground`, `details`, `terminal_colors.normal/bright`의 8색(black, red, green, yellow, blue, magenta, cyan, white). 색은 모두 `"#rrggbb"`
- **`details`**: 어두운 배경은 `darker`, 밝은 배경은 `lighter`. 페이지의 다크/라이트 구분과 Orca의 `mode`가 이 값으로 정해진다
- **가독성**: 글씨는 다 보여야 한다. 특히 `foreground`와 normal 색들이 배경 위에서 읽히는지 확인
- **색각 테마(`cvd-`)**: 빨강/초록을 색상만으로 나누지 않는다 (빨강 → 주황·버밀리온, 초록 → 하늘색 계열, 밝기 차이도 벌린다). `tools/cvd-check.py`로 세 시야 모두에서 6색(red~cyan)끼리 최소 ΔE가 대략 다크 12 이상, 라이트 8 이상이 되게 맞춘다
  - 체험용은 `--simulate`로 원본을 그대로 변환해 만든다 (직접 색을 고치지 않음). 원본은 알록달록한 테마로 고른다 (색이 빠지는 차이가 크게 보이게)
  - 체험용은 `themes-meta.py`의 `BASE`에 원본을 적는다. 페이지에서 카드가 두 칸 너비가 되고 원본과 나란히 보인다
- **창작만**: 기존 유명 테마를 베끼거나 이름을 따오지 않는다. 남의 테마 파일은 레포에 올리지 않는다
- **설명 문구**: `themes-meta.py`에 (기분 라벨, 한 줄 설명). 공개 레포이므로 실명·개인 정보는 넣지 않는다

## 새 테마 추가·수정 순서

1. `themes/`에 yaml 파일을 만들거나 고친다
2. 새 테마면 `tools/themes-meta.py`의 `META`에 한 줄 추가 (원하는 표시 순서 위치에)
3. 빌드: `tools/build-all.sh`
   - 마지막에 `orca plugin valid`가 나와야 정상
4. 확인: `open preview.html`
5. Orca 반영 (아래)
6. 커밋하고 `git push` → GitHub Actions가 페이지를 다시 배포한다

## Orca 플러그인 반영

- 플러그인 키: `local.mood-terminal-themes` (테마만 있는 플러그인이라 승인 불필요)
- **버전을 올려야 업데이트된다.** `site/index.html`의 `orcaPlugin()` 안 `version:"x.y.z"`를 올린 뒤 `tools/build-all.sh`
- 반영: `orca plugin update local.mood-terminal-themes`
- 처음 설치(또는 재설치): `orca plugin install <이 레포 경로>/orca-plugin/mood-terminal-themes`
- Orca 테마 JSON은 정해진 키만 허용한다 (모르는 키는 validate에서 거부): `background`, `foreground`, `cursor`, `cursorAccent`, `selectionBackground`, 8색, `bright*` 8색. 배경 이미지·그라데이션은 불가
- Orca는 선택한 터미널 테마 색으로 Claude CLI 테마(`~/.claude/themes/orca.json`)도 맞춰준다

## 공유 페이지

- GitHub Pages: `main`에 push하면 `.github/workflows/pages.yml`이 `tools/build-pages.sh`로 `_site/`를 만들어 배포한다
  - 레포 설정: Pages 소스는 GitHub Actions, `github-pages` 환경의 배포 허용 브랜치에 `main`이 있어야 한다 (없으면 "not allowed to deploy"로 실패)
- 카드마다 "선택" 체크박스가 있고, "선택한 N개 받기"로 고른 것만 한 파일(zip, Windows Terminal은 JSON 배열)로 받는다. 전체 받기와 같은 `pack()`을 쓴다
- 카드 빈 곳을 더블클릭해도 선택이 토글된다
- "보이는 테마 모두 선택"은 지금 필터(다크/라이트, 데일리 기간)에 보이는 카드만 전부 체크한다. 그다음 필요 없는 것만 풀면 된다
- 데일리 페이지 위에는 깃허브 잔디 같은 날짜 칸이 있다. 칸 하나를 배경색/강조색 반반(대각선)으로 칠하고, 누르면 그날 카드로 이동한다 (`grass()`)
  - 기간: 7일 / 월 / 전체. 기본은 오늘까지 최근 7일(달력 주가 아님). ‹ › 로 7일씩 이동하고, 7일 칸은 오늘에서 7일씩 끊는다. 보고 있는 기간의 칸만 진하게 보인다. 다른 기간의 칸을 누르면 그날이 들어 있는 7일/월로 바뀐다
- 받기 버튼: Claude Artifact 안에서 열면 Claude 저장 기능(`downloads`)을, 그 밖(GitHub Pages 등)에서는 일반 브라우저 다운로드를 쓴다. 코드는 `site/index.html`의 `save()` 하나
- `site/index.html`에는 문서 뼈대(doctype, charset)를 넣지 않는다. Pages용 뼈대는 `build-pages.sh`가 붙인다 (Claude Artifact로 올릴 때도 그대로 쓸 수 있게)

### SEO

- `build-pages.sh`가 `tools/seo.py`로 넣는다. `site/index.html`의 `<title>`은 Artifact용이라 Pages에서는 빼고 페이지별 title을 head에 넣는다
  - head: title, description, canonical, OG(og:image = `og.png`), Twitter 카드, 파비콘, JSON-LD(`CollectionPage` + 테마 `ItemList`)
  - 본문: `site/index.html`의 `<p class="note">테마를 불러오는 중…</p>` 자리를 정적 테마 목록(이름·라벨·설명)으로 바꾼다. JS가 뜨면 카드로 바뀌고, JS를 안 돌리는 크롤러·미리보기도 내용을 읽을 수 있다. **이 문구를 바꾸면 `build-pages.sh`의 치환도 같이 바꾼다**
  - 메인과 데일리는 title·설명·canonical이 따로다 (`seo.py`의 `PAGES`)
  - `_site/sitemap.xml`: 메인·데일리 두 주소
- 문구(title·설명)를 바꾸려면 `seo.py`의 `PAGES`를 고친다. 대표 테마가 크게 바뀌면 `python3 tools/make-og.py`로 `site/og.png`를 다시 만든다 (`PICK` 목록)
- `chae-sumin.github.io` 루트가 아니라 하위 경로라 `robots.txt`는 둘 수 없다 (크롤러는 도메인 루트만 읽음). 검색 등록은 Google Search Console에서 URL 접두어 속성으로 이 주소를 추가하고 `sitemap.xml`을 제출한다
- 검색 등록: Google Search Console(URL 접두어 속성)과 네이버 서치어드바이저에 등록했다. 소유 확인 태그는 `seo.py`의 `VERIFY`에 있고 두 페이지 head에 들어간다. **지우면 소유 확인이 풀린다**. 사이트맵 주소: `https://chae-sumin.github.io/mood-terminal-themes/sitemap.xml`
- 레포 토픽(GitHub 검색용): terminal-theme, color-scheme, iterm2, ghostty, warp, windows-terminal, macos-terminal, colorblind, accessibility
- Claude Artifact로 올릴 경우: `site/index.html` + `files: {"themes.json": "site/themes.json", "apple/<slug>.terminal": ...}` (apple 파일 전부) + `capabilities: {"downloads": true}` + icon `palette`
- **용량 규칙**: `themes.json`·`daily.json`에는 테마당 1~2KB 정도의 색·설명만 넣는다. macOS 터미널 파일은 테마당 약 110KB라 JSON에 넣지 않고 `apple/<slug>.terminal`로 따로 두며, 페이지의 `appleFile()`이 받기를 누를 때만 가져온다 (예전에는 JSON에 넣어서 테마 20개에 2.2MB, 데일리는 1년이면 40MB가 됐음)

## 데일리 테마

매일 아침 Claude 예약 작업(클라우드)이 서울 날씨를 보고 그날 테마를 하나 만들어 `main`에 push한다. 페이지: `/daily/`

- 파일: `daily/YYYY-MM-DD.yaml` (테마, 위 yaml 형식과 같음) + `daily/YYYY-MM-DD.json` (날씨·설명)
  - yaml `name`: `Daily · 영어 이름`
  - json: `{"date", "weather"(한국어 한두 단어), "tmin", "tmax", "rain_prob", "wind_kmh", "source"("kma"|"open-meteo"), "desc"(한국어 한두 문장)}`
- 날씨: `tools/weather.py`가 가져와 한 가지 형식의 JSON으로 출력한다
  - 순서: 기상청 단기예보(공공데이터포털, 키 필요) → 실패하면 Open-Meteo → 둘 다 실패하면 쉬었다 다시 (최대 4번, 약 8분)
  - Open-Meteo 무료 한도는 IP 단위라, 클라우드처럼 IP를 여럿이 함께 쓰면 남의 요청 때문에 막힌다 (2026-12-04 실패 원인). 기상청은 키 단위 한도라 그런 일이 없다
  - 키: 클라우드 환경 변수 `KMA_API_KEY`(일반 인증키, Decoding)와 `KMA_API_EP`. 기상청 키는 주소의 `serviceKey=`로 보내야 해서 네트워크 시크릿(헤더 전용)이 아닌 환경 변수에 둔다. **키는 레포·커밋·출력에 남기지 않는다**
  - 클라우드 허용 도메인: `apis.data.go.kr`, `api.open-meteo.com`
  - 위치(격자·좌표)는 예약 작업 프롬프트에서만 넘긴다. 레포에는 넣지 않는다
  - 출처 표시: 기상청 자료는 공공누리 제1유형(출처 표시), Open-Meteo는 CC BY 4.0이라 데일리 페이지 소개 문구에 둘 다 적어 둔다
- 날씨와 기온을 색으로 옮긴다. 맑음/흐림/비/눈, 덥고 추움, 바람 등이 색조·강조색·대비에 드러나게
- **기본은 다크 테마**(`details: darker`). 라이트 테마를 잘 안 쓰므로, 맑은 날도 어두운 배경 위의 따뜻하고 밝은 강조색·글자색으로 표현한다
  - 라이트는 두 경우에만 쓴다
    - 정말 화창한 날: `weather.py`가 `"clear": true`(낮 내내 맑음)
    - 눈이 제대로 오는 날: 눈 양을 보고 판단한다. 낮 동안 여러 시간 눈(`precip_type`이 `눈`, `rain_hours` 4시간 이상 정도)이 오거나 적설·강수량이 뚜렷하면 흰 눈 바탕의 라이트도 된다
  - 눈이 잠깐 오고 마는 날(`한때 눈`, 3시간 이하)이나 진눈깨비(`비/눈`, `빗방울/눈날림`)는 다크로 한다 (질척하고 어두운 느낌)
- 테마 규칙(가독성, 창작만, 개인 정보 없음)은 위와 같다. 기존 테마나 최근 데일리와 너무 비슷하지 않게
- 위치는 "서울"로만 적는다. 더 자세한 위치는 레포에 넣지 않는다
- `themes-meta.py`와 Orca 플러그인에는 넣지 않는다 (매일 버전이 올라가지 않게). 페이지에서만 받는다
- 같은 날짜 파일이 이미 있으면 새로 만들지 않는다
- **커밋 메시지**: 데일리 커밋 맨 끝(attribution 줄 앞)에 `Co-Authored-By: Chae-Sumin <cotnmin@gmail.com>` 줄을 넣어 소유자 이름을 남긴다. 이 레포 기존 커밋 작성자와 같은 값이다. 로컬에서 하는 커밋은 작성자가 이미 소유자 계정이라 이 줄을 넣지 않는다. 그 외 실명·회사 정보는 넣지 않는다
- 배포: `daily/`가 바뀌면 Actions(macOS 러너)가 `build-daily-json.py` → `apple-terminal.swift daily.json daily-apple` → `build-pages.sh` 순서로 만든다 (`_site/daily/apple/`)
- 용량: `daily.json`은 하루 약 1.6KB라 10년 치(3,650개)도 압축 전송 약 2MB. 그 이상 쌓이면 연도별로 나누는 걸 검토
  - 데일리 페이지는 같은 `site/index.html`에 `window.MTT_DAILY = true`를 붙여 `_site/daily/index.html`로 만든 것
- 로컬 확인: `python3 tools/build-daily-json.py && (cd site && swift ../tools/apple-terminal.swift daily.json daily-apple) && tools/build-pages.sh` 후 `_site/`를 로컬 서버로 연다

## 페이지가 만드는 형식

많이 쓰는 순서(대략적인 추정)로 페이지 버튼과 이 표를 정렬한다. 처음 열면 iTerm2가 선택돼 있다.

| 터미널 | 파일 | 비고 |
|---|---|---|
| iTerm2 | `.itermcolors` | sRGB plist |
| Windows Terminal | `.json` scheme | magenta는 `purple`로 매핑 |
| macOS 터미널 | `.terminal` | 강조색 없음. 배경·글자·커서·16색만. 웹에서 받은 파일은 더블클릭하면 Gatekeeper가 막으므로 설정 → 프로파일 → 가져오기로 안내 |
| Warp | `.yaml` | 원본 그대로. `~/.warp/themes/` |
| Ghostty | 확장자 없는 테마 파일 | `~/.config/ghostty/themes/`, 설정에 `theme = 이름` |
| Orca | 플러그인 폴더 (zip) | `orca plugin install 폴더` |

형식을 고치려면 `site/index.html`의 `iterm()`, `ghostty()`, `wtScheme()`, `orcaTheme()`, `orcaPlugin()`을 수정한다. Orca 플러그인도 같은 코드로 만들어지므로 같이 바뀐다.

## 검증된 것 / 안 된 것

- 검증됨: Orca 플러그인 validate 통과·설치, iTerm2/macOS 터미널 파일 `plutil -lint` 통과, macOS 터미널 색 값 복원 정확
- 검증됨 (2026-12-01, 페이지와 같은 코드로 만든 파일 22개): iTerm2 프리셋 가져오기와 색 값 일치, Ghostty 자체 설정 검사기(`ghostty +validate-config --config-file=<테마 파일>`) 통과, Windows Terminal 스킴 키·색 형식, macOS 터미널 파일 `plutil -lint` 통과, `apple/*.terminal`을 받아 zip에 넣는 경로
- 아직 안 됨: 브라우저에서 실제 버튼 눌러 다운로드, Warp(로그인 전에는 테마를 안 불러와 자동 확인 불가), Windows Terminal 실제 적용(맥에 없음)
