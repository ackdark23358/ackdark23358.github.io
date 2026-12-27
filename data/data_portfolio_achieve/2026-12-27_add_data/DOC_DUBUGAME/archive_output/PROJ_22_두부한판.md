# PROJ_22 두부 한판

[프로젝트 아카이브](https://ackdark23358.github.io/portfolio_achieve/index.html)에 카드를 추가할 때 참고하는 문서입니다. 현재 마지막 카드가 PROJ_21이어서 번호를 22로 잡았습니다.

![두부 한판 경기 화면](proj-22-play.png)

## 카드 내용

| 항목 | 내용 |
|---|---|
| 번호 | PROJ_22 |
| 제목 | 두부 한판 |
| 이미지 | `img/proj-22-play.png` (1280×720) |
| 대체 텍스트 | 두부 한판 경기 화면. 밤 옥상 야시장에서 두부와 만두가 네트를 사이에 두고 귤로 배구하는 모습 |

### 프로젝트 소개
두부 "모두부"가 되어 AI 만두 "왕교자"와 귤로 겨루는 1인용 배구 게임입니다. 1:1 아케이드 배구라는 장르만 가져오고 이름, 캐릭터, 그림, 소리는 새로 만들었으며, Claude Code로 제작했습니다.

### 간단 설명
난이도 세 가지와 바람, 미끄러운 바닥, 느린 공이 있는 경기장 세 곳에서 11점을 먼저 내면 이깁니다. 그림과 소리는 파일 없이 코드로 만들고, 경기 결과는 서버가 검증하고 점수를 다시 계산해 랭킹에 저장합니다.

### 사용 도구
HTML5 Canvas, CSS, JavaScript, Web Audio, PHP, MySQL, Node.js, Claude Code

### 실행 환경
로컬 `start.bat` · 포트 8000. PHP와 MySQL이 필요하고 닷홈(PHP 8.4, MySQL 8.0) 배포를 기준으로 만들었습니다. 관리자로 로그인해야 플레이할 수 있어 공개 주소는 넣지 않았습니다.

### 핵심 기능
AI 대전, 난이도 3단계, 경기장 3곳, 김 게이지 강스매시, 닉네임 랭킹, 휴대폰 터치 조작, 관리자 로그인

## 붙여 넣을 HTML

1. `proj-22-play.png`를 아카이브의 `img` 폴더에 넣습니다.
2. 아래 카드를 `index.html`의 PROJ_21 카드 뒤, "다음 프로젝트 카드는…" 주석 부근에 넣습니다. 주석 안쪽에 넣으면 보이지 않습니다.
3. 상단 소개 문단(`hero__lead`)의 목록 끝에 `, 프로젝트 - 두부 한판`을 덧붙입니다.

```html
            <article class="project-card">
              <figure class="project-card__media">
                <img
                  src="img/proj-22-play.png"
                  alt="두부 한판 경기 화면. 밤 옥상 야시장에서 두부와 만두가 네트를 사이에 두고 귤로 배구하는 모습"
                />
              </figure>
              <div class="project-card__body">
                <p class="project-card__index">PROJ_22</p>
                <h3 class="project-card__title">두부 한판</h3>
                <div>
                  <p class="field-label">프로젝트 소개</p>
                  <p class="field-body">
                    두부 "모두부"가 되어 AI 만두 "왕교자"와 귤로 겨루는 1인용 배구 게임입니다. 1:1 아케이드 배구라는
                    장르만 가져오고 이름, 캐릭터, 그림, 소리는 새로 만들었으며, Claude Code로 제작했습니다.
                  </p>
                </div>
                <div>
                  <p class="field-label">간단 설명</p>
                  <p class="field-body">
                    난이도 세 가지와 바람, 미끄러운 바닥, 느린 공이 있는 경기장 세 곳에서 11점을 먼저 내면 이깁니다.
                    그림과 소리는 파일 없이 코드로 만들고, 경기 결과는 서버가 검증하고 점수를 다시 계산해 랭킹에 저장합니다.
                  </p>
                </div>
                <div>
                  <p class="field-label">사용 도구</p>
                  <ul class="pill-list">
                    <li>HTML5 Canvas</li>
                    <li>CSS</li>
                    <li>JavaScript</li>
                    <li>Web Audio</li>
                    <li>PHP</li>
                    <li>MySQL</li>
                    <li>Node.js</li>
                    <li>Claude Code</li>
                  </ul>
                </div>
                <div>
                  <p class="field-label">실행 환경</p>
                  <p class="field-body">
                    로컬 <span class="path">start.bat</span> · 포트 8000. PHP와 MySQL이 필요하고 닷홈(PHP 8.4,
                    MySQL 8.0) 배포를 기준으로 만들었습니다. 관리자로 로그인해야 플레이할 수 있어 공개 주소는 넣지
                    않았습니다.
                  </p>
                </div>
                <div>
                  <p class="field-label">핵심 기능</p>
                  <p class="field-body">
                    AI 대전, 난이도 3단계, 경기장 3곳, 김 게이지 강스매시, 닉네임 랭킹, 휴대폰 터치 조작, 관리자 로그인
                  </p>
                </div>
              </div>
            </article>
```

## 참고 자료

카드에는 넣지 않았지만 설명을 늘리거나 질문에 답할 때 쓸 수 있는 내용입니다.

- **제작 시기**: 2026년 12월 26일에 기획하고 첫 버전을 완성했습니다.
- **기획에서 바뀐 점**: 처음에는 서버 없는 게임이었고, 이후 랭킹, PHP·MySQL, 휴대폰 조작, 관리자 로그인을 더했습니다.
- **게임 엔진**: 규칙과 물리는 1/120초 고정 간격으로 계산합니다. 브라우저 기능과 분리되어 있어 Node.js에서 그대로 테스트합니다.
- **AI**: 공의 경로를 예측해 사람과 같은 형식의 키 입력을 냅니다. 난이도마다 이동 속도(플레이어의 1.1, 1.25, 1.45배), 반응 시간, 정확도, 공격 빈도가 다릅니다.
- **난이도 확인**: AI끼리 30경기씩 붙인 자동 테스트에서 보통이 쉬움에 30승, 어려움이 보통에 28승 했습니다.
- **랭킹**: 서버가 불가능한 점수를 거르고 등록 횟수를 제한합니다. 서버에 닿지 않으면 브라우저에 저장한 랭킹으로 대신합니다.
- **조작**: ← → 이동, ↑ 점프, Z 서브·스매시, X 구르기, P 일시정지.
- **다른 화면**: 원본 저장소의 `screenshots` 폴더에 로그인, 메뉴, 비 오는 골목, 랭킹 화면이 있습니다.
