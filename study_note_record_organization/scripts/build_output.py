# -*- coding: utf-8 -*-
"""학습 노트와 과제 원본에서 텍스트를 뽑고, 카탈로그와 요약 마크다운을 만든다."""
from __future__ import annotations

import json
import os
import re
import textwrap
from urllib.parse import quote
from dataclasses import dataclass, field
from html.parser import HTMLParser
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
DATA = REPO / "data" / "data_study_note_record_organization"
ASSIGN = DATA / "과제분류하기"
OUT = ROOT / "output"
EXTRACTED = OUT / "_extracted"
STUDY_OUT = OUT / "study"
ASSIGN_OUT = OUT / "assignment"

UNIT_RE = re.compile(
    r"(\d+[~\-]?\d*\s*)?(장|일차|강|주차)|서론|프롤로그|부록|코딩면허",
    re.I,
)
NOTE_SUFFIX_RE = re.compile(
    r"\s*(독서\s*노트|독서노트|수강노트|영상노트|독서 노트|감상\s*노트|감상노트)\s*$",
    re.I,
)


class MLStripper(HTMLParser):
    """HTML 태그 사이의 글자만 모아 순수 텍스트로 만드는 파서."""
    def __init__(self):
        """태그 사이에 모을 문자열 목록을 비워 둔다."""
        super().__init__()
        self.parts: list[str] = []

    def handle_data(self, data: str) -> None:
        """파서가 만난 텍스트 조각을 목록에 추가한다."""
        self.parts.append(data)

    def get_text(self) -> str:
        """모은 텍스트 조각을 줄바꿈으로 이어 한 문자열로 돌려준다."""
        return "\n".join(self.parts)


def read_text_file(path: Path) -> str:
    """utf-8, utf-8-sig, cp949 순으로 텍스트 파일을 읽는다. 모두 실패하면 빈 문자열을 돌려준다."""
    for enc in ("utf-8", "utf-8-sig", "cp949"):
        try:
            return path.read_text(encoding=enc)
        except (UnicodeDecodeError, OSError):
            continue
    return ""


def extract_docx(path: Path) -> str:
    """워드 문서의 비어 있지 않은 문단을 줄로 이어 뽑는다. python-docx가 없으면 안내 문구를 돌려준다."""
    try:
        from docx import Document
    except ImportError:
        return "[python-docx not installed]"
    doc = Document(str(path))
    return "\n".join(p.text for p in doc.paragraphs if p.text.strip())


def extract_pdf(path: Path) -> str:
    """PDF 각 페이지의 텍스트를 이어 붙인다. PyMuPDF가 없으면 안내 문구를 돌려준다."""
    try:
        import fitz
    except ImportError:
        return "[pymupdf not installed]"
    text_parts = []
    with fitz.open(str(path)) as pdf:
        for page in pdf:
            text_parts.append(page.get_text())
    return "\n".join(text_parts)


def extract_html(path: Path) -> str:
    """HTML 파일에서 태그를 제거하고 본문 글자만 돌려준다. 파싱에 실패하면 원문을 그대로 둔다."""
    raw = read_text_file(path)
    stripper = MLStripper()
    try:
        stripper.feed(raw)
        return stripper.get_text()
    except Exception:
        return raw


KEY_MASK = "142857"

_SECRET_PATTERNS = [
    # Google API Key
    re.compile(r"AIza[0-9A-Za-z\-_]{35}"),
    # OpenAI API Key
    re.compile(r"sk-[a-zA-Z0-9_\-]{20,}"),
    # Anthropic API Key
    re.compile(r"sk-ant-[a-zA-Z0-9_\-]{20,}"),
    # GitHub Token
    re.compile(r"(?:ghp|gho|ghu|ghs|ghr)_[a-zA-Z0-9]{36}|github_pat_[a-zA-Z0-9_]{50,}"),
    # AWS Access Key
    re.compile(r"(?:AKIA|ABIA|ACCA|ASIA)[0-9A-Z]{16}"),
    # Slack Token
    re.compile(r"xox[baprs]-[0-9a-zA-Z]{10,}"),
    # Firebase FCM device registration token
    re.compile(r"[a-zA-Z0-9_\-]{15,}:APA91b[a-zA-Z0-9_\-]{50,}"),
]

_KEY_ASSIGNMENT_PATTERNS = [
    re.compile(
        r'(?i)((?:api[_-]?key|client[_-]?secret|secret[_-]?key|access[_-]?token|service[_-]?key)\s*[:=]\s*["\'])([a-zA-Z0-9_\-\.\%\+\=]{16,})(["\'])'
    ),
    re.compile(
        r'(?i)((?:android:name=["\']com\.google\.android\.maps\.v2\.API_KEY["\']\s+android:value=["\']))([^"\']+)(["\'])'
    ),
]


def mask_secrets(text: str, mask: str = KEY_MASK) -> str:
    """본문에서 API 키·토큰 패턴을 찾아 고정 마스크 문자열로 바꾼다."""
    if not text:
        return text
    for pat in _SECRET_PATTERNS:
        text = pat.sub(mask, text)
    for pat in _KEY_ASSIGNMENT_PATTERNS:
        text = pat.sub(rf"\g<1>{mask}\g<3>", text)
    return text


def extract_source(path: Path) -> str:
    """확장자에 맞춰 텍스트, 워드, PDF, HTML, VB에서 본문을 뽑고 비밀 값을 가린다."""
    ext = path.suffix.lower()
    raw = ""
    if ext == ".txt":
        raw = read_text_file(path)
    elif ext == ".docx":
        raw = extract_docx(path)
    elif ext == ".pdf":
        raw = extract_pdf(path)
    elif ext in (".html", ".htm"):
        raw = extract_html(path)
    elif ext == ".vb":
        raw = read_text_file(path)
    return mask_secrets(raw)


def source_href(path: str) -> str:
    """data 기준 상대 경로를 사이트에서 여는 /data/ 주소로 바꾼다. 경로 조각은 URL 인코딩한다."""
    rel = path.replace("\\", "/")
    if rel.startswith("data/"):
        rel = rel[5:]
    return "/data/" + "/".join(quote(seg, safe="/") for seg in rel.split("/"))


def extracted_href(path: str) -> str:
    """원본 경로를 안전한 파일 이름으로 바꿔 추출 텍스트 주소 /_extracted/...txt 를 만든다."""
    safe = re.sub(r"[^\w\-]", "_", path)[:120]
    return f"/_extracted/{safe}.txt"


def source_link_target(s: SourceRef) -> tuple[str, str]:
    """원본 종류에 따라 링크에 보일 이름과 클릭 주소를 정한다.

    워드와 PDF는 추출 텍스트로, 텍스트·HTML·VB는 원본 경로로 연결한다.
    """
    p = ROOT / s.path
    if p.is_dir():
        vb = p / "Form1.vb"
        if vb.is_file():
            rel = f"{s.path.replace(chr(92), '/')}/Form1.vb"
            return "Form1.vb", source_href(rel)
        return os.path.basename(s.path), source_href(s.path)

    name = os.path.basename(s.path)
    ext = p.suffix.lower()
    if ext in (".docx", ".pdf"):
        return f"{name} (텍스트 추출본)", extracted_href(s.path)
    if ext in (".html", ".htm", ".txt", ".vb"):
        return name, source_href(s.path)
    return name, source_href(s.path)


PROFESSOR_MASK = "OOO 교수님"
STUDENT_ID_MASK = "OOOOOOOO"
_ASSIGNMENT_DIR = "과제분류하기"
_ID_META_KEYS = frozenset({"학번", "수강번호"})


def is_assignment_path(rel_path: str) -> bool:
    """경로에 과제 폴더 이름이 있으면 참을 돌려준다."""
    return _ASSIGNMENT_DIR in rel_path.replace("\\", "/")


def mask_assignment_privacy(text: str) -> str:
    """과제 본문의 지도교수 이름, 학번, 파일명 속 학번 숫자를 가린다."""
    if not text:
        return text
    text = re.sub(
        r"(지도교수\s*[:：]\s*)\S+(?:\s*교수님)?",
        rf"\1{PROFESSOR_MASK}",
        text,
    )
    text = re.sub(
        r"((?:학\s*번|수\s*강\s*번\s*호)\s*[:：]\s*)\d+",
        rf"\1{STUDENT_ID_MASK}",
        text,
    )
    text = re.sub(r"\(\d{7,8}\s+", f"({STUDENT_ID_MASK} ", text)
    text = re.sub(r"\(\d{7,8}\)", f"({STUDENT_ID_MASK})", text)
    text = re.sub(r"_\d{7,8}_", f"_{STUDENT_ID_MASK}_", text)
    return text


def cache_extract(rel_path: str, content: str) -> Path:
    """뽑은 본문을 output/_extracted 아래 텍스트 파일로 저장하고 그 경로를 돌려준다."""
    safe = re.sub(r"[^\w\-]", "_", rel_path)[:120]
    out = EXTRACTED / f"{safe}.txt"
    out.parent.mkdir(parents=True, exist_ok=True)
    clean_content = mask_secrets(content)
    out.write_text(clean_content or "[empty]", encoding="utf-8")
    return out


def parse_unit(filename: str) -> str:
    """파일 이름에서 장, 일차, 강, 주차, 서론, 부록, 코딩면허 같은 학습 단위를 찾는다. 없으면 전체다."""
    name = filename.replace(".txt", "")
    for pat in [
        r"(\d+[~\-]?\d*)\s*장",
        r"(\d+[~\-]?\d*)\s*일차",
        r"(\d+[~\-]?\d*)\s*강",
        r"(서론|프롤로그|부록)",
        r"코딩면허",
        r"(\d+[~\-]?\d*)\s*주차",
    ]:
        m = re.search(pat, name, re.I)
        if m:
            return m.group(0)
    return "전체"


def sort_key_unit(unit: str) -> tuple:
    """학습 단위를 서론, 구간, 본문, 부록 순으로 정렬하기 위한 키를 만든다."""
    if unit == "전체":
        return (0, 0)
    if "서론" in unit or "프롤로그" in unit:
        return (1, 0)
    nums = re.findall(r"\d+", unit)
    n = int(nums[0]) if nums else 99
    if "~" in unit or "-" in unit:
        return (2, n)
    if "부록" in unit:
        return (4, n)
    return (3, n)


@dataclass
class SourceRef:
    """카탈로그 항목이 가리키는 원본 파일 하나. 경로, 학습 단위, 추출한 본문을 담는다."""
    path: str
    unit: str = "전체"
    text: str = ""


@dataclass
class CatalogItem:
    """학습 또는 과제 카드 하나. 제목, 슬러그, 태그, 원본 목록을 갖고 마크다운으로 렌더된다."""
    id: str
    type: str
    category: str
    title: str
    slug: str
    summary: str
    tags: list[str]
    sources: list[SourceRef] = field(default_factory=list)

    def load_sources(self) -> None:
        """각 원본 파일의 본문을 읽어 text에 채우고, 가린 내용을 추출 캐시에 저장한다. 폴더면 Form1.vb를 합친다."""
        for s in self.sources:
            p = ROOT / s.path
            if p.is_file():
                s.text = extract_source(p)
                if is_assignment_path(s.path):
                    cache_extract(s.path, mask_assignment_privacy(s.text))
                else:
                    cache_extract(s.path, s.text)
            elif p.is_dir():
                for vb in sorted(p.rglob("*.vb")):
                    if "obj" in vb.parts or "bin" in vb.parts:
                        continue
                    if vb.name in ("Form1.vb", "Form1.Designer.vb"):
                        t = extract_source(vb)
                        s.text += f"\n\n--- {vb.name} ---\n{t}"
                if is_assignment_path(s.path):
                    cache_extract(s.path, mask_assignment_privacy(s.text))
                else:
                    cache_extract(s.path, s.text)


STUDY_MERGE_ALIASES: dict[str, str] = {
    "UI디자인&프로그래밍 서론": "UI디자인&프로그래밍",
    "커서AI 트랜드 &활용백과 프롤로그": "커서AI 트랜드 &활용백과",
    "커서AI 트랜드 &활용백과 부록": "커서AI 트랜드 &활용백과",
    "커서AI 트랜드 &활용백과 3~4장": "커서AI 트랜드 &활용백과",
    "된다! 블로그 10분 작성법 3~": "된다! 블로그 10분 작성법",
    "한국 2027 트랜드  초개인화시대의 서막": "한국 2027 트렌드 : 초개인화 시대의 서막",
    "피지컬 컴퓨팅 데이터 수집 및 처리 - 노시훈": "피지컬 컴퓨팅 데이터 수집 및 처리",
    "페스트캠퍼스 일스트레이터 입문 팁": "페스트캠퍼스 일스트레이터 입문",
}

# slug, summary, tags, category — title은 그룹 키(과목명)
STUDY_META: dict[str, tuple[str, str, list[str], str]] = {
    "Do it! Node.js 프로그래밍 입문": ("doit-nodejs", "Node.js·Express·MongoDB 백엔드 입문", ["nodejs", "javascript"], "book"),
    "콜로소 바이브 코딩": ("coloso-vibe-coding", "Cursor AI·바이브 코딩·웹 배포", ["cursor", "ai", "web"], "course"),
    "UI디자인&프로그래밍": ("ui-design-programming", "UI·앱 아이디어·디자인·개발 프로세스", ["ui", "design"], "book"),
    "Do it 5일만에 끝내는 깃&깃허브 입문": ("doit-git-github", "Git·GitHub 협업·Pages", ["git", "github"], "book"),
    "Do it 점프 투 파이썬": ("doit-jump-python", "파이썬 기초·코딩면허", ["python"], "book"),
    "커서AI 트랜드 &활용백과": ("cursor-ai-encyclopedia", "Cursor AI 트렌드·활용", ["cursor", "ai"], "book"),
    "Do it 커서로 시작하는 AI 코딩 입문": ("doit-cursor-ai-intro", "AI 코딩·Cursor 입문", ["cursor", "ai"], "book"),
    "인프런 취준생이 반드시 일겅봐야 할 중고신입 전략": ("inflearn-job-strategy", "취업·면접·이력서 전략", ["career", "job"], "course"),
    "Do it 첫 알고리즘": ("doit-first-algorithm", "알고리즘·자료구조·정렬", ["algorithm"], "book"),
    "된다! 블로그 10분 작성법": ("blog-10min", "블로그·콘텐츠 작성", ["blog", "writing"], "book"),
    "코딩펙토리 flutter Dart": ("codingfactory-flutter", "Flutter·Dart 앱 개발", ["flutter", "dart"], "course"),
    "Do it! HTML + CSS + 자바스크립트 웹 표준의 정석": ("doit-html-css-js", "웹 표준·HTML/CSS/JS", ["html", "css", "javascript"], "book"),
    "Do it! 모던 자바스크립트 프로그래밍의 정석": ("doit-modern-javascript", "모던 JavaScript", ["javascript"], "book"),
    "가장 쉬운 독학 노션 첫걸음": ("notion-first-steps", "노션 워크스페이스·DB", ["notion", "productivity"], "book"),
    "과학동아 323호 AI 공정한가": ("science-donga-323", "AI 윤리·공정성", ["ai", "ethics"], "book"),
    "과학동아 40주년 AI 특이점, 그후 40년": ("science-donga-40", "AI 특이점·미래 전망", ["ai", "future"], "book"),
    "그래도 나아간다는 믿음": ("faith-forward", "자기계발·믿음", ["self-help"], "book"),
    "꿈은 이루어진다": ("dreams-come-true", "자기계발·목표", ["self-help"], "book"),
    "대기업을 이긴 한국의 스타트업": ("korean-startups", "스타트업·비즈니스", ["startup", "business"], "book"),
    "맛있는 디자인 에프터 이펙트": ("tasty-after-effects", "AE 실습", ["after-effects", "design"], "book"),
    "맛있는 디자인 일러스트레이터": ("tasty-illustrator", "일러스트 실습", ["illustrator", "design"], "book"),
    "맛있는 디자인 포토샵": ("tasty-photoshop", "포토샵 실습", ["photoshop", "design"], "book"),
    "맛있는 디자인 프리미어 프로": ("tasty-premiere", "프리미어 실습", ["premiere", "video"], "book"),
    "소스 코드, 더 비기닝": ("source-code-beginning", "IT 역사·스타트업", ["history", "startup"], "book"),
    "스마트폰으로 AI영상 제작": ("smartphone-ai-video", "모바일 AI 영상", ["ai", "video"], "book"),
    "스토리가 스펙을 이긴다": ("story-beats-spec", "스토리·커리어", ["career", "story"], "book"),
    "요즘 바이브 코딩 커서 AI 30가지 프로그램만들기": ("vibe-coding-30-apps", "바이브 코딩 30 프로젝트", ["cursor", "ai"], "book"),
    "정치가 왜이래": ("politics-why", "정치·시사", ["politics"], "book"),
    "트렌드 코리아 2026": ("trend-korea-2026", "2026 트렌드", ["trend", "business"], "book"),
    "트렌드 코리아 2027": ("trend-korea-2027", "2027 소비·생활 트렌드", ["trend", "business"], "book"),
    "한국 2027 트렌드 : 초개인화 시대의 서막": (
        "korea-2027-hyper-personalization",
        "2027 초개인화 시대",
        ["trend", "ai"],
        "book",
    ),
    "패스트캠퍼스 안드로이드 코틀린": ("fastcampus-android-kotlin", "안드로이드·Kotlin", ["android", "kotlin"], "course"),
    "퍼플렉시티 완벽가이드": ("perplexity-guide", "Perplexity AI 활용", ["ai", "search"], "book"),
    "페스트캠퍼스 일스트레이터 입문": ("fastcampus-illustrator", "일러스트레이터 입문·팁", ["illustrator", "design"], "course"),
    "페스트캠퍼스 포토샵": ("fastcampus-photoshop", "포토샵 입문", ["photoshop", "design"], "course"),
    "프롬프트 텔링": ("prompt-telling", "프롬프트·스토리텔링", ["ai", "prompt"], "book"),
    "피지컬 컴퓨팅 데이터 수집 및 처리": ("physical-computing", "피지컬 컴퓨팅·센서", ["arduino", "iot"], "book"),
    "Do it android kotlin": ("doit-android-kotlin", "Android·Kotlin (Do it)", ["android", "kotlin"], "book"),
    "SSamz 안드로이드": (
        "ssamz-android",
        "안드로이드 화면·서비스·Firebase",
        ["android", "kotlin"],
        "course",
    ),
    "유데미 코틀린": (
        "udemy-kotlin",
        "유데미 코틀린 연산자·람다·고차함수",
        ["udemy", "kotlin"],
        "course",
    ),
    "유데미 HTML CSS 자바스크립트 이력서": (
        "udemy-html-resume",
        "유데미 HTML·CSS·JS 이력서 화면",
        ["udemy", "html", "css", "javascript"],
        "course",
    ),
    "에듀펜": (
        "edupen",
        "자바·이클립스·안드로이드 스튜디오 입문",
        ["java", "eclipse", "android"],
        "course",
    ),
    "AI 에전트 트렌드 & 활용백과 독서노트": (
        "ai-agent-encyclopedia",
        "AI 에이전트 트렌드·활용 통합 노트",
        ["ai", "agent"],
        "book",
    ),
    "바로바로 바이브 코딩 with 커서 AI": (
        "barobaro-vibe-coding",
        "커서 Plan·에이전트로 웹·크롤링·배포",
        ["cursor", "ai", "vibe-coding"],
        "book",
    ),
}

# 과목별 서술형 구어체 요약 (원문 메모를 그대로 나열하지 않음)
STUDY_NARRATIVES: dict[str, str] = {
    "doit-nodejs": (
        "백엔드가 어떻게 돌아가는지 처음부터 손으로 익혀 본 과목이에요. "
        "자바스크립트·Node.js·npm 개념을 잡고, Express로 서버를 만들고, "
        "데이터베이스와 CRUD, 인증까지 단계를 올려 가며 실습했어요. "
        "프론트와 서버가 어떻게 맞물리는지 감이 잡히기 시작한 시점이었어요."
    ),
    "coloso-vibe-coding": (
        "Cursor AI로 말하듯 코딩하고, 만든 결과를 웹에 올려 보는 흐름을 익힌 강의예요. "
        "자연어로 요청해 코드를 받고, HTML·CSS·JS로 페이지를 다듬은 뒤 "
        "FTP·호스팅으로 배포까지 연결해 봤어요. "
        "바이브 코딩이 실제 작업 속도를 어떻게 바꾸는지 체감한 과목이에요."
    ),
    "ui-design-programming": (
        "앱·서비스를 만들 때 아이디어부터 디자인, 개발까지 이어지는 과정을 정리한 책이에요. "
        "무엇을 만들지 구상하고, 사용자 관점에서 화면을 설계한 다음 "
        "구현과 피드백을 반복하는 흐름을 배웠어요. "
        "기술만이 아니라 기획·디자인 사고방식을 같이 챙긴 학습이었어요."
    ),
    "doit-git-github": (
        "Git과 GitHub를 처음 제대로 써 본 기록이에요. "
        "저장소·브랜치·커밋·병합 같은 기본기부터 협업·원격·Pages 배포까지 "
        "차근차근 따라 가며 익혔어요. "
        "버전 관리가 왜 필요한지, 실무에서 어떻게 쓰이는지 감이 잡힌 과목이에요."
    ),
    "doit-jump-python": (
        "파이썬 문법과 기본기를 처음부터 쌓은 과목이에요. "
        "설치·자료형·제어문·함수·클래스, 파일·인코딩, 예외 처리·실습 예제를 거치고 "
        "마지막에는 코딩면허 스타일 문제도 풀어 봤어요. "
        "데이터·AI·웹까지 파이썬이 어디에 쓰이는지 큰 그림도 같이 잡았어요."
    ),
    "cursor-ai-encyclopedia": (
        "Cursor AI가 어떤 도구인지, 어떻게 쓰면 생산성이 오르는지 훑어 본 책이에요. "
        "설치·기본 사용법부터 프롬프트·프로젝트 활용, 트렌드·부록까지 "
        "AI 코딩 환경을 한 바퀴 돌아본 느낌이에요. "
        "에디터와 AI가 합쳐진 작업 방식을 익히는 데 초점을 둔 학습이었어요."
    ),
    "doit-cursor-ai-intro": (
        "Cursor로 AI 코딩을 시작하는 입문 코스예요. "
        "환경 설정·프롬프트 작성·간단한 프로젝트 실습을 하루 단위로 진행했고, "
        "말로 요청하고 코드를 고치는 반복에 익숙해졌어요. "
        "처음 AI 코딩 툴을 손에 쥔 때의 로드맵을 정리한 기록이에요."
    ),
    "inflearn-job-strategy": (
        "취업·이직을 준비할 때 서류·면접·전략을 점검한 강의예요. "
        "이력서·자기소개·면접 대비를 단계별로 정리하고, "
        "중고신입으로서 어떤 포인트를 어필해야 하는지 배웠어요. "
        "기술만이 아니라 커리어 설계 관점에서 돌아본 학습이었어요."
    ),
    "doit-first-algorithm": (
        "알고리즘과 자료구조를 입문자 눈높이로 익힌 책이에요. "
        "시간 복잡도·기본 자료구조·정렬·탐색을 차례로 다루며 "
        "왜 이런 구조와 알고리즘이 쓰이는지 이해하려 했어요. "
        "코딩 테스트·면접 준비의 밑바닥을 다지는 과목이었어요."
    ),
    "blog-10min": (
        "블로그 글을 짧은 시간 안에 쓰는 루틴을 익힌 책이에요. "
        "주제 잡기·초안·발행까지 하루 단위로 연습하며 "
        "꾸준히 콘텐츠를 낼 수 있는 습관을 만들려 했어요. "
        "기록과 글쓰기를 병행하는 데 도움이 된 학습이었어요."
    ),
    "codingfactory-flutter": (
        "Flutter와 Dart로 앱 개발 입문을 시도한 강의예요. "
        "위젯·화면 구성·기본 문법을 강 단위로 따라 가며 "
        "크로스플랫폼 앱이 어떻게 짜이는지 훑어 봤어요. "
        "모바일 UI를 코드로 만드는 첫 경험에 가까웠어요."
    ),
    "doit-html-css-js": (
        "웹 표준에 맞춰 HTML·CSS·자바스크립트 기초를 정리한 책이에요. "
        "문서 구조·스타일·동작을 나눠 이해하고, "
        "브라우저에서 페이지가 어떻게 그려지는지 기초를 다졌어요. "
        "프론트엔드와 퍼블리싱의 출발점을 만든 학습이었어요."
    ),
    "doit-modern-javascript": (
        "모던 JavaScript 문법과 실습 위주로 필기한 기록이에요. "
        "ES6 이후 자주 쓰는 문법·패턴을 정리하고, "
        "예제를 따라 하며 최신 JS 스타일에 익숙해지려 했어요. "
        "Node·프론트로 가기 전 JS 기초를 보강한 과목이에요."
    ),
    "notion-first-steps": (
        "노션으로 워크스페이스와 데이터베이스를 처음 구성해 본 책이에요. "
        "요금제·페이지·DB·템플릿 개념을 익히고, "
        "개인 기록·할 일·자료를 한곳에 모으는 방법을 배웠어요. "
        "생산성 도구로 노션을 쓰기 시작한 계기가 된 학습이었어요."
    ),
    "science-donga-323": (
        "AI가 공정한지, 편향·윤리 문제는 없는지 다룬 과학동아 기사 학습이에요. "
        "기술만이 아니라 사회·윤리 관점에서 AI를 바라보는 "
        "짧지만 인상 깊은 독서 노트였어요."
    ),
    "science-donga-40": (
        "AI 특이점 이후 40년을 상상해 본 과학동아 특집을 읽고 정리했어요. "
        "기술·사회 변화를 장기 시계로 바라보는 관점을 "
        "가볍게 훑어 본 학습이었어요."
    ),
    "faith-forward": (
        "힘들 때도 나아간다는 믿음·마음가짐을 다룬 자기계발 독서예요. "
        "기술 서적과는 결이 다르게, 삶의 태도와 "
        "멘탈을 돌아보는 시간을 가졌어요."
    ),
    "dreams-come-true": (
        "꿈과 목표를 이루는 마음가짐을 다룬 자기계발 책이에요. "
        "무엇을 원하는지, 어떻게 밀고 나갈지에 대한 "
        "짧은 메모형 독서였어요."
    ),
    "korean-startups": (
        "대기업과 맞서 성장한 한국 스타트업 사례를 읽고 정리했어요. "
        "창업·비즈니스·기술이 어떻게 맞물리는지 "
        "이야기 위주로 훑어 본 책이에요."
    ),
    "tasty-after-effects": (
        "애프터 이펙트로 모션·합성을 실습 위주로 익힌 강의예요. "
        "효과·타임라인·레이어 작업을 따라 하며 "
        "영상 후반 작업이 어떻게 이뤄지는지 감을 잡았어요."
    ),
    "tasty-illustrator": (
        "일러스트레이터로 벡터 작업을 실습한 기록이에요. "
        "도구·패스·편집 기본을 익히고 "
        "그래픽 작업의 기초를 쌓는 데 집중했어요."
    ),
    "tasty-photoshop": (
        "포토샵으로 합성·보정을 실습 위주로 배운 강의예요. "
        "레이어·선택·보정 도구를 쓰며 "
        "이미지 편집 워크플로를 익혔어요."
    ),
    "tasty-premiere": (
        "프리미어 프로로 영상 편집 실습을 진행한 강의예요. "
        "컷 편집·타임라인·보내기까지 "
        "영상 제작 기초를 따라 해 본 학습이었어요."
    ),
    "source-code-beginning": (
        "IT·스타트업 역사를 인물과 사건 중심으로 읽은 책이에요. "
        "기술이 어떻게 비즈니스와 맞물려 왔는지 "
        "이야기로 풀어 보며 큰 그림을 챙긴 독서였어요."
    ),
    "smartphone-ai-video": (
        "스마트폰만으로 AI 영상을 만드는 방법을 익힌 책이에요. "
        "촬영·편집·AI 도구를 활용해 "
        "가벼운 영상 제작 파이프라인을 정리했어요."
    ),
    "story-beats-spec": (
        "스토리와 경험이 스펙만큼 중요하다는 관점의 책이에요. "
        "이력·자기소개·커리어를 이야기로 풀어야 한다는 "
        "메시지를 중심으로 읽고 정리했어요."
    ),
    "vibe-coding-30-apps": (
        "Cursor AI로 30가지 가벼운 프로그램을 만들어 보는 흐름을 담은 책이에요. "
        "아이디어·프롬프트·빠른 구현을 반복하며 "
        "바이브 코딩으로 무엇을 만들 수 있는지 넓혀 본 학습이었어요."
    ),
    "politics-why": (
        "정치·시사 이슈를 가볍게 읽고 생각해 본 독서예요. "
        "기술 학습과는 다른 맥락에서 "
        "사회 흐름을 이해하려 한 기록이에요."
    ),
    "trend-korea-2026": (
        "2026년 소비·기술·사회 트렌드를 한권에 정리한 책이에요. "
        "앞으로 어떤 키워드가 뜰지 "
        "미리 훑어 보며 시야를 넓힌 독서였어요."
    ),
    "trend-korea-2027": (
        "2027년 소비·일과 생활이 AI와 어떻게 맞물리는지 한권으로 읽어 본 책이에요. "
        "개인에게 맞춘 서비스와 더 잘게 나뉜 장바구니, 빠르게 바뀌는 시대에 전통·복고를 찾는 흐름을 정리했어요. "
        "권태가 올 때는 문화 생활이나 해커톤처럼 잠깐 몰입하는 쪽이 도움이 되겠다고 적었고, "
        "기록과 자동 저장이 일상이 되면서 아카이브 서비스가 중요해진다는 점도 남겨 두었어요. "
        "회사에서는 개인 에이전트와 바이브 코딩을 어떻게 설계해 쓸지, "
        "장기고객에게는 인간다운 상호작용과 감성이 왜 남는지까지 일과 삶 쪽으로 돌아본 독서였어요."
    ),
    "korea-2027-hyper-personalization": (
        "맞춤 추천을 넘어 선택·판단·감성까지 세분화하는 초개인화와, "
        "일상 속 AI 비서·개인정보 투명성·인간 중심을 어떻게 볼지 정리했어요. "
        "가짜 콘텐츠와 시니어·아이·지역 공동체, 인간의 존엄과 AI 통제까지 "
        "기술을 사람 편에서 돌아본 독서였어요."
    ),
    "fastcampus-android-kotlin": (
        "안드로이드 앱 개발을 Kotlin으로 입문한 강의예요. "
        "앱 구조·Kotlin 문법·기본 화면을 익히며 "
        "모바일 네이티브 개발의 문을 열어 본 학습이었어요."
    ),
    "perplexity-guide": (
        "Perplexity AI 검색·질의 도구를 활용하는 방법을 익힌 책이에요. "
        "출처와 함께 답을 받는 검색 경험과 "
        "리서치·학습에 쓰는 팁을 정리했어요."
    ),
    "fastcampus-illustrator": (
        "일러스트레이터 입문과 실무 팁을 함께 정리한 강의예요. "
        "기본 도구 사용법부터 단축키·작업 요령까지 "
        "벡터 작업 입문을 마친 과목이에요."
    ),
    "fastcampus-photoshop": (
        "포토샵 기초 도구와 합성 입문을 배운 강의예요. "
        "레이어·마스크·보정과 누끼·변형 도구를 익히고, "
        "카드·가족 사진 같은 합성 실습까지 이어 갔어요."
    ),
    "ssamz-android": (
        "SSamz 온라인으로 안드로이드 앱을 프로젝트까지 따라 한 강의예요. "
        "레이아웃·이벤트·알림·프래그먼트에서 서비스, 지도, Firebase까지 "
        "화면과 백그라운드, 서버 연동을 한 흐름으로 익혔어요."
    ),
    "udemy-kotlin": (
        "유데미 코틀린 강의 앞부분에서 문법과 함수형 스타일을 적었어요. "
        "비교·논리 연산자, 순수 함수, 람다와 고차 함수를 "
        "짧은 예제로 정리한 학습이에요."
    ),
    "udemy-html-resume": (
        "유데미에서 HTML·CSS·자바스크립트로 이력서 화면을 만드는 과정 앞부분이에요. "
        "수업 폴더의 index.html, reset.css, style.css, ui.js를 그대로 남겨 두었고, "
        "시작일과 종료일로 재직 기간을 계산하는 스크립트까지 따라 했어요."
    ),
    "edupen": (
        "2017년부터 2019년까지 에듀펜에서 자바를 듣고, "
        "모바일은 이클립스에서 안드로이드 스튜디오로 이어 간 과정이에요. "
        "컴퓨터 교체와 에듀펜 온라인 서비스 종료로 원본 파일이 폴더에 남아 있지 않아요."
    ),
    "prompt-telling": (
        "프롬프트를 스토리처럼 설계하는 방법을 다룬 책이에요. "
        "AI에게 무엇을 어떻게 말해야 원하는 결과가 나오는지 "
        "구조·표현 관점에서 정리했어요."
    ),
    "physical-computing": (
        "아두이노·센서로 데이터를 수집하고 처리하는 피지컬 컴퓨팅을 공부했어요. "
        "하드웨어와 소프트웨어가 만나는 지점을 익히고, "
        "실습·보충 노트를 통해 IoT 기초 감각을 쌓았어요."
    ),
    "doit-android-kotlin": (
        "Do it 시리즈로 Android·Kotlin 기초를 정리한 학습이에요. "
        "앱 개발 환경·문법·화면 구성을 익히며 "
        "모바일 개발 학습을 이어 간 과목이에요."
    ),
    "ai-agent-encyclopedia": (
        "AI 에이전트 트렌드와 활용을 한권에 모아 읽은 통합 노트예요. "
        "에이전트 개념·도구·활용 방향을 훑으며 "
        "Cursor·AI 코딩과 연결해 본 학습이었어요."
    ),
    "barobaro-vibe-coding": (
        "커서의 IDE·에이전트·Plan 모드로 애플 사이트, 사과 게임, 브라우저 크롤링을 만들어 본 독서예요. "
        "터미널과 문서 작성, HTML·Next.js 실습, 노션 클론과 배포, 크롤링·API까지 "
        "바로 결과물을 만들며 익혔어요. "
        "Plan을 여러 번 쓰면 문맥이 꼬일 수 있어, 한 번 계획한 뒤 에이전트로 이어 가는 쪽을 적었어요."
    ),
}


def normalize_study_title(filename: str) -> str:
    """노트 파일 이름에서 장·일차 번호와 독서노트·수강노트 꼬리를 떼고 과목 이름만 남긴다."""
    n = filename.replace(".txt", "").replace(".docx", "")
    n = re.sub(
        r"\s+(\d+[~\-]?\d*\s*)?(장|일차|강|주차)\s*(독서\s*노트|독서노트|수강노트|영상노트|독서 노트|감상\s*노트|감상노트)\s*$",
        "",
        n,
        flags=re.I,
    )
    n = re.sub(r"\s+(독서노트|수강노트|영상노트|독서 노트|감상노트|감상 노트)\s*$", "", n, flags=re.I)
    n = re.sub(r"\s+코딩면허.*$", "", n, flags=re.I)
    n = re.sub(r"\s+노트는\s*실습.*$", "", n, flags=re.I)
    n = re.sub(r"\s+실습\s*필기.*$", "", n, flags=re.I)
    n = re.sub(r"\s+실습위주.*$", "", n, flags=re.I)
    n = re.sub(r"\s+통합\(단순합치기\).*$", "", n)
    return n.strip()


def collect_study_groups() -> dict[str, list[str]]:
    """data 폴더의 텍스트·워드 노트를 과목 이름으로 묶는다.

    hwpx는 빼고, 별칭은 같은 과목으로 합친 뒤 장·강 순으로 정렬한다.
    """
    raw: dict[str, list[str]] = {}
    skipped_hwpx: list[str] = []

    for f in sorted(DATA.iterdir()):
        if not f.is_file():
            continue
        ext = f.suffix.lower()
        if ext == ".hwpx":
            skipped_hwpx.append(f.name)
            continue
        if ext not in (".txt", ".docx"):
            continue
        base = normalize_study_title(f.name)
        raw.setdefault(base, []).append(f"data/{f.name}")

    merged: dict[str, list[str]] = {}
    for base, paths in raw.items():
        canonical = STUDY_MERGE_ALIASES.get(base, base)
        merged.setdefault(canonical, []).extend(paths)

    for paths in merged.values():
        paths.sort(key=lambda p: sort_key_unit(parse_unit(os.path.basename(p))))

    return merged, skipped_hwpx


EXPECTED_STUDY_GROUPS = 44


def build_study_catalog() -> list[CatalogItem]:
    """과목 그룹이 기대 개수가 아니면 감사 파일을 남기고 중단한다. 맞으면 학습 CatalogItem 목록을 만든다."""
    groups, skipped_hwpx = collect_study_groups()

    if len(groups) != EXPECTED_STUDY_GROUPS:
        report = OUT / "study-audit.txt"
        lines = [
            f"학습 그룹 수: {len(groups)} (기대: {EXPECTED_STUDY_GROUPS})",
            f"제외 hwpx: {len(skipped_hwpx)}",
            "",
            "=== 그룹 목록 ===",
        ]
        for k in sorted(groups):
            lines.append(f"  [{len(groups[k]):2d}] {k}")
        if skipped_hwpx:
            lines.extend(["", "=== 제외 hwpx ===", *[f"  {x}" for x in skipped_hwpx]])
        report.write_text("\n".join(lines), encoding="utf-8")
        raise SystemExit(
            f"학습 과목 수가 {EXPECTED_STUDY_GROUPS}개가 아닙니다 ({len(groups)}개). output/study-audit.txt 참고"
        )

    items: list[CatalogItem] = []
    for title in sorted(groups.keys()):
        paths = groups[title]
        meta = STUDY_META.get(title)
        if meta:
            slug, summary, tags, category = meta
        else:
            slug = re.sub(r"[^\w]+", "-", title.lower())[:48].strip("-") or "study-unknown"
            summary = f"{title} 학습 노트"
            tags = ["study"]
            category = "book" if "Do it" in title else "course"

        items.append(
            CatalogItem(
                id=f"study-{slug}",
                type="study",
                category=category,
                title=title,
                slug=slug,
                summary=summary,
                tags=tags,
                sources=[
                    SourceRef(path=p, unit=parse_unit(os.path.basename(p))) for p in paths
                ],
            )
        )

    return items


def find_assign_file(files: list[str], keywords: list[str], used: set[str], exclude_contains: list[str] | None = None) -> str | None:
    """아직 쓰지 않은 과제 파일 중 키워드가 들어 있고 제외어가 없는 첫 파일을 찾는다."""
    excludes = exclude_contains or []
    for kw in keywords:
        for f in files:
            if f in used:
                continue
            if any(ex in f for ex in excludes):
                continue
            if kw in f:
                return f
    return None


def build_assignment_catalog() -> list[CatalogItem]:
    """과제 폴더의 파일 이름과 과목 키워드를 맞춰 과제 카탈로그를 만든다.

    윈도우 프로그래밍1은 텍스트 문서가 없어 출처 목록을 비워 둔다.
    """
    files = [f for f in os.listdir(ASSIGN) if (ASSIGN / f).is_file()]
    used: set[str] = set()
    items: list[CatalogItem] = []

    def add(slug: str, title: str, keywords: list[str], tags: list[str], exclude_contains: list[str] | None = None, extra_sources: list[SourceRef] | None = None):
        """키워드로 과제 파일을 하나 묶어 과제 CatalogItem을 목록에 추가한다. 추가 출처가 있으면 같이 넣는다."""
        matched = find_assign_file(files, keywords, used, exclude_contains)
        srcs: list[SourceRef] = []
        if matched:
            used.add(matched)
            srcs.append(SourceRef(path=f"data/과제분류하기/{matched}", unit="총괄과제"))
        if extra_sources:
            srcs.extend(extra_sources)
        items.append(
            CatalogItem(
                id=f"assignment-{slug}",
                type="assignment",
                category="university",
                title=title,
                slug=slug,
                summary=f"{title} 총괄/최종 과제 수행 기록",
                tags=tags,
                sources=srcs,
            )
        )

    add("c-language-1", "C언어1", ["C언어1"], ["c", "pointer"])
    add("pc-skills-1", "PC활용1", ["PC활용1"], ["office", "pc"])
    add("database", "데이터베이스", ["데이터베이스"], ["database", "sql"])
    add("multimedia-intro", "멀티미디어 개론", ["멀티미디어 개론", "멀티미디어개론"], ["multimedia"])
    add("multimedia-telecom", "멀티미디어 통신", ["멀티미디어통신"], ["multimedia", "telecom"])
    add("software-engineering", "소프트웨어공학", ["소프트웨어공학"], ["software-engineering"])
    add("system-analysis-design", "시스템분석설계", ["시스템분석설계"], ["system", "analysis"])
    add("discrete-math", "이산수학", ["이산수학"], ["math"])
    add("internet-marketing", "인터넷 마케팅", ["인터넷 마케팅"], ["marketing", "internet"])
    add("internet-programming", "인터넷프로그래밍", ["인터넷프로그래밍_"], ["html", "web"], exclude_contains=["프로그래밍2"])
    add("internet-programming-2", "인터넷프로그래밍2", ["인터넷프로그래밍2"], ["html", "web"])
    add("data-structures", "자료구조", ["자료구조"], ["algorithm", "data-structure"])
    add("information-processing", "정보처리", ["정보처리"], ["information"])
    add("computer-intro", "컴퓨터개론", ["컴퓨터개론"], ["computer-science"])
    add("computer-graphics-1", "컴퓨터그래픽1", ["컴퓨터그래픽1"], ["graphics"])
    add("computer-network", "컴퓨터네트워크", ["컴퓨터네트워크"], ["network", "protocol"])
    items.append(
        CatalogItem(
            id="assignment-windows-programming-1",
            type="assignment",
            category="university",
            title="윈도우 프로그래밍1",
            slug="windows-programming-1",
            summary="WinForms 실행 프로그램 제출 (텍스트 문서 없음)",
            tags=["vbnet", "winforms", "program"],
            sources=[],
        )
    )
    add("windows-programming", "윈도우프로그래밍2", ["윈도우프로그래밍2"], ["document"])

    return items


def extract_meta_assignment(text: str) -> dict[str, str]:
    """과제 본문에서 학번, 수강번호, 이름, 지도교수, 제출일 값을 정규식으로 골라 딕셔너리로 돌려준다."""
    meta = {}
    patterns = [
        ("학번", r"학\s*번\s*[:：]\s*(\d+)"),
        ("수강번호", r"수\s*강\s*번\s*호\s*[:：]\s*(\d+)"),
        ("이름", r"이\s*름\s*[:：]\s*(\S+)"),
        ("지도교수", r"지도교수\s*[:：]\s*(\S+)"),
        ("제출일", r"제출일\s*[:：]\s*([\d\-]+)"),
    ]
    for key, pat in patterns:
        m = re.search(pat, text)
        if m:
            meta[key] = m.group(1)
    return meta


_ASSIGNMENT_META_FIELDS = re.compile(
    r"(?:"
    r"과\s*제\s*주\s*제|과목\s*명|지\s*도\s*교\s*수|담\s*당\s*교\s*수|"
    r"학\s*번|수\s*강\s*번\s*호|이\s*름|제\s*출\s*일(?:\s*자)?"
    r")\s*[:：]",
    re.I,
)
_ASSIGNMENT_META_LINE = re.compile(
    r"^(?:[•\-\*·]\s*)?"
    r"(?:학\s*번|수\s*강\s*번\s*호|이\s*름|지도\s*교수|담당\s*교수|"
    r"제출\s*일(?:\s*자)?|과목\s*명|과\s*제\s*주\s*제|총\s*괄\s*과\s*제)"
    r"\s*[:：]",
    re.I,
)
_ASSIGNMENT_SECTION_HEADER = re.compile(
    r"^(?:과제\s*주제|과제에\s*대한\s*답변|출력\s*결과|과제\s*정보|총\s*괄\s*과\s*제)\s*$",
    re.I,
)
_ASSIGNMENT_DEPT_LINE = re.compile(r"^[-\s•*·]*[-\s].*[-\s•*·]$")


def _assignment_line_inner(line: str) -> str:
    """줄 앞의 글머리표와 중복 공백을 제거한 속 내용을 돌려준다."""
    return re.sub(r"\s+", " ", line.strip().lstrip("•-*· ").strip())


def _is_assignment_meta_line(line: str) -> bool:
    """학번, 제출일, 과목명, 학과 줄처럼 과제 표지 메타인지 판별한다."""
    s = line.strip()
    if not s:
        return False
    inner = _assignment_line_inner(s)
    if _ASSIGNMENT_META_LINE.match(s) or _ASSIGNMENT_META_LINE.match(inner):
        return True
    if _ASSIGNMENT_META_FIELDS.search(inner):
        return True
    if re.match(r"^총\s*괄\s*과\s*제\s*$", inner, re.I):
        return True
    if _ASSIGNMENT_DEPT_LINE.match(s) and re.search(r"[가-힣]", s):
        return True
    return False


def strip_assignment_cover_block(text: str) -> str:
    """표지·과제주제 라벨·학번/제출일 등 메타 구간을 본문(서론·목차 등) 전까지 제거."""
    lines = text.splitlines()
    kept: list[str] = []
    in_cover = True
    skip_topic_lines = False

    for ln in lines:
        s = ln.strip()
        if in_cover:
            if not s:
                continue
            if re.fullmatch(r"={3,}", s):
                continue
            if _is_assignment_meta_line(ln):
                skip_topic_lines = False
                continue
            if re.search(r"과\s*제\s*주\s*제\s*[:：]", s, re.I):
                skip_topic_lines = True
                continue
            if skip_topic_lines:
                if re.match(r"^[•\-\*·]", s):
                    if _is_assignment_meta_line(ln):
                        continue
                    skip_topic_lines = False
                    continue
                continue
            if re.match(r"^(?:서론|목차|본론|결론)\b", s):
                in_cover = False
                kept.append(ln)
                continue
            if s.startswith("  ") or len(s) > 55:
                in_cover = False
                kept.append(ln)
                continue
            if len(s) <= 40:
                continue
            in_cover = False
            kept.append(ln)
        else:
            kept.append(ln)
    return "\n".join(kept)


def strip_assignment_meta_text(text: str) -> str:
    """과제 원본에서 학번·제출일·과제주제 표지 등 메타 블록을 제거."""
    if not text:
        return text
    text = re.sub(
        r"^[ \t]*={3,}[ \t]*\n(?:.*?\n)*?[ \t]*={3,}[ \t]*\n+",
        "",
        text,
        count=1,
        flags=re.M,
    )
    text = re.sub(
        r"^[ \t]*[•\-\*·][ \t]*"
        r"(?:과목\s*명|지\s*도\s*교\s*수|담\s*당\s*교\s*수|이\s*름|학\s*번|"
        r"수\s*강\s*번\s*호|제\s*출\s*일(?:\s*자)?)\s*[:：][^\n]*\n?",
        "",
        text,
        flags=re.M | re.I,
    )
    text = strip_assignment_cover_block(text)
    kept: list[str] = []
    for ln in text.splitlines():
        s = ln.strip()
        if not s:
            kept.append("")
            continue
        if re.fullmatch(r"={3,}", s):
            continue
        if _is_assignment_meta_line(ln):
            continue
        if _ASSIGNMENT_SECTION_HEADER.match(s):
            continue
        kept.append(ln)
    return "\n".join(kept)


def is_assignment_meta_bullet(bullet: str) -> bool:
    """요약 목록에 넣으면 안 되는 표지 정보, 경로, 코드 잡음인지 판별한다."""
    s = bullet.strip()
    if not s:
        return True
    inner = _assignment_line_inner(s)
    if _ASSIGNMENT_META_FIELDS.search(inner):
        return True
    if re.match(r"^총\s*괄\s*과\s*제\s*$", inner, re.I):
        return True
    if _ASSIGNMENT_DEPT_LINE.match(s) and re.search(r"[가-힣]", s):
        return True
    if re.match(r"^C:[/\\]", s):
        return True
    if re.match(r"^(?:File |Traceback|using |import |#include|Private Sub )", s, re.I):
        return True
    return False


def summarize_assignment_bullets(text: str, max_items: int = 10) -> list[str]:
    """과제 본문에서 표지 메타를 뺀 뒤, 요약에 쓸 불릿을 최대 개수만큼 고른다."""
    cleaned = strip_assignment_meta_text(mask_assignment_privacy(text))
    raw = summarize_bullets(cleaned, max_items * 2)
    out: list[str] = []
    for b in raw:
        if is_assignment_meta_bullet(b):
            continue
        out.append(b)
        if len(out) >= max_items:
            break
    return out


def _clip_prose(s: str, max_len: int = 200) -> str:
    """문장을 최대 길이로 자르고 말끝을 부드럽게 다듬는다."""
    s = re.sub(r"\s+", " ", s.strip())
    s = re.sub(r"^[•\-\*·]\s*", "", s)
    if not s:
        return ""
    if len(s) <= max_len:
        return soften_sentence(s)
    clipped = s[: max_len - 1].rsplit(" ", 1)[0]
    return soften_sentence(clipped + "…")


def _is_readable_assignment_prose(line: str) -> bool:
    """과제 줄이 사람이 읽을 산문인지 본다. 공백 없는 긴 토큰은 제외한다."""
    s = line.strip()
    if not is_prose_line(s):
        return False
    if len(s) > 48 and " " not in s:
        return False
    return True


def extract_assignment_points(text: str, max_items: int = 15) -> list[str]:
    """과제 본문에서 서로 다른 읽을 수 있는 줄을 앞에서부터 최대 개수만큼 모은다."""
    points: list[str] = []
    seen: set[str] = set()
    for ln in text.splitlines():
        if not ln.strip():
            continue
        ln = re.sub(r"\s+", " ", ln.strip())
        if not _is_readable_assignment_prose(ln):
            continue
        key = ln[:50]
        if key in seen:
            continue
        seen.add(key)
        points.append(ln)
        if len(points) >= max_items:
            break
    return points


def _split_assignment_sections(text: str) -> dict[str, str]:
    """서론, 본론, 결론 제목을 기준으로 과제 본문을 세 구간 문자열로 나눈다."""
    buffers: dict[str, list[str]] = {"intro": [], "body": [], "outro": []}
    active = "intro"
    for ln in text.splitlines():
        s = ln.strip()
        if re.match(r"^서론\s*$", s):
            active = "intro"
            continue
        if re.match(r"^본론\s*$", s):
            active = "body"
            continue
        if re.match(r"^결론\s*$", s):
            active = "outro"
            continue
        buffers[active].append(ln)
    return {k: "\n".join(v) for k, v in buffers.items() if any(x.strip() for x in v)}


def _has_assignment_section_markers(text: str) -> bool:
    """본문에 서론과 본론 제목이 둘 다 있는지 확인한다."""
    return bool(re.search(r"^서론\s*$", text, re.M)) and bool(
        re.search(r"^본론\s*$", text, re.M)
    )


def _extract_assignment_topics(text: str) -> list[str]:
    """목차나 짧은 제목 줄에서 과제 주제 후보를 최대 여섯 개 고른다."""
    topics: list[str] = []
    prefer = False
    for ln in text.splitlines():
        s = ln.strip()
        if re.match(r"^목차\s*$", s):
            prefer = True
            continue
        if not s or len(s) < 6 or len(s) > 48:
            continue
        if _is_assignment_meta_line(ln):
            continue
        if re.match(r"^\d+$", s):
            continue
        if re.match(r"^(?:서론|본론|결론|목차|참고|출력)", s):
            continue
        if not re.search(r"[가-힣]", s):
            continue
        if s in topics:
            continue
        if prefer or len(topics) < 4:
            topics.append(s)
        if len(topics) >= 6:
            break
    if len(topics) < 3:
        topics = []
        for ln in text.splitlines():
            s = ln.strip()
            if not s or len(s) < 8 or len(s) > 48:
                continue
            if _is_assignment_meta_line(ln) or re.match(r"^\d+$", s):
                continue
            if re.match(r"^(?:서론|본론|결론|목차|참고)", s):
                continue
            if re.search(r"[가-힣]", s) and s not in topics:
                topics.append(s)
            if len(topics) >= 6:
                break
    return topics


def _assignment_summary_filler(item: CatalogItem, index: int) -> str:
    """요약 문장이 부족할 때 순번에 맞춰 넣는 기본 문장을 돌려준다."""
    fillers = [
        f"{item.title} 총괄과제에서 요구한 주제랑 형식에 맞춰 답안·산출물을 구성했어요.",
        "본문·코드·도표·발표 자료 같은 제출 형식에 맞게 핵심 내용을 담았어요.",
        "과제 요구사항에 맞춰 조사·정리한 내용을 마무리하고 제출했어요.",
    ]
    return fillers[min(index, len(fillers) - 1)]


_SECTION_VERBS = {
    "서론": "소개했어요",
    "본론": "설명했어요",
    "결론": "마무리했어요",
    "마무리": "마무리했어요",
}


def _sentence_from_section(points: list[str], item: CatalogItem, section_name: str) -> str:
    """서론·본론·결론 구간의 첫 문장을 그 구간에 맞는 말투의 한 문장으로 만든다."""
    verb = _SECTION_VERBS.get(section_name, "정리했어요")
    if not points:
        return f"{section_name}에서는 {item.summary.rstrip('.')} 관련 내용을 {verb}"
    core = _clip_prose(points[0], 52).rstrip(".")
    return f"{section_name}에서는 {core}를 중심으로 {verb}"


def _compose_summary_from_topics(item: CatalogItem, topics: list[str]) -> list[str]:
    """주제 세 개로 개요, 본문, 마무리 형식의 요약 문장 세 개를 만든다."""
    picks = topics[:3]
    while len(picks) < 3:
        picks.append(item.summary)
    t0, t1, t2 = picks[0], picks[1], picks[2]
    return [
        f"과제는 「{t0}」 주제로 개요와 배경부터 소개했어요.",
        f"「{t1}」 파트에서 개념·사례·조사 자료를 표와 도표로 정리했어요.",
        f"「{t2}」 내용으로 결론과 참고 문헌까지 마무리했어요.",
    ]


def _sentence_from_points(points: list[str], opener: str, fallback: str = "") -> str:
    """고른 문장의 앞부분을 시작 말과 이어 요약 한 문장으로 만든다."""
    if not points:
        base = fallback or "과제 원문에서 핵심만 골라"
        return f"{opener.rstrip('.')} {base} 정리했어요."
    core = _clip_prose(points[0], 52).rstrip(".")
    return f"{opener.rstrip('.')} {core}를 다루며 정리했어요."


def build_assignment_content_summary(item: CatalogItem, all_text: str) -> list[str]:
    """과제 본문에서 구어체 한 문장 요약 3개 생성."""
    cleaned = strip_assignment_meta_text(mask_assignment_privacy(all_text))
    sections = _split_assignment_sections(cleaned)
    section_keys = [("intro", "서론"), ("body", "본론"), ("outro", "결론")]
    section_lines: list[str] = []

    if _has_assignment_section_markers(cleaned):
        for key, name in section_keys:
            sec = sections.get(key, "").strip()
            if not sec:
                continue
            pts = extract_assignment_points(sec, 6)
            line = _sentence_from_section(pts, item, name)
            if line:
                section_lines.append(line)

        if len(section_lines) >= 2:
            if len(section_lines) < 3:
                tail = sections.get("outro", "") or sections.get("body", "")
                pts = extract_assignment_points(tail, 4)
                if pts:
                    section_lines.append(
                        _sentence_from_section([pts[-1]], item, "마무리")
                    )
            while len(section_lines) < 3:
                section_lines.append(_assignment_summary_filler(item, len(section_lines)))
            return section_lines[:3]

    topics = _extract_assignment_topics(cleaned)
    is_slide_pdf = any(s.path.lower().endswith(".pdf") for s in item.sources)
    if len(topics) >= 3 and (is_slide_pdf or len(extract_assignment_points(cleaned, 15)) < 4):
        return _compose_summary_from_topics(item, topics)

    points = extract_assignment_points(cleaned, 15)
    if len(points) < 3:
        if len(topics) >= 3:
            return _compose_summary_from_topics(item, topics)
        if points:
            openers = ["먼저", "이어서", "마무리로는"]
            lines = [
                _sentence_from_points([p], openers[i], f"{item.title} 과제에서")
                for i, p in enumerate(points[:3])
            ]
            while len(lines) < 3:
                lines.append(_assignment_summary_filler(item, len(lines)))
            return lines[:3]
        return [
            _assignment_summary_filler(item, 0),
            _assignment_summary_filler(item, 1),
            _assignment_summary_filler(item, 2),
        ]

    third = max(1, len(points) // 3)
    chunks = [
        points[:third],
        points[third : third * 2],
        points[third * 2 :],
    ]
    openers = ["앞부분에서는", "중간에서는", "마무리에서는"]
    lines = [
        _sentence_from_points(chunk, openers[i], f"{item.title} 과제에서")
        for i, chunk in enumerate(chunks)
    ]
    for i, line in enumerate(lines):
        if not line.strip():
            lines[i] = _assignment_summary_filler(item, i)
    return lines[:3]


_HANGUL = re.compile(r"[가-힣]")
_CODE_NOISE = re.compile(
    r"^(>>>|\.\.\.|File \"|Traceback|import |from |def |class |#include|"
    r"using namespace|return |if |for |while |else|\{|\}|</|http://|https://)",
    re.I,
)


def is_prose_line(line: str) -> bool:
    """한글이 있고 코드·로그·너무 짧거나 긴 줄이 아닌 서술 줄인지 판별한다."""
    s = line.strip()
    if len(s) < 12 or len(s) > 280:
        return False
    if not _HANGUL.search(s):
        return False
    if _CODE_NOISE.match(s):
        return False
    if s.count("=") > 4 or s.startswith("---"):
        return False
    ascii_ratio = sum(1 for c in s if ord(c) < 128) / len(s)
    if ascii_ratio > 0.65 and "파이썬" not in s and "프로그래" not in s:
        return False
    return True


def extract_study_points(text: str, max_items: int = 8) -> list[str]:
    """노트에서 서술에 쓸 만한 한국어 문장만 추출."""
    lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
    points: list[str] = []
    seen: set[str] = set()
    for ln in lines:
        if not is_prose_line(ln):
            continue
        ln = re.sub(r"\s+", " ", ln)
        key = ln[:50]
        if key in seen:
            continue
        seen.add(key)
        points.append(ln)
        if len(points) >= max_items:
            break
    return points


def soften_sentence(s: str) -> str:
    """문장 끝의 불필요한 마침표와 '등의'를 정리하고, 끝이 없으면 마침표를 붙인다."""
    s = s.rstrip(".")
    s = re.sub(r"\s*등의\s*$", "", s)
    if s and s[-1] not in ".!?":
        s += "."
    return s


def weave_narrative(opener: str, points: list[str], fallback: str = "") -> str:
    """고른 문장을 구어체 서술 한 덩어리로 이어 붙인다. 쓸 문장이 없으면 fallback으로 채운다."""
    cleaned = [soften_sentence(p).rstrip(".") for p in points if p.strip()]
    if not cleaned:
        base = fallback or "교재·강의 흐름을 따라가며 전체 개념을 익히는 데 집중"
        return f"{opener.rstrip('.')} {base}했어요."

    if len(cleaned) == 1:
        return f"{opener.rstrip('.')} {cleaned[0]} 내용을 중심으로 공부했어요."

    first = " ".join(cleaned[:3])
    rest = " ".join(cleaned[3:6])
    if rest:
        return (
            f"{opener.rstrip('.')} {first} 같은 내용을 먼저 잡았고, "
            f"이어서 {rest} 부분까지 넓혀 가며 정리했어요."
        )
    return f"{opener.rstrip('.')} {first} 흐름으로 전반적인 내용을 익혔어요."


def _phase_unit_narratives(item: CatalogItem) -> list[tuple[str, str]]:
    """장·강·일차가 많을 때 앞·중·뒤 구간만 구어체로 요약."""
    n = len(item.sources)
    if n < 4:
        return []

    sources = item.sources
    if n <= 6:
        phases = [(0, 0, "처음"), (n // 2, n // 2, "중간"), (n - 1, n - 1, "마지막")]
    else:
        third = max(1, n // 3)
        phases = [
            (0, third - 1, "앞부분"),
            (third, 2 * third - 1, "중반"),
            (2 * third, n - 1, "후반"),
        ]

    blocks: list[tuple[str, str]] = []
    for start, end, label in phases:
        seg = sources[start : end + 1]
        u_from = seg[0].unit
        u_to = seg[-1].unit
        unit_label = u_from if u_from == u_to else f"{u_from}~{u_to}"
        if label in ("처음", "앞부분"):
            para = (
                f"{unit_label} 구간에서는 {item.summary}의 기초를 다지며 "
                f"개념과 환경 설정에 집중했어요."
            )
        elif label in ("마지막", "후반"):
            para = (
                f"{unit_label} 구간에서는 지금까지 배운 내용을 연결·정리하고 "
                f"실전·응용 쪽으로 마무리했어요."
            )
        else:
            para = (
                f"{unit_label} 구간에서는 예제·실습을 따라 하며 "
                f"손에 익히는 단계를 밟았어요."
            )
        blocks.append((unit_label, para))
    return blocks


# 슬러그별 서지. 원본 노트 첫줄과 같이, 저자·출판사·읽거나 수강한 사실을 카드 앞에 둔다.
STUDY_CREDITS: dict[str, str] = {
    "korea-2027-hyper-personalization": (
        "이혜정 저자의 『한국 2027 트렌드 : 초개인화 시대의 서막』 - 북크크를 읽고 남긴 독서예요."
    ),
    "ai-agent-encyclopedia": (
        "김덕진 김아람 저자의 『AI 에이전트 트렌드&활용백과』 - 스마트북스를 읽고 남긴 독서예요."
    ),
    "doit-git-github": (
        "고경희 이고잉 저자의 『Do it! 5일 만에 끝내는 깃&깃허브 입문』 - 이지스퍼블리싱을 읽고 남긴 독서예요."
    ),
    "doit-android-kotlin": (
        "강성윤 저자의 『Do it! 깡샘의 안드로이드 앱 프로그래밍 with 코틀린』 - 이지스퍼블리싱을 읽고 남긴 독서예요."
    ),
    "doit-jump-python": (
        "박응용 저자의 『Do it! 점프 투 파이썬』 - 이지스퍼블리싱을 읽고 남긴 독서예요."
    ),
    "doit-first-algorithm": (
        "마쓰우라 겐이치로 쓰카사 유키 저자, 노은정 옮김의 『Do it! 첫 알고리즘』 - 이지스퍼블리싱을 읽고 남긴 독서예요."
    ),
    "doit-cursor-ai-intro": (
        "고경희 저자의 『Do it! 커서로 시작하는 AI 코딩 입문』 - 이지스퍼블리싱을 읽고 남긴 독서예요."
    ),
    "doit-html-css-js": (
        "고경희 저자의 『Do it! HTML+CSS+자바스크립트 웹 표준의 정석』 - 이지스퍼블리싱을 읽고 남긴 독서예요."
    ),
    "doit-nodejs": (
        "고경희 저자의 『Do it! Node.js 프로그래밍 입문』 - 이지스퍼블리싱을 읽고 남긴 독서예요."
    ),
    "doit-modern-javascript": (
        "고경희 저자의 『Do it! 모던 자바스크립트 프로그래밍의 정석』 - 이지스퍼블리싱을 읽고 남긴 독서예요."
    ),
    "ssamz-android": (
        "강사가 강성윤인 쌤즈 인강과 이지스퍼블리싱 책 『Do it! 깡샘의 안드로이드 앱 프로그래밍 with 코틀린』을 함께 보고 남긴 수강·독서예요."
    ),
    "ui-design-programming": (
        "도카시키 마모루 저자, 이윤혜 옮김의 『안드로이드 애플리케이션 UI 디자인 & 프로그래밍』 - 정보문화사를 읽고 남긴 독서예요."
    ),
    "notion-first-steps": (
        "원정민 저자의 『가장 쉬운 독학 노션 첫걸음』 - 동양북스를 읽고 남긴 독서예요."
    ),
    "science-donga-323": (
        "과학동아 편집부 저자의 『과학동아 323호 AI 공정한가』 - 동아사이언스를 읽고 남긴 독서예요."
    ),
    "science-donga-40": (
        "과학동아 편집부 저자의 『과학동아 40주년 AI 특이점, 그후 40년』 - 동아사이언스를 읽고 남긴 독서예요."
    ),
    "faith-forward": (
        "서창록 저자의 『그래도 나아간다는 믿음』 - 북스톤을 읽고 남긴 독서예요."
    ),
    "dreams-come-true": (
        "홍준표 저자의 『꿈은 이루어진다』 - 실크로드를 읽고 남긴 독서예요."
    ),
    "korean-startups": (
        "임성준 저자의 『대기업을 이긴 한국의 스타트업』 - 호우야를 읽고 남긴 독서예요."
    ),
    "blog-10min": (
        "코예커플(김상준 강예진) 저자의 『된다! 블로그 10분 작성법』 - 이지스퍼블리싱을 읽고 남긴 독서예요."
    ),
    "tasty-after-effects": (
        "이수정 저자의 『맛있는 디자인 애프터 이펙트』 - 한빛미디어를 실습하며 읽고 남긴 노트예요."
    ),
    "tasty-illustrator": (
        "빨간고래(박정아) 저자의 『맛있는 디자인 일러스트레이터』 - 한빛미디어를 실습하며 읽고 남긴 노트예요."
    ),
    "tasty-photoshop": (
        "윤이사라 김신애 저자의 『맛있는 디자인 포토샵』 - 한빛미디어를 실습하며 읽고 남긴 노트예요."
    ),
    "tasty-premiere": (
        "심수진 윤성우 이수정 저자의 『맛있는 디자인 프리미어 프로』 - 한빛미디어를 실습하며 읽고 남긴 노트예요."
    ),
    "source-code-beginning": (
        "빌 게이츠 저자, 안진환 옮김의 『소스 코드: 더 비기닝』 - 열린책들을 읽고 남긴 독서예요."
    ),
    "smartphone-ai-video": (
        "진한 보라색 저자의 『스마트폰으로 AI영상 제작』 - 작가와를 읽고 남긴 독서예요."
    ),
    "story-beats-spec": (
        "김정태 저자의 『스토리가 스펙을 이긴다』 - 웅진씽크빅(갤리온)을 읽고 남긴 독서예요."
    ),
    "vibe-coding-30-apps": (
        "박현규 저자의 『요즘 바이브 코딩 커서 AI 30가지 프로그램 만들기』 - 골든래빗을 읽고 남긴 독서예요."
    ),
    "politics-why": (
        "홍준표 저자의 『정치가 왜이래』 - 실크로드를 읽고 남긴 독서예요."
    ),
    "trend-korea-2027": (
        "김난도 저자의 『트렌드 코리아 2027』 - 미래의창을 읽고 남긴 독서예요."
    ),
    "cursor-ai-encyclopedia": (
        "서승완 저자의 『커서AI 트렌드&활용백과』 - 스마트북스를 읽고 남긴 독서예요."
    ),
    "coloso-vibe-coding": (
        "강사가 서승완인 콜로소 강의 『바이브 코딩』을 수강하며 남긴 노트예요. 강의는 커서 설치와 FTP 호스팅으로 시작합니다."
    ),
    "prompt-telling": (
        "로사장 저자의 『프롬프트 텔링』 - 필름을 읽고 남긴 독서예요."
    ),
    "physical-computing": (
        "노시훈 저자의 『피지컬 컴퓨팅 데이터 수집 및 처리』 - 작가와를 읽고 남긴 독서예요."
    ),
    "barobaro-vibe-coding": (
        "박현규 저자의 『바로바로 바이브 코딩 with 커서 AI』 - 골든래빗을 읽고 남긴 독서예요."
    ),
}


def build_study_narrative(item: CatalogItem) -> dict[str, Any]:
    """과목 전체를 서술형 구어체로 요약 (원문 나열 없음)."""
    unit_hint = ""
    if len(item.sources) >= 3:
        units = [s.unit for s in item.sources if s.unit != "전체"]
        if units:
            unit_hint = f" ({units[0]}부터 {units[-1]}까지)"

    overview = (
        f"「{item.title}」을(를) 공부하면서{unit_hint} "
        f"총 {len(item.sources)}개의 노트를 남겼어요. "
        f"한 줄로 말하면 {item.summary} 쪽을 중심으로 학습했다고 보면 됩니다."
    )

    main = STUDY_NARRATIVES.get(item.slug)
    credit = STUDY_CREDITS.get(item.slug)
    if credit and main and not main.startswith(credit):
        main = f"{credit} {main}"
    if not main:
        main = (
            f"이 과목에서는 {item.summary}을(를) 목표로 "
            f"{len(item.sources)}번에 걸쳐 내용을 쌓아 갔어요. "
            f"노트는 키워드 위주라서, 여기서는 그때의 학습 흐름과 목표를 "
            f"이야기하듯 풀어 썼어요."
        )

    reflection = (
        f"돌이켜 보면 {item.title}에서 {item.summary}와 관련된 내용을 "
        f"차근차근 쌓아 갔어요. 원본 문장을 그대로 옮기지 않고, "
        f"그때 무엇을 배우려 했는지 전체 흐름으로 정리한 거예요."
    )

    return {
        "overview": overview,
        "main": main,
        "reflection": reflection,
        "units": _phase_unit_narratives(item),
    }


def summarize_bullets(text: str, max_items: int = 10) -> list[str]:
    """글머리표, 번호 목록, 긴 줄을 중복 없이 최대 개수만큼 모아 요약 불릿으로 만든다."""
    lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
    bullets = []
    for ln in lines:
        if len(ln) < 4:
            continue
        if ln.startswith(("-", "*", "•")):
            bullets.append(ln.lstrip("-*• ").strip())
        elif re.match(r"^\d+[\.\)]", ln):
            bullets.append(re.sub(r"^\d+[\.\)]\s*", "", ln))
        elif len(ln) > 15 and not ln.startswith("="):
            bullets.append(ln)
    seen = set()
    out = []
    for b in bullets:
        key = b[:60]
        if key not in seen:
            seen.add(key)
            out.append(b)
        if len(out) >= max_items:
            break
    return out


def make_overview(item: CatalogItem, bullets: list[str]) -> str:
    """학습이면 노트 수와 키워드로, 과제이면 수행 기록과 원본 파일 수로 한눈에 보기 문장을 만든다."""
    if item.type == "assignment":
        return (
            f"{item.title} 과목의 총괄/최종 과제를 수행하며 "
            f"과제 요구사항에 맞춰 답안·코드·문서를 작성했습니다. "
            f"원본 자료는 {len(item.sources)}개 파일에서 확인할 수 있습니다."
        )
    if bullets:
        topics = "·".join(b[:20] for b in bullets[:3])
        return (
            f"「{item.title}」 학습을 진행하며 {len(item.sources)}개 단위의 노트를 남겼습니다. "
            f"주요 키워드: {topics} 등."
        )
    return f"「{item.title}」 관련 학습 노트를 정리했습니다. 원본 메모가 짧거나 키워드 수준일 수 있습니다."


WINDOWS_PROGRAMMING1_SCREENSHOT = "../data/image/윈도우프로그래밍1-총괄과제.png"


def render_windows_programming1_markdown(item: CatalogItem) -> str:
    """실행 파일 제출 과제 — 텍스트 원문 없이 프로그램 화면으로 설명."""
    lines = [
        "---",
        f"id: {item.id}",
        f"type: {item.type}",
        f"category: {item.category}",
        f'title: "{item.title}"',
        f"slug: {item.slug}",
        f'summary: "{item.summary}"',
        f"tags: {json.dumps(item.tags, ensure_ascii=False)}",
        "progress:",
        "  units: 0",
        "  completed: 0",
        "sources: []",
        "created_from: study_note_record_organization",
        "---",
        "",
        f"# {item.title}",
        "",
        "## 한눈에 보기",
        "",
        "윈도우 프로그래밍1 총괄과제는 Word·한글·PDF 같은 **텍스트 문서가 아니라**, "
        "Visual Basic .NET WinForms로 만든 **실행 프로그램(.exe) 자체**를 제출한 과제입니다. "
        "그래서 다른 과제 카드처럼 독서·과제 노트 원문을 붙여 두지 않았고, "
        "아래 실행 화면 캡처와 동작 설명으로 대신 정리했습니다.",
        "",
        "## 제출 형태",
        "",
        "- **과목**: 윈도우 프로그래밍1",
        "- **제출물**: Windows 데스크톱 앱 (WinForms `.exe`)",
        "- **텍스트 문서**: 없음 — 보고서·답안지 파일은 따로 작성·제출하지 않음",
        "",
        "![윈도우 프로그래밍1 총괄과제 실행 화면](" + WINDOWS_PROGRAMMING1_SCREENSHOT + ")",
        "",
        "*캡처: 총괄과제 WinForms 프로그램 실행 화면. 상단 레이블에 입력 내용이 실시간으로 표시됩니다.*",
        "",
        "## 동작 요약",
        "",
        "- 창 제목 **「총괄과제」** 의 WinForms 폼 하나로 구성",
        "- **상단** `Label`(`lblOutput`): 테두리가 있는 출력 영역",
        "- **하단** `TextBox`(`txtInput`): 여러 줄 입력 가능",
        "- 입력할 때마다 `TextChanged` 이벤트로 하단 글자가 **즉시** 상단 레이블에 같은 내용으로 반영",
        "- 폼이 열릴 때 `lblOutput`에 포커스를 두도록 설정",
        "",
        "## 배운 점 / 적용",
        "",
        "- WinForms 컨트롤 배치·속성 설정과 이벤트 핸들러 연결",
        "- 사용자 입력을 UI에 바로 보여 주는 기본 GUI 프로그래밍",
        "- 문서가 아닌 **동작하는 프로그램**으로 과제 요구를 충족하는 제출 방식",
        "",
    ]
    return "\n".join(lines)


def render_markdown(item: CatalogItem) -> str:
    """카탈로그 항목 하나의 프론트매터와 본문 마크다운을 만든다. 윈도우 프로그래밍1은 별도 형식을 쓴다."""
    if item.slug == "windows-programming-1":
        return render_windows_programming1_markdown(item)

    all_text = "\n\n".join(s.text for s in item.sources if s.text)
    bullets = summarize_bullets(all_text)
    study_narr = build_study_narrative(item) if item.type == "study" else None
    overview = study_narr["overview"] if study_narr else make_overview(item, bullets)
    fm_summary = item.summary

    progress_units = len(item.sources)
    fm_sources = [{"path": s.path, "unit": s.unit} for s in item.sources]

    lines = [
        "---",
        f"id: {item.id}",
        f"type: {item.type}",
        f"category: {item.category}",
        f'title: "{item.title}"',
        f"slug: {item.slug}",
        f'summary: "{fm_summary}"',
        f"tags: {json.dumps(item.tags, ensure_ascii=False)}",
        "progress:",
        f"  units: {progress_units}",
        f"  completed: {progress_units}",
        "sources:",
    ]
    for s in fm_sources:
        path = mask_assignment_privacy(s["path"]) if item.type == "assignment" else s["path"]
        lines.append(f"  - path: {path}")
        lines.append(f"    unit: \"{s['unit']}\"")
    lines.extend(["created_from: study_note_record_organization", "---", ""])

    lines.append(f"# {item.title}\n")
    lines.append("## 한눈에 보기\n")
    lines.append(overview + "\n")

    if item.type == "study" and study_narr:
        lines.append("## 무엇을 배웠는지\n")
        lines.append(study_narr["main"] + "\n\n")
        lines.append(study_narr["reflection"] + "\n\n")
        if study_narr["units"]:
            lines.append("## 단계별로 살보면\n")
            for unit, para in study_narr["units"]:
                lines.append(f"### {unit}\n")
                lines.append(para + "\n\n")
    elif item.type != "assignment":
        lines.append("## 핵심 요약\n")
        if bullets:
            for b in bullets:
                lines.append(f"- {b}")
        else:
            lines.append("- 원본 메모가 키워드 수준이거나 추출 텍스트가 비어 있습니다.")
        lines.append("")

    if item.type == "assignment":
        lines.append("## 내용 요약\n")
        summary_lines = build_assignment_content_summary(item, all_text)
        for para in summary_lines:
            lines.append(para + "\n")
        lines.append("")

    if item.type == "assignment":
        lines.append("## 배운 점 / 적용\n")
        lines.append(f"- {item.title} 과목 핵심 개념을 과제 답안·구현으로 정리")
        lines.append("- 제출 형식(문서/HTML/PDF/코드)에 맞춘 산출물 작성 경험")
        lines.append("")

    lines.append("## 원본 출처\n")
    lines.append("아래 링크를 클릭하면 원본·추출 텍스트 전체를 볼 수 있습니다.\n")
    for s in item.sources:
        label, href = source_link_target(s)
        if item.type == "assignment":
            label = mask_assignment_privacy(label)
            disp_path = mask_assignment_privacy(s.path)
            lines.append(f"- [{label}]({href}) ({s.unit}) — `{disp_path}`")
        else:
            lines.append(f"- [{label}]({href}) ({s.unit}) — `{s.path}`")
    lines.append("")

    return mask_secrets("\n".join(lines))


def main() -> None:
    """학습·과제 요약을 output에 쓰고 catalog.json과 index.md를 갱신한 뒤 정적 사이트 빌드를 호출한다."""
    STUDY_OUT.mkdir(parents=True, exist_ok=True)
    ASSIGN_OUT.mkdir(parents=True, exist_ok=True)
    EXTRACTED.mkdir(parents=True, exist_ok=True)

    study_items = build_study_catalog()
    assign_items = build_assignment_catalog()

    all_items = study_items + assign_items
    print(f"Study: {len(study_items)}, Assignment: {len(assign_items)}, Total: {len(all_items)}")

    for item in all_items:
        item.load_sources()

    expected_study = {f"{it.slug}.md" for it in study_items}
    expected_assign = {f"{it.slug}.md" for it in assign_items}
    for d, expected in ((STUDY_OUT, expected_study), (ASSIGN_OUT, expected_assign)):
        for old in d.glob("*.md"):
            if old.name not in expected:
                old.unlink()

    catalog_data = []
    for item in all_items:
        md = render_markdown(item)
        out_dir = STUDY_OUT if item.type == "study" else ASSIGN_OUT
        (out_dir / f"{item.slug}.md").write_text(md, encoding="utf-8")
        catalog_data.append(
            {
                "id": item.id,
                "type": item.type,
                "category": item.category,
                "title": item.title,
                "slug": item.slug,
                "summary": item.summary,
                "tags": item.tags,
                "output": f"output/{item.type}/{item.slug}.md",
                "sources": [{"path": s.path, "unit": s.unit} for s in item.sources],
            }
        )

    (OUT / "catalog.json").write_text(
        json.dumps({"items": catalog_data, "counts": {"study": len(study_items), "assignment": len(assign_items), "total": len(all_items)}}, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    # index.md
    idx = ["# 학습·과제 기록 인덱스\n", f"총 **{len(all_items)}**개 항목 (학습 {len(study_items)} + 과제 {len(assign_items)})\n"]
    idx.append("## 학습 (study)\n")
    for it in study_items:
        idx.append(f"- [{it.title}](study/{it.slug}.md) — {it.summary}")
    idx.append("\n## 과제 (assignment)\n")
    for it in assign_items:
        idx.append(f"- [{it.title}](assignment/{it.slug}.md) — {it.summary}")
    (OUT / "index.md").write_text("\n".join(idx), encoding="utf-8")
    print("Done.")
    try:
        import subprocess
        import sys

        script = ROOT / "scripts" / "build_static_site.py"
        if script.is_file():
            subprocess.run([sys.executable, str(script)], check=False)
    except OSError:
        pass


if __name__ == "__main__":
    main()
