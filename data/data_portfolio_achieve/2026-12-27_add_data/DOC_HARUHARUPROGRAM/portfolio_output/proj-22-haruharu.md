# PROJ_22 하루하루 통합 사이트: 아카이브 추가용 참고 자료

- 추가할 곳: `portfolio_achieve/index.html` (현재 마지막 카드는 PROJ_21)
- 대표 이미지: `img/proj-22-haruharu-hub.png` (1440×1056, 2026-12-27 운영 사이트 첫 화면, 라이트 테마)
- 작성 근거: 저장소의 README·PRD·DESIGN·EXECUTION_PLAN, Git 기록, 운영 사이트 공개 화면

## 카드 내용

| 항목 | 내용 |
| --- | --- |
| 번호 | PROJ_22 |
| 제목 | 하루하루 통합 사이트 |
| 이미지 alt | 하루하루 통합 사이트 첫 화면. 하루계획, 신문감상, 스터디 블로그 요약 카드 |

**프로젝트 소개**
따로 만든 하루일과, 신문 감상, 스터디 블로그, 학습일정 네 프로젝트를 Claude Code로 하나의 PHP·MySQL 사이트로 합친 기록입니다. 겹치던 하루일과와 학습일정은 하루계획으로 묶어 세 섹션이 되었습니다.

**간단 설명**
첫 화면에서 섹션별 요약을 보고 하루계획, 신문감상, 스터디 블로그로 이어집니다. 공개 화면은 보기 전용이고, 글과 일정의 등록·수정·삭제는 관리자 페이지 한곳에서 합니다. Node.js·MongoDB로 만든 블로그와 Flask·SQLite로 만든 학습일정도 PHP와 MySQL로 다시 만들었습니다.

**사용 도구**
Claude Code, PHP, MySQL, HTML, CSS, JavaScript, Git, GitHub Actions

**실행 환경**
닷홈 웹호스팅(PHP 8.4, MySQL 8.0)에서 운영 중입니다. 주소는 https://fifo23.dothome.co.kr/ 입니다. 빌드 없이 `public/` 폴더를 FTP로 올립니다. 로컬에서는 PHP 내장 서버와 MariaDB로 확인합니다.

**핵심 기능**
오늘 체크리스트와 달성 달력, 주간 계획표, 마일스톤 칸반, 신문 감상 아카이브와 책 보기, 마크다운 블로그, 통합 관리자, 라이트·다크 테마

## 붙여 넣을 HTML

`index.html`의 `다음 프로젝트 카드는 이 주석 아래에…` 주석 바로 아래에 넣습니다.

```html
            <article class="project-card">
              <figure class="project-card__media">
                <img
                  src="img/proj-22-haruharu-hub.png"
                  alt="하루하루 통합 사이트 첫 화면. 하루계획, 신문감상, 스터디 블로그 요약 카드"
                />
              </figure>
              <div class="project-card__body">
                <p class="project-card__index">PROJ_22</p>
                <h3 class="project-card__title">하루하루 통합 사이트</h3>
                <div>
                  <p class="field-label">프로젝트 소개</p>
                  <p class="field-body">
                    따로 만든 하루일과, 신문 감상, 스터디 블로그, 학습일정 네 프로젝트를 Claude Code로 하나의
                    PHP·MySQL 사이트로 합친 기록입니다. 겹치던 하루일과와 학습일정은 하루계획으로 묶어 세 섹션이
                    되었습니다.
                  </p>
                </div>
                <div>
                  <p class="field-label">간단 설명</p>
                  <p class="field-body">
                    첫 화면에서 섹션별 요약을 보고 하루계획, 신문감상, 스터디 블로그로 이어집니다. 공개 화면은 보기
                    전용이고, 글과 일정의 등록·수정·삭제는 관리자 페이지 한곳에서 합니다. Node.js·MongoDB로 만든
                    블로그와 Flask·SQLite로 만든 학습일정도 PHP와 MySQL로 다시 만들었습니다.
                  </p>
                </div>
                <div>
                  <p class="field-label">사용 도구</p>
                  <ul class="pill-list">
                    <li>Claude Code</li>
                    <li>PHP</li>
                    <li>MySQL</li>
                    <li>HTML</li>
                    <li>CSS</li>
                    <li>JavaScript</li>
                    <li>Git</li>
                    <li>GitHub Actions</li>
                  </ul>
                </div>
                <div>
                  <p class="field-label">실행 환경</p>
                  <p class="field-body">
                    닷홈 웹호스팅(PHP 8.4, MySQL 8.0)에서 운영 중입니다. 주소는
                    <a href="https://fifo23.dothome.co.kr/" target="_blank" rel="noopener noreferrer">fifo23.dothome.co.kr</a>입니다.
                    빌드 없이 <span class="path">public/</span> 폴더를 FTP로 올립니다. 로컬에서는 PHP 내장 서버와
                    MariaDB로 확인합니다.
                  </p>
                </div>
                <div>
                  <p class="field-label">핵심 기능</p>
                  <p class="field-body">
                    오늘 체크리스트와 달성 달력, 주간 계획표, 마일스톤 칸반, 신문 감상 아카이브와 책 보기, 마크다운
                    블로그, 통합 관리자, 라이트·다크 테마
                  </p>
                </div>
              </div>
            </article>
```

상단 `hero__lead`의 프로젝트 이름 목록 끝에도 추가합니다.

```text
, 프로젝트 - 하루하루 통합 사이트
```

## 더 자세히 쓸 때 참고할 내용

### 원본과 통합 결과

| 원본 | 원래 기술 | 통합 후 | 기존 카드 |
| --- | --- | --- | --- |
| 하루일과 | HTML·JS, PHP API, MySQL | 하루계획 `/planner/` | PROJ_17 |
| 학습일정 | Flask, SQLAlchemy, SQLite | 하루계획 `/planner/` | 없음 |
| 신문 감상 기록 | PHP, MySQL | 신문감상 `/news/` | PROJ_16 |
| 하루하루 스터디 | Node.js, Express, EJS, MongoDB | 스터디 블로그 `/blog/` | PROJ_07 |

PROJ_07의 제목이 "하루하루 스터디"라서, 이 카드는 "하루하루 통합 사이트"로 구분했습니다.

### 섹션별 기능
- **하루계획**: 요일별 반복 일정이 그날의 체크리스트가 됩니다. 진행률과 월간 달성 달력을 보여 주고, 큰 목표는 할 일·진행 중·보류·완료 4열 칸반으로 관리합니다.
- **신문감상**: 월별 목록, 테마 필터, 검색, 노트를 한 장씩 넘기는 책 보기가 있습니다.
- **스터디 블로그**: 마크다운 글, 카테고리, 검색, 이미지 업로드, 임시 저장을 지원합니다.
- **관리자**: 로그인과 콘텐츠 관리를 `/admin/`으로 모았고, 첫 로그인 때만 이메일 인증을 합니다.

### 만든 방식
- Magic UI 스타일을 React·Tailwind 없이 순수 CSS와 JavaScript로 옮겨 세 섹션에 함께 썼습니다.
- PRD를 먼저 쓰고 Claude Code 서브에이전트에게 섹션별 작업을 나누어 맡겼습니다.
- Git 워크트리, GitHub 이슈와 PR로 작업을 관리하고, PHP나 셸 스크립트를 바꾼 PR은 GitHub Actions로 문법을 검사합니다.
- 보안: prepared statement, 출력 이스케이프, CSRF 검사, 로그인 실패 제한, 설정 파일과 내부 폴더의 웹 접근 차단.
- 기간: PRD 작성일은 2026-12-22, Git 기록은 2026-12-23부터 2026-12-27까지입니다.

### 올리기 전 확인
- 화면의 숫자(감상 102편, 블로그 글 3편 등)는 캡처한 날의 값이라 카드 문장에는 넣지 않았습니다.
- 운영 사이트의 신문감상과 블로그에 `test`라는 글이 하나씩 공개되어 있습니다. 이미지는 그 줄이 나오기 전까지만 담았습니다. 카드에서 주소를 연결하면 방문자에게 보이므로 먼저 정리하는 것이 좋습니다.
- GitHub 저장소 `haruhaur_program`은 비공개라 카드에 링크를 넣지 않았습니다.
- 비밀번호, DB·FTP 정보, 관리자 이메일은 이 문서와 이미지에 없습니다.
