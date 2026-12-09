# 코탐록 이력서 & 자기소개 포트폴리오

**IT 기술 전반 분야** (웹, 모바일, AI, 데이터, 콘텐츠 제작 등) 취업 준비를 위해 제작한 정적 포트폴리오 사이트입니다. 자기소개서, 프로필, 온라인 명함, 이력서, 학습·과제 기록 아카이브를 각각 분리해 관리하며, GitHub Pages 같은 정적 호스팅 환경에 배포할 수 있도록 구성했습니다.

Claude Code(Cursor AI)의 바이브 코딩(Ask/Plan/Agent) 방법론으로 제작되었으며, 엔지니어링 문서화(기술명세, 코드북, 소스 번들)를 완비한 **포트폴리오 북 생태계**를 갖추고 있습니다.

## 프로젝트 소개

이 프로젝트는 **IT 기술 전반 분야**의 학습 과정과 역량을 웹 페이지 형태로 정리한 개인 포트폴리오입니다. 단순한 정보 나열을 넘어, 실제 동작하는 웹 기술과 체계적인 엔지니어링 산출물을 결합하여 실무 적응력을 증명합니다.

### 🌐 웹 서비스 (6대 정적 웹 페이지)
- 자기소개서 내용을 기반으로 한 메인 랜딩 페이지
- 프로필과 관심 분야를 정리한 자기소개 페이지
- 스크롤 애니메이션이 있는 3D 온라인 명함
- 간단한 문서형 이력서 페이지
- 학습·과제 노트 요약 아카이브(학습록 대시보드 - 62개 항목)
- 카드로 보는 프로젝트 아카이브(PROJ_01~PROJ_21)

### 📚 엔지니어링 문서 생태계 (docs/ 폴더)
- **포트폴리오 북** (`portfolio-book.pdf`) — Claude Code(Cursor AI) 바이브 코딩 방법론 및 프로젝트 전체 아카이브
- **기술명세서** (`technical-specs.pdf`) — 요구사항, DFD, 화면 흐름, 프로세스 명세
- **코드북** (`codebook.pdf`) — 화면 및 빌드 스크립트의 파일별 코드 해설
- **코드 레퍼런스** (`code-reference.pdf`) — 함수/클래스 명세 및 유사코드
- **소스 번들** (`source-bundle.pdf`) — 주석이 붙은 전체 소스 코드

### 🎨 UI/UX 기능
- 라이트/다크 테마 전환과 반응형 내비게이션
- 접근성(ARIA, 스킵 링크, 키보드 탐색) 고려
- 무단 복사/크롤링 방지 보안 레이어

## 페이지 구성

| 페이지 | 경로 | 설명 |
| --- | --- | --- |
| 메인 자기소개서 | `index.html` | 지원 동기, 성장 과정, 보유 역량, 강점, 참고 정보를 담은 메인 페이지 |
| 자기소개 / 프로필 | `cover_letter/profile.html` | 프로필, 관심 분야, 학습 경험, 지원 동기 등을 정리한 페이지 |
| 온라인 명함 | `online_business_card/business-card.html` | 스크롤에 따라 명함이 회전하고 확대되는 인터랙티브 페이지 |
| 이력서 | `cv/resume.html` | 경력, 학력, 자격증을 간단히 정리한 문서형 이력서 |
| 학습·과제 기록 | `study_note_record_organization/dashboard/index.html` | 독서·강의·과제 요약 검색 및 원본 텍스트 열람 |
| 프로젝트 아카이브 | `portfolio_achieve/index.html` | 카드로 보는 프로젝트 기록, 사용 도구, 실행 환경, 핵심 기능 |

## 주요 기능

### 💻 기술 아키텍처
- **무의존성 정적 웹**: HTML5, CSS3, JavaScript만 사용해 별도 빌드 과정 없이 실행할 수 있습니다.
- **GitHub Pages 최적화**: 프레임워크 의존성 없이 모든 브라우저에서 즉시 작동하며, GitHub Pages로 배포됩니다.
- **모듈화 설계**: 디렉터리별로 HTML, CSS, JavaScript가 명확히 분리되어 개별 페이지 수정이 독립적입니다.

### 🎯 포트폴리오 기능
- **공통 헤더 내비게이션**: 주요 페이지를 상단 메뉴로 이동할 수 있습니다.
- **테마 전환**: 라이트/다크 테마를 전환하고 `localStorage`에 선택값을 저장합니다.
- **반응형 메뉴**: 768px 이하에서는 햄버거 메뉴로 탐색합니다. **자료** 드롭다운(프로젝트 아카이브 포함)이 길어질 때 패널 안에서 스크롤됩니다.
- **온라인 명함 애니메이션**: CSS 3D 트랜스폼을 활용해 스크롤 위치에 따라 3D 명함이 회전하고 확대됩니다.
- **펼친 사이트맵**: 각 페이지 하단에 6대 공개 페이지와 섹션 링크를 펼쳐 둡니다.

### 🔍 검색 & 아카이브
- **학습·과제 대시보드**: 학점은행제(멀티미디어학) 과제 18건 및 기술 도서·강의 독서 노트 44건 등 총 62건을 실시간 검색 및 열람할 수 있습니다.
- **프로젝트 아카이브**: 21개 프로젝트를 카드로 모듈화해 도구, 환경, 기능을 직관적으로 탐색합니다.
- **히어로 갤러리**: 학습 대시보드에 742개의 히어로 이미지를 클릭 또는 자동 전환으로 탐색할 수 있습니다.

### 🔒 보안 & 거버넌스
- **복사·크롤링 방지**: `js/protect-resources.js`가 복사·잘라내기·우클릭을 막고, 허용하지 않은 주소나 iframe에서는 안내 문장을 보여 줍니다.
- **개인정보 마스킹**: 학점은행제 학번, 교수명 등을 자동 가림 처리합니다.
- **검색 엔진 최적화 & AI 봇 차단**: 메인 자기소개서는 검색에 남기고, 자료 페이지는 `robots.txt`와 `tdmrep.json`으로 범위를 조절합니다.

### 📚 엔지니어링 문서 체계
- **포트폴리오 북** (`portfolio-book.pdf`): Claude Code(Cursor AI) 바이브 코딩(Ask/Plan/Agent 모드) 방법론, 웹 아키텍처, 보안·SEO 거버넌스를 집약한 단행본
- **기술명세서** (`technical-specs.pdf`): 요구사항, 유스케이스, 자료흐름도, 화면 흐름, 프로세스 명세, 상태 전이 다이어그램
- **코드북** (`codebook.pdf`): 화면 및 빌드 스크립트의 파일별 코드 해설
- **코드 레퍼런스** (`code-reference.pdf`): 함수/클래스 명세 및 유사코드
- **소스 번들** (`source-bundle.pdf`): 주석이 붙은 전체 소스 코드 아카이브
- **자동화 빌드**: Python 스크립트로 Markdown 챕터 → HTML → 헤드리스 브라우저 → PDF 변환

## 기술 스택

### 프론트엔드 (웹사이트)
- **마크업**: HTML5 (시맨틱 태그, ARIA 접근성)
- **스타일**: CSS3 (3D 트랜스폼, 플렉스박스, 반응형 레이아웃)
- **상호작용**: Vanilla JavaScript (이벤트 처리, 클라이언트 검색, 테마 토글)
- **배포**: GitHub Pages (정적 호스팅)

### 백엔드 & 문서화
- **빌드 자동화**: Python 3
  - `build_output.py` — 학습 노트 추출 및 카탈로그 생성
  - `build_static_site.py` — 학습 대시보드 생성
  - `build_portfolio_book.py` — PDF 단행본 생성
  - `build_codebook.py`, `build_code_reference.py` 등
- **다이어그램**: Mermaid (상태 전이, 흐름도 등)
- **마크다운 처리**: Markdown-it, Pandoc 기반

### 개발 도구
- **플랫폼**: Claude Code(Cursor AI) (바이브 코딩 에코시스템)
  - Ask 모드: 사전 검토 및 의사결정
  - Plan 모드: 실행 청사진 수립
  - Agent 모드: 멀티파일 편집 및 검증
- **버전 관리**: Git, GitHub
- **로컬 개발**: Python HTTP 서버, Live Server 확장

## 참고 자료

이 프로젝트는 아래 자료를 수강하거나 참고하며 제작했습니다.

### Claude Code(Cursor AI) & 바이브 코딩
- 박현규 『바로 배워 바로 쓰는 바로바로 바이브 코딩 with 커서 AI』 (골든래빗)
- 박현규 『요즘 바이브 코딩 커서 AI 30가지 프로그램만들기』 (골든래빗)
- Claude Code(Cursor AI) 플랫폼 및 바이브 코딩 방법론

### 웹 기술
- 유데미 「취준생을 위한 이력서 만들기 HTML + CSS + JavaScript」 강의
- Do it! HTML + CSS + 자바스크립트 웹 표준의 정석

### 개발 & 협업
- Do it 5일만에 끝내는 깃&깃허브 입문
- 콜로소 바이브 코딩 (Claude Code·Cursor AI·웹 배포)

### IT 기술 전반
- Do it! Node.js 프로그래밍 입문
- Do it! 모던 자바스크립트 프로그래밍의 정석
- Do it android kotlin
- 그 외 44건의 기술 도서·강의 (학습 아카이브 대시보드 참고)

## 폴더 구조

```text
.
├── index.html
├── robots.txt
├── .well-known/
│   └── tdmrep.json
├── 자기소개서.md
├── css/
│   ├── styles.css
│   └── site-header.css
├── js/
│   ├── main.js
│   └── protect-resources.js
├── cover_letter/
│   ├── profile.html
│   ├── css/
│   │   └── styles.css
│   ├── js/
│   │   └── script.js
│   └── 자기소개서.txt
├── online_business_card/
│   ├── business-card.html
│   ├── cover_letter_draft.md
│   ├── css/
│   │   └── style.css
│   └── js/
│       └── script.js
├── cv/
│   ├── resume.html
│   ├── css/
│   ├── js/
│   └── img/
├── data/                       # 원본 자료 (화면이 직접 읽지 않는 보관)
│   ├── data_study_note_record_organization/
│   └── data_portfolio_achieve/
├── docs/
│   ├── portfolio-book.pdf      # 포트폴리오 북 (프로젝트 전반·바이브 코딩·기술문서 집약 단행본)
│   ├── code-reference.pdf      # 함수·클래스 설명과 유사코드
│   ├── codebook.pdf            # 소스를 파일 순서대로 읽은 설명
│   ├── source-bundle.pdf       # 주석이 붙은 소스 본문
│   ├── technical-specs.pdf     # 요구사항부터 시험 명세까지
│   ├── build_portfolio_book.py
│   ├── build_code_reference.py
│   ├── build_codebook.py
│   ├── build_source_bundle.py
│   ├── build_specs.py
│   ├── portfolio-book/         # 포트폴리오 북 챕터 원본
│   ├── codebook/               # 코드북 원본 (리소스 보호 챕터 포함)
│   └── specs/                  # 기술명세 원본과 차트 이미지
├── portfolio_achieve/          # 프로젝트 아카이브 (PROJ_01~PROJ_21 메타 카드)
│   ├── index.html
│   ├── css/
│   ├── js/
│   └── img/
└── study_note_record_organization/
    ├── dashboard/          # 학습록 정적 사이트 (배포 대상)
    │   ├── index.html
    │   ├── css/
    │   └── js/
    │       ├── data.js
    │       ├── sources/    # 원본 텍스트 청크 (지연 로딩)
    │       └── ...
    ├── data/image/         # 대시보드가 읽는 히어로 갤러리 (742장)
    └── scripts/            # 로컬 빌드용 (선택)
```

## 기술 문서

포트폴리오 북, 코드 설명, 코드북, 소스 모음, 기술명세는 `docs/`에 있습니다. 화면 코드와 빌드 스크립트에는 함수·클래스 주석이 있고, 그 주석을 모아 PDF로 만듭니다. 소스 모음은 그 주석이 붙어 있는 코드 본문입니다. `data/` 안의 과제 프로그램 코드는 이 문서들에서 빼 두었습니다. 학습 원본은 `data/data_study_note_record_organization/`, 아카이브 원본은 `data/data_portfolio_achieve/`에 있습니다.

| 문서 | 경로 | 내용 |
| --- | --- | --- |
| 포트폴리오 북 | `docs/portfolio-book.pdf` | Claude Code(Cursor AI) 바이브 코딩(Ask/Plan/Agent), 기본 기술문서 체계, 웹 아키텍처, 보안·SEO 거버넌스, 59개 학습 아카이브를 집약한 포트폴리오 단행본 |
| 코드 설명 | `docs/code-reference.pdf` | 함수·클래스 설명, 인자, 반환, 유사코드 |
| 코드북 | `docs/codebook.pdf` | 화면과 빌드 소스를 파일 순서대로 읽은 설명 |
| 소스 모음 | `docs/source-bundle.pdf` | 주석이 붙은 소스를 파일 순서대로 이어 둔 본문 |
| 기술명세 | `docs/technical-specs.pdf` | 요구사항, 유스케이스, 자료 흐름도, 자료 사전, 화면 흐름, 프로세스 명세, 상태 전이, 구조도, 시험 명세 |

기술명세와 포트폴리오 북의 차트는 그림으로 들어갑니다. 유스케이스의 행위자는 사람 그림이고, 자료 흐름도의 작성자·방문자는 외부 실체 상자입니다. 같은 내용의 마크다운과 HTML도 `docs/`에 있습니다.

문서를 다시 만들 때:

```powershell
python docs/build_portfolio_book.py
python docs/build_code_reference.py
python docs/build_codebook.py
python docs/build_source_bundle.py
python docs/build_specs.py
```

명세 차트는 Edge 또는 Chrome으로 그립니다. 차트 문장이 바뀌면 그 그림을 새로 만들기 위해 인터넷 연결이 필요합니다.

## 로컬에서 확인하기

별도 설치 과정은 필요하지 않습니다.

1. 저장소를 내려받습니다.
2. `index.html`을 브라우저로 엽니다.
3. 상단 메뉴에서 자기소개, 온라인 명함, 이력서, 학습록 페이지로 이동합니다.

학습록 대시보드는 프로젝트 루트에서 로컬 서버를 띄운 뒤 `/study_note_record_organization/dashboard/`로 접속하는 것이 좋습니다(히어로 이미지 경로).

VS Code나 Cursor를 사용한다면 Live Server 같은 확장 프로그램으로 실행하면 페이지 이동과 리소스 확인이 더 편합니다.

## GitHub Pages 배포

GitHub 저장소에 업로드한 뒤 Pages 설정에서 배포할 수 있습니다.

1. GitHub 저장소를 생성합니다.
2. 프로젝트 파일을 저장소에 업로드합니다.
3. GitHub 저장소의 `Settings > Pages`로 이동합니다.
4. 배포 브랜치와 루트 폴더를 선택합니다.
5. 배포 URL에서 `index.html` 기준으로 사이트가 열리는지 확인합니다.
6. 학습록: `https://<username>.github.io/study_note_record_organization/dashboard/index.html`
7. 프로젝트 아카이브: `https://<username>.github.io/portfolio_achieve/index.html`

학습록 데이터 갱신 시:

```powershell
cd study_note_record_organization
python scripts/build_output.py
python scripts/build_static_site.py
```

- 원본 노트·과제는 `data/data_study_note_record_organization/`에 두며, 대량 추가분은 `2026-10-18_add_data/`처럼 날짜 폴더로 구분할 수 있습니다. 요약 빌드는 이 폴더를 읽습니다. 대시보드 히어로만 `study_note_record_organization/data/image/`를 읽습니다.
- **2026-10-18 반영**: SSamz 안드로이드(6~21강), 페스트캠퍼스 디자인툴(포토샵 1~4장), 유데미 코틀린·HTML 이력서, 에듀펜 수강 메타 등을 빌드에 반영했습니다. 같은 과목이 이미 있으면 내용만 보강하고 중복 카드는 만들지 않습니다.
- 빌드 검증: 학습 **44그룹** + 과제 **18건** = 카탈로그 **62건** (`build_output.py`의 `EXPECTED_STUDY_GROUPS = 44`).

## 개인정보 공개 주의

GitHub Pages는 공개 웹사이트로 배포될 수 있으므로, 업로드 전 개인정보를 꼭 확인해야 합니다.

- 실명, 얼굴 사진, 나이, 성별, 정확한 학교명은 공개 범위를 신중히 결정합니다.
- 이력서 제출용 정보와 공개 포트폴리오용 정보는 분리하는 것을 권장합니다.
- 블로그 링크를 공개할 경우 블로그에 포함된 개인정보도 함께 점검합니다.
- 공개가 부담되는 내용은 `대학 졸업`, `학점은행제 도전 중`처럼 일반화해 표현합니다.

## 수정 가이드

- 메인 자기소개 문구: `index.html`
- 프로필 페이지 내용: `cover_letter/profile.html`
- 온라인 명함 문구와 애니메이션: `online_business_card/business-card.html`, `online_business_card/js/script.js`
- 이력서 내용: `cv/resume.html`
- 학습록 아카이브: `study_note_record_organization/dashboard/`, 빌드 스크립트 `study_note_record_organization/scripts/`
- 포트폴리오 북: `docs/portfolio-book/`을 고친 뒤 `python docs/build_portfolio_book.py`
- 코드 설명: 함수·클래스 주석을 고친 뒤 `python docs/build_code_reference.py`
- 코드북: `docs/codebook/`을 고친 뒤 `python docs/build_codebook.py`
- 소스 모음: `python docs/build_source_bundle.py`
- 기술명세: `docs/specs/`를 고친 뒤 `python docs/build_specs.py`
- 공통 헤더 스타일: `css/site-header.css`
- 메인 페이지 스타일: `css/styles.css`
- 복사·접근 안내: `js/protect-resources.js`
- 검색·수집 범위: `robots.txt`, `.well-known/tdmrep.json`

## 제작 정보

- **발행일**: 2026년 5월 25일
- **최종 개정일**: 2026년 12월 10일 (IT 기술 전반 분야 포지셔닝 업데이트)
- **개발 도구**: Claude Code (Cursor AI 바이브 코딩 Ask/Plan/Agent 모드)
- **구성**: HTML5, CSS3, JavaScript 기반 정적 페이지

Claude Code 플랫폼의 Cursor AI 바이브 코딩 방법론(Ask/Plan/Agent 모드)을 활용해 개발했습니다.

자료를 제외한 문장이나 문구는 나의 생각을 프롬프트에 요청하여 생성한 문장이나 문구입니다. 학습록의 독서·강의·과제 원문과 요약은 자료로 두고, 이 문장의 대상에서 빼 둡니다. 같은 문장을 공개 페이지 하단의 제작 문구 다음에 둡니다.

저작권 표기는 `© 2026 김신욱(깃허브 ackdark23358). All rights reserved.`입니다.

## 공개 페이지에 반영한 사항

- 하단에 저작권 표기와, 페이지·섹션이 모두 펼쳐진 사이트맵을 두었습니다.
- 제작 문구 다음에 문장 생성 표시를 두었습니다. 학습·과제 자료는 그 표시에서 제외합니다.
- 학점은행제 전공을 '멀티미디어학'으로 정정하여 자기소개서, 프로필, 이력서, 포트폴리오 북 및 기술문서 전반에 일원화 반영했습니다.
- 복사, 잘라내기, 우클릭을 시도하면 `자료에 대해서 퍼가는 것을 방지하였습니다.`를 보여 줍니다. 페이지 스크롤은 그대로 둡니다.
- `robots.txt`는 자기소개, 명함, 이력서, 학습록, `docs/` 경로를 일반 검색에서 제외합니다. 메인 자기소개서는 검색에 남기고, 검색엔진 보관 복사본은 `noarchive`로 만들지 않습니다. 대표 주소는 `https://ackdark23358.github.io/`입니다.
- GPTBot, Google-Extended, ClaudeBot, PerplexityBot 등 학습·생성형 검색 로봇은 사이트 전체를 거절합니다. 페이지의 `tdm-reservation`과 `.well-known/tdmrep.json`도 텍스트·데이터 마이닝 거절을 표시합니다.
- 허용 주소는 `ackdark23358.github.io`, `localhost`, `127.0.0.1`입니다. 다른 주소로 옮기거나 iframe에 끼우면 본문 대신 안내가 나옵니다. 학습록은 허용되지 않은 주소에서 목록과 원문 요청을 그리지 않습니다.
- Cursor AI 바이브 코딩(Ask, Plan, Agent 모드) 개발 방법론 및 엔지니어링 아카이브를 집약한 단행본 `portfolio-book.pdf`를 포함해 5종의 PDF 기술문서를 완비하고 자동 빌드 파이프라인을 구축했습니다.
- 학습 아카이브 **59건(학습 41·과제 18)** 건수와 공개 페이지 표기(**패스트캠퍼스·유데미** 등)를 README·기술명세·포트폴리오 북에 맞춰 두었습니다. 학습록 카드 요약은 구어체, 포트폴리오 북 본문은 채용용 **지원자** 3인칭 톤을 유지합니다.
- 모바일 햄버거 메뉴에서 **자료 → 프로젝트 아카이브**가 잘리던 문제를 고쳤습니다. CSS 쿼리 `?v=nav-mobile-scroll`로 캐시를 갱신합니다.
- Cursor 바이브 코딩 완성 프로젝트 **신문 감상 기록**(`news_reading_note_proj`, PROJ_16)·**하루일과**(`milestone_schdule`, PROJ_17)를 **프로젝트 아카이브** 카드로 추가했습니다. 같은 주제는 **학습록 대시보드에는 넣지 않고** 아카이브에서만 다룹니다.
- 에듀펜 자바 과정을 다시 구현한 **사원관리 프로그램**(PROJ_18)·**자바 채팅**(PROJ_19)을 프로젝트 아카이브 카드로 추가했습니다. 화면은 2026년 11월 2일 로컬 실행 캡처입니다.
- 박현규 『바로 배워 바로 쓰는 바로바로 바이브 코딩 with 커서 AI』 노트와 실습 화면은 PROJ_20, 『요즘 바이브 코딩 커서 AI 30가지 프로그램 만들기』 노트는 PROJ_21로 프로젝트 아카이브에 두었습니다.
- SSamz 안드로이드(PROJ_13) 카드 사진은 `portfolio_achieve/img/proj-13-projects.png`입니다. 백업 폴더에 있는 미니프로젝트 이름 여덟 개(카카오 로그인, 할 일, 배터리, mp3, 카메라, 뉴스, 구글 지도, Firebase)를 적었습니다. 이름에 미완이 있고 파일이 없는 mp3·할 일 개선은 넣지 않았습니다.
- 프로젝트 아카이브 상단은 21개 이름을 `프로젝트 - 이름`으로 쉼표에 이어 한 문장으로 보여 줍니다. 그 문장이 화면에 있는 동안 오른쪽에 `아래로 스크롤 하세요.`가 세로로 움직이고, 문장이 화면 밖으로 나가면 사라집니다.
- 학습록 히어로 갤러리 `study_note_record_organization/data/image`에 이미지를 587장 추가해 618장입니다. 추가분은 `data/data_study_note_record_organization/image`에 모은 뒤 갤러리 폴더로 반영했고, `dashboard/js/hero-images.js` 목록도 그 장수에 맞췄습니다.
- 같은 폴더에 사진을 153장 더 넣어 히어로 갤러리는 771장이었다가, 빠진 파일을 빼고 지금 742장입니다. 화면이 읽는 경로는 `study_note_record_organization/data/image`이고, 목록은 `dashboard/js/hero-images.js`입니다. 히어로를 클릭하면 진행 중인 페이드를 끊고 다음 사진으로 바로 바뀝니다. 자동 전환의 페이드는 그대로입니다.
- 프로젝트 아카이브 카드 머리글은 `PROJ_01`처럼 번호만 보여 줍니다. 작업 일자와 본문·푸터의 확인 날짜는 빼 두었습니다.
- 학습 원본과 프로젝트 아카이브 원본은 저장소 루트 `data/data_study_note_record_organization/`, `data/data_portfolio_achieve/`로 두었습니다. 예전에 `study_note_record_organization/data/`와 `portfolio_achieve/data/`에 있던 파일입니다. 히어로 갤러리 사본은 `study_note_record_organization/data/image/`에 남습니다.
- 히어로 사진 두 장의 파일 이름이 리눅스 파일명 한도를 넘겨 GitHub Pages 배포가 체크아웃에서 멈췄습니다. `27.팀원-첫-브렌치-커밋-푸쉬.png`, `20.소스제어-새-브렌치.png`로 줄였습니다.
- 학습록은 **59건(학습 41·과제 18)**을 유지합니다. 바이브 코딩 완성품은 PROJ_16·17로만 기록합니다.
- 『한국 2027 트렌드 : 초개인화 시대의 서막』(이혜정, 북크크) 감상 노트를 학습록에 추가해 **60건(학습 42·과제 18)**이 되었습니다.
- 박현규 『바로바로 바이브 코딩 with 커서 AI』(골든래빗) 독서 노트를 학습록에 추가해 **61건(학습 43·과제 18)**이 되었습니다.
- 김난도 『트렌드 코리아 2027』(미래의창) 감상 노트를 학습록에 추가해 **62건(학습 44·과제 18)**이 되었습니다.
- 독서 노트는 이름 저자의 『제목』 - 출판사를 읽고 남긴 문장으로 적습니다. 강의 노트는 강사가와 수강한 사실을 적습니다. 학습록 카드 배지는 **독서, 강의, 자격, 도구**만 씁니다. 과학동아는 독서이고, 온라인 강의와 SSamz 안드로이드는 강의입니다. 자격·도구는 그 분류의 노트가 있을 때 붙습니다.
- 학습록 푸터에서 `python scripts/build_static_site.py` 표시를 뺐습니다. 하단은 기록 수, 정적 HTML/CSS/JavaScript, 코탐록 메인 링크만 둡니다.
- 자기소개서 첨부·참고 아래의 「문단 순서와 강조점을 조정해 사용하시기 바랍니다」 안내 문구를 뺐습니다.

GitHub Pages는 서버 비밀번호를 두지 못합니다. 공개 저장소의 파일 주소와 저장소 복제는 페이지 스크립트와 별개로 열립니다.
