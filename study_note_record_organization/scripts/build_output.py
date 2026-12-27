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

from note_summaries import SUMMARIES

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


def source_disk_path(rel_path: str) -> Path:
    """카탈로그의 data/... 경로를 실제 원본 파일 위치로 바꾼다. 원본 폴더에 없으면 예전 위치를 쓴다."""
    rel = rel_path.replace("\\", "/")
    if rel.startswith("data/"):
        moved = DATA / rel[len("data/"):]
        if moved.exists():
            return moved
    return ROOT / rel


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
    p = source_disk_path(s.path)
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
        r"((?:지도|담당)\s*교수(?:\s|&nbsp;)*[:：](?:\s|&nbsp;)*)[^\s<&]+(?:\s*교수님)?",
        rf"\1{PROFESSOR_MASK}",
        text,
    )
    text = re.sub(
        r"((?:학(?:\s|&nbsp;)*번|수\s*강\s*번\s*호)(?:\s|&nbsp;)*[:：](?:\s|&nbsp;)*)\d+",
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
    """학습 단위를 서론, 본문, 부록 순으로 정렬하기 위한 키를 만든다."""
    if unit == "전체":
        return (0, 0)
    if "서론" in unit or "프롤로그" in unit:
        return (1, 0)
    nums = re.findall(r"\d+", unit)
    n = int(nums[0]) if nums else 99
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
            p = source_disk_path(s.path)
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
    "그래도 나아간다는 믿음": ("faith-forward", "인권·사회", ["human-rights", "society"], "book"),
    "꿈은 이루어진다": ("dreams-come-true", "정치·시사", ["politics"], "book"),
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


# 슬러그별 서지. 원본 노트 첫줄과 같이, 저자·출판사·읽거나 수강한 사실을 카드 앞에 둔다.
STUDY_CREDITS: dict[str, str] = {
    "korea-2027-hyper-personalization": (
        "이혜정 저자의 『한국 2027 트렌드 : 초개인화 시대의 서막』 - 북크크를 읽고 남긴 노트예요."
    ),
    "ai-agent-encyclopedia": (
        "김덕진 김아람 저자의 『AI 에이전트 트렌드&활용백과』 - 스마트북스를 읽고 남긴 노트예요."
    ),
    "doit-git-github": (
        "고경희 이고잉 저자의 『Do it! 5일 만에 끝내는 깃&깃허브 입문』 - 이지스퍼블리싱을 읽고 남긴 노트예요."
    ),
    "doit-android-kotlin": (
        "강성윤 저자의 『Do it! 깡샘의 안드로이드 앱 프로그래밍 with 코틀린』 - 이지스퍼블리싱을 읽고 남긴 노트예요."
    ),
    "doit-jump-python": (
        "박응용 저자의 『Do it! 점프 투 파이썬』 - 이지스퍼블리싱을 읽고 남긴 노트예요."
    ),
    "doit-first-algorithm": (
        "마쓰우라 겐이치로 쓰카사 유키 저자, 노은정 옮김의 『Do it! 첫 알고리즘』 - 이지스퍼블리싱을 읽고 남긴 노트예요."
    ),
    "doit-cursor-ai-intro": (
        "고경희 저자의 『Do it! 커서로 시작하는 AI 코딩 입문』 - 이지스퍼블리싱을 읽고 남긴 노트예요."
    ),
    "doit-html-css-js": (
        "고경희 저자의 『Do it! HTML+CSS+자바스크립트 웹 표준의 정석』 - 이지스퍼블리싱을 읽고 남긴 노트예요."
    ),
    "doit-nodejs": (
        "고경희 저자의 『Do it! Node.js 프로그래밍 입문』 - 이지스퍼블리싱을 읽고 남긴 노트예요."
    ),
    "doit-modern-javascript": (
        "고경희 저자의 『Do it! 모던 자바스크립트 프로그래밍의 정석』 - 이지스퍼블리싱을 읽고 남긴 노트예요."
    ),
    "ssamz-android": (
        "강사가 강성윤인 쌤즈 인강과 이지스퍼블리싱 책 『Do it! 깡샘의 안드로이드 앱 프로그래밍 with 코틀린』을 함께 보고 남긴 노트예요."
    ),
    "ui-design-programming": (
        "도카시키 마모루 저자, 이윤혜 옮김의 『안드로이드 애플리케이션 UI 디자인 & 프로그래밍』 - 정보문화사를 읽고 남긴 노트예요."
    ),
    "notion-first-steps": (
        "원정민 저자의 『가장 쉬운 독학 노션 첫걸음』 - 동양북스를 읽고 남긴 노트예요."
    ),
    "science-donga-323": (
        "과학동아 편집부 저자의 『과학동아 323호 AI 공정한가』 - 동아사이언스를 읽고 남긴 노트예요."
    ),
    "science-donga-40": (
        "과학동아 편집부 저자의 『과학동아 40주년 AI 특이점, 그후 40년』 - 동아사이언스를 읽고 남긴 노트예요."
    ),
    "faith-forward": (
        "서창록 저자의 『그래도 나아간다는 믿음』 - 북스톤을 읽고 남긴 노트예요."
    ),
    "dreams-come-true": (
        "홍준표 저자의 『꿈은 이루어진다』 - 실크로드를 읽고 남긴 노트예요."
    ),
    "korean-startups": (
        "임성준 저자의 『대기업을 이긴 한국의 스타트업』 - 호우야를 읽고 남긴 노트예요."
    ),
    "blog-10min": (
        "코예커플(김상준 강예진) 저자의 『된다! 블로그 10분 작성법』 - 이지스퍼블리싱을 읽고 남긴 노트예요."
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
        "빌 게이츠 저자, 안진환 옮김의 『소스 코드: 더 비기닝』 - 열린책들을 읽고 남긴 노트예요."
    ),
    "smartphone-ai-video": (
        "진한 보라색 저자의 『스마트폰으로 AI영상 제작』 - 작가와를 읽고 남긴 노트예요."
    ),
    "story-beats-spec": (
        "김정태 저자의 『스토리가 스펙을 이긴다』 - 웅진씽크빅(갤리온)을 읽고 남긴 노트예요."
    ),
    "vibe-coding-30-apps": (
        "박현규 저자의 『요즘 바이브 코딩 커서 AI 30가지 프로그램 만들기』 - 골든래빗을 읽고 남긴 노트예요."
    ),
    "politics-why": (
        "홍준표 저자의 『정치가 왜이래』 - 실크로드를 읽고 남긴 노트예요."
    ),
    "trend-korea-2027": (
        "김난도 저자의 『트렌드 코리아 2027』 - 미래의창을 읽고 남긴 노트예요."
    ),
    "cursor-ai-encyclopedia": (
        "서승완 저자의 『커서AI 트렌드&활용백과』 - 스마트북스를 읽고 남긴 노트예요."
    ),
    "coloso-vibe-coding": (
        "강사가 서승완인 콜로소 강의 『바이브 코딩』을 수강하며 남긴 노트예요. 강의는 커서 설치와 FTP 호스팅으로 시작합니다."
    ),
    "prompt-telling": (
        "로사장 저자의 『프롬프트 텔링』 - 필름을 읽고 남긴 노트예요."
    ),
    "physical-computing": (
        "노시훈 저자의 『피지컬 컴퓨팅 데이터 수집 및 처리』 - 작가와를 읽고 남긴 노트예요."
    ),
    "barobaro-vibe-coding": (
        "박현규 저자의 『바로바로 바이브 코딩 with 커서 AI』 - 골든래빗을 읽고 남긴 노트예요."
    ),
}


def note_summary_key(source: SourceRef) -> str:
    """원고의 notes에서 찾을 이름을 만든다. 같은 단위의 노트가 둘이면 영상·팁을 붙여 구분한다."""
    name = os.path.basename(source.path)
    if "영상노트" in name:
        return f"{source.unit} 영상"
    if " 팁 " in name:
        return f"{source.unit} 팁"
    return source.unit


def source_entry(item: CatalogItem, source: SourceRef) -> tuple[str, str, str]:
    """원본 링크에 쓸 이름, 주소, 표시용 경로를 돌려준다. 과제는 학번과 교수명을 가린다."""
    label, href = source_link_target(source)
    path = source.path
    if item.type == "assignment":
        label, path = mask_assignment_privacy(label), mask_assignment_privacy(path)
    return label, href, path


def render_note_table(item: CatalogItem, notes: dict[str, str]) -> list[str]:
    """노트마다 원본 링크와 핵심 내용을 한 줄씩 담은 표를 만든다. 원고에 없는 노트는 경고한다."""
    lines = ["## 노트별 요약", "", "노트 이름을 누르면 원본을 읽을 수 있습니다.", "", "| 노트 | 핵심 내용 |", "| --- | --- |"]
    for source in item.sources:
        key = note_summary_key(source)
        if key not in notes:
            print(f"[경고] {item.slug}: '{key}' 노트의 요약이 note_summaries.py에 없습니다.")
        label, href, _ = source_entry(item, source)
        lines.append(f'| [{key}]({href} "{label}") | {notes.get(key, "원본 노트에서 확인할 수 있습니다.")} |')
    lines.append("")
    return lines


def render_markdown(item: CatalogItem) -> str:
    """카탈로그 항목 하나의 프론트매터와 요약 본문을 만든다. 글은 note_summaries.py의 원고를 쓴다."""
    summary = SUMMARIES.get(item.slug, {})
    units = len(item.sources)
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
        f"  units: {units}",
        f"  completed: {units}",
        "sources:" if units else "sources: []",
    ]
    for source in item.sources:
        lines.append(f"  - path: {source_entry(item, source)[2]}")
        lines.append(f'    unit: "{source.unit}"')
    lines.extend(["created_from: study_note_record_organization", "---", "", f"# {item.title}", ""])

    lines.extend(["## 한눈에 보기", "", summary.get("lead", item.summary), ""])

    if summary.get("image"):
        src, alt, caption = summary["image"]
        lines.extend([f"![{alt}]({src})", "", f"*{caption}*", ""])

    if summary.get("points"):
        lines.extend(["## 핵심 정리" if item.type == "study" else "## 과제 내용", ""])
        lines.extend(f"- **{name}** — {text}" for name, text in summary["points"])
        lines.append("")

    if summary.get("notes"):
        lines.extend(render_note_table(item, summary["notes"]))

    if summary.get("thought"):
        lines.extend(["## 읽고 든 생각", "", summary["thought"], ""])

    credit = STUDY_CREDITS.get(item.slug)
    if credit or item.sources:
        lines.extend(["## 원본 출처", ""])
    if credit:
        lines.extend([credit, ""])
    for source in item.sources:
        label, href, _ = source_entry(item, source)
        lines.append(f"- [{label}]({href}) ({source.unit})")
    lines.append("")

    return mask_secrets("\n".join(lines))


def apply_summaries(items: list[CatalogItem]) -> None:
    """카드에 보이는 한 줄 요약을 원고의 문장으로 바꾼다. 원고가 없는 항목은 경고하고 기본 문구를 둔다."""
    for item in items:
        if item.slug in SUMMARIES:
            item.summary = SUMMARIES[item.slug]["one"]
        else:
            print(f"[경고] {item.slug}: note_summaries.py에 요약 원고가 없습니다.")


def main() -> None:
    """학습·과제 요약을 output에 쓰고 catalog.json과 index.md를 갱신한 뒤 정적 사이트 빌드를 호출한다."""
    STUDY_OUT.mkdir(parents=True, exist_ok=True)
    ASSIGN_OUT.mkdir(parents=True, exist_ok=True)
    EXTRACTED.mkdir(parents=True, exist_ok=True)

    study_items = build_study_catalog()
    assign_items = build_assignment_catalog()

    all_items = study_items + assign_items
    print(f"Study: {len(study_items)}, Assignment: {len(assign_items)}, Total: {len(all_items)}")

    apply_summaries(all_items)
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
