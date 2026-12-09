# CLAUDE.md

이 파일은 Claude Code(claude.ai/code)가 이 저장소의 코드를 작업할 때 참고할 지침을 제공합니다.

## 프로젝트 개요

한국 취업 및 커리어 개발을 위한 포트폴리오 웹사이트입니다. GitHub Pages에 배포 가능한 정적 사이트(HTML/CSS/JavaScript)로, 다음을 포함합니다:
- 다중 포트폴리오 섹션 (이력서, 자기소개서, 온라인 명함, 학습 아카이브)
- PDF 문서 생성을 위한 Python 기반 빌드 파이프라인
- 데이터 기반 학습 아카이브 대시보드 (62개 이상 항목)
- 라이트/다크 테마 지원 반응형 디자인
- 21개 이상 포트폴리오 카드가 포함된 프로젝트 아카이브

## 폴더 구조

**핵심 페이지:**
- `index.html` — 메인 자기소개 랜딩 페이지
- `cover_letter/profile.html` — 프로필 및 지원 동기 페이지
- `online_business_card/business-card.html` — 인터랙티브 3D 명함
- `cv/resume.html` — 이력서 문서
- `portfolio_achieve/index.html` — 프로젝트 아카이브 카드 (PROJ_01-21)
- `study_note_record_organization/dashboard/index.html` — 학습 아카이브 대시보드

**데이터 및 빌드:**
- `data/` — 원본 자료 (학습 노트, 과제, 프로젝트 참고자료)
- `docs/` — PDF 빌드 스크립트 및 챕터 원본
- `study_note_record_organization/scripts/` — 학습 아카이브 빌드 스크립트

**설정 및 보안:**
- `.gitignore` — 표준 Git 제외 사항
- `robots.txt` — 검색엔진 및 봇 접근 규칙
- `.well-known/tdmrep.json` — 텍스트/데이터 마이닝 예약 표시

## 명령어 및 빌드 프로세스

### 학습 아카이브 파이프라인
학습 자료 추가/업데이트 후 학습 대시보드 다시 빌드:
```powershell
cd study_note_record_organization
python scripts/build_output.py     # 노트 추출, 카탈로그 및 요약 생성
python scripts/build_static_site.py # 대시보드 HTML/CSS/JS 생성
```

**검증:** `build_output.py`는 `EXPECTED_STUDY_GROUPS = 44` 개수를 강제합니다. 이 개수가 변경되면 `study_note_record_organization/output/study-audit.txt`에서 출력 결과를 감사하세요.

### 기술 문서 PDF 생성
5개의 PDF 기술 문서 중 하나를 다시 빌드:
```powershell
python docs/build_portfolio_book.py      # 메인 포트폴리오 단행본
python docs/build_code_reference.py      # 함수/클래스 문서 + 유사코드
python docs/build_codebook.py            # 파일 순서별 코드 설명
python docs/build_source_bundle.py       # 주석이 붙은 소스 코드 모음
python docs/build_specs.py               # 요구사항, 흐름, 프로세스 다이어그램
```

**브라우저 요구사항:** 다이어그램 렌더링은 헤드리스 Edge/Chrome을 사용합니다. 다이어그램 렌더링을 위해 인터넷 연결이 필요합니다. 브라우저를 찾는 경로: `C:\Program Files\Microsoft\Edge\Application\msedge.exe` 또는 Chrome.

### 로컬 테스트
```powershell
# 옵션 1: 직접 파일 열기 (대부분의 페이지에서 작동)
# 브라우저에서 index.html 열기

# 옵션 2: 로컬 HTTP 서버 (대시보드 히어로 이미지에 필요)
# VS Code Live Server 확장 프로그램 사용 또는:
# python -m http.server 8000
# 그 다음 http://localhost:8000/study_note_record_organization/dashboard/ 방문
```

## 아키텍처 설명

### 학습 아카이브 (study_note_record_organization/)
- **data/** → 실제 강의/책의 원본 파일 (hwpx, docx, pdf, txt, html, vb 파일)
- **scripts/build_output.py** → 텍스트 추출, 비밀번호/개인정보 가림 (학번, 교수명) 처리, 생성:
  - `output/study/` — 메타데이터 포함 JSON 카탈로그 (slug, 태그, 요약)
  - `output/assignment/` — JSON 과제 카탈로그
  - `output/_extracted/` — docx/pdf 원본의 텍스트 추출 캐시
  - 대시보드 렌더링용 마크다운 파일
- **dashboard/js/data.js** — 미리 빌드된 학습/과제 카탈로그 (대시보드에서 로드)
- **dashboard/js/hero-images.js** — 742개 히어로 갤러리 이미지 파일 경로 목록

**핵심 디자인:** 원본 문서는 `data/`에 유지됩니다. 대시보드는 원본 파일이 아닌 `output/`의 미리 빌드된 JSON 카탈로그를 읽습니다. 이러한 분리를 통해 개인정보 가림, 비밀 제거, 선택적 접근 제어가 가능합니다.

### 기술 문서 빌드 (docs/)
마크다운 챕터에서 생성된 5개의 PDF 문서:
- **portfolio-book/** — 7개 챕터: 프로젝트 개요, Cursor AI 방법론, 기술 스택, 거버넌스
- **codebook/** — 4개 챕터: 화면 코드, 빌드 스크립트
- **specs/** — 10개 챕터: 요구사항, 행위자, 프로세스 흐름, 다이어그램
- 빌드 스크립트 흐름: 마크다운 → HTML → Chromium/Edge 헤드리스 → PDF

**다이어그램 처리:** 마크다운의 Mermaid 다이어그램은 감지되어 브라우저 헤드리스 모드로 렌더링됩니다. 렌더링을 위해 인터넷 연결이 필요합니다. 생성된 다이어그램은 `docs/diagrams/`에 캐시되며 콘텐츠가 변경되지 않으면 재사용됩니다.

### 자료 보호
`js/protect-resources.js`가 방지:
- 복사/잘라내기/붙여넣기 작업 ("자료에 대해서 퍼가는 것을 방지하였습니다." 표시)
- 우클릭 컨텍스트 메뉴
- 승인되지 않은 도메인에서 로드 (iframe/CORS 확인)

**예외:** 학습 아카이브 검색 입력은 사용성을 위해 제외됩니다.

### 허용 도메인 및 보안
`js/protect-resources.js`의 화이트리스트:
- `ackdark23358.github.io`
- `localhost`
- `127.0.0.1`

화이트리스트에 없는 프레임은 실제 콘텐츠 대신 자리표시자를 표시합니다.

### SEO 및 봇 규칙
- **robots.txt** → 자료 페이지(`/cover_letter/`, `/cv/`, `/study_note_record_organization/`, `/data/`, `/docs/`)의 봇을 차단합니다. 메인 자기소개서 페이지(`index.html`)는 검색 가능합니다.
- **생성형 AI 봇** → `robots.txt`와 `tdmrep.json`에서 GPTBot, Google-Extended, ClaudeBot, PerplexityBot을 차단

## 콘텐츠 업데이트 가이드

| 콘텐츠 | 위치 | 편집 단계 |
|---------|----------|-----------|
| 메인 자기소개 | `index.html` | 텍스트 직접 편집 |
| 프로필 페이지 | `cover_letter/profile.html` | HTML 텍스트 편집 |
| 온라인 명함 | `online_business_card/business-card.html` | HTML 편집; `js/script.js`에서 애니메이션 조정 |
| 이력서 | `cv/resume.html` | HTML 텍스트 편집 |
| **학습 아카이브** | `data/data_study_note_record_organization/` | `.txt` 또는 `.docx` 파일 추가, `build_output.py` 실행 |
| **프로젝트 아카이브** | `portfolio_achieve/index.html` 데이터 편집 또는 새 PROJ 카드 추가 |
| 포트폴리오 북 챕터 | `docs/portfolio-book/` → `build_portfolio_book.py` 실행 |
| 코드북 챕터 | `docs/codebook/` → `build_codebook.py` 실행 |
| 기술명세 | `docs/specs/` → `build_specs.py` 실행 |
| 테마/네비게이션 스타일 | `css/site-header.css`, `css/styles.css` |
| 자료 보호 | `js/protect-resources.js`, `robots.txt` |

## 데이터 개인정보 보호 및 마스킹

**빌드 스크립트의 자동 마스킹:**
- API 키 (Google, OpenAI, GitHub, AWS, Slack, Firebase) → `142857`
- 과제의 학번 → `OOOOOOOO`
- 과제의 교수명 → `OOO 교수님`
- ID가 있는 파일명 → 정제됨

**수동 검토 필요:**
- 공개 페이지의 실명, 얼굴, 특정 학교명
- 공개 섹션의 개인 전화번호/이메일

## 테마 및 스타일링
- 라이트/다크 토글은 `localStorage`에 저장됨 (키: 테마 선호도)
- 색상용 루트 CSS 변수 (`css/styles.css`에 정의)
- 반응형 중단점: 768px (이하에서 햄버거 메뉴)
- 모바일 네비 스크롤 수정 "자료" 드롭다운 길이 → `css/site-header.css` 및 `js/main.js` 확인

## 테스트 체크리스트
- [ ] 로컬 페이지 탐색 작동 (모든 헤더 링크 기능함)
- [ ] 테마 토글이 페이지 새로고침 후 유지됨
- [ ] 모바일 반응형 (768px 중단점)
- [ ] 학습 대시보드 로드 및 히어로 이미지 표시 (로컬 서버 필요)
- [ ] 프로젝트 아카이브 카드 올바르게 렌더링됨
- [ ] 자료 보호가 복사/붙여넣기 차단 (콘솔에서 메시지 확인)
- [ ] PDF 빌드 브라우저 오류 없이 완료 (Edge/Chrome 가용성 확인)

## GitHub Pages 배포
1. `ackdark23358.github.io` 저장소 main 브랜치로 푸시
2. GitHub Pages가 루트 `index.html` 자동 배포
3. 대시보드 접근: `https://ackdark23358.github.io/study_note_record_organization/dashboard/`
4. 프로젝트 아카이브: `https://ackdark23358.github.io/portfolio_achieve/`

**히어로 이미지 경로:** 대시보드는 `/study_note_record_organization/data/image/`의 이미지를 예상합니다 (742개 파일). `dashboard/js/hero-images.js`의 목록.

## 자주 묻는 문제

**문제:** 로컬에서 대시보드 히어로 이미지가 로드되지 않음
- **해결:** 직접 파일 열기 대신 Live Server 또는 `python -m http.server 8000` 사용

**문제:** `build_output.py`가 "학습 그룹 수가 맞지 않습니다" 오류 표시
- **해결:** 카탈로그를 위해 `output/study-audit.txt` 확인. 의도한 경우 `EXPECTED_STUDY_GROUPS` 업데이트

**문제:** PDF 빌드 "Chrome/Edge를 찾을 수 없음" 실패
- **해결:** Edge 또는 Chrome이 표준 Windows 경로에 설치되어 있는지 확인하거나 커스텀 경로의 환경 변수 설정

**문제:** 학습 아카이브가 마스크된 콘텐츠 표시 (`[python-docx not installed]`)
- **해결:** docx/PDF 추출을 위해 `pip install python-docx PyMuPDF` 설치

**문제:** 반응형 메뉴가 768px에서 깨짐
- **해결:** 미디어 쿼리는 `css/site-header.css`에서, 햄버거 토글 로직은 `js/main.js`에서 확인
