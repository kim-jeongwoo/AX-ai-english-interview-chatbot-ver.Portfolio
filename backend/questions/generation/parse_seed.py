"""
docs/questions/interview-question-guide-part1.md, Part2.md 파싱.

두 파일은 "## Category N — 이름 (Q시작–Q끝)" 헤더 아래에 "### Qxx. 질문문" 헤더가 오고,
그 아래 "**A1 — Beginner**" ~ "**C2 — Mastery**" 6단계 CEFR 예시 답변이 순서대로 온다.
이 구조를 그대로 정규식으로 파싱해 60개 시드 질문을 구조화된 SeedQuestion 객체로 추출한다.

카테고리 번호 -> 카테고리 코드(C01~C10) 매핑은 QUESTION_RULES_v2.md의 카테고리 정의를 그대로 따른다.
"""
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List

GENERATION_DIR = Path(__file__).resolve().parent
BACKEND_DIR = GENERATION_DIR.parent.parent
DOCS_QUESTIONS_DIR = BACKEND_DIR.parent / "docs" / "questions"

PART1_PATH = DOCS_QUESTIONS_DIR / "interview-question-guide-part1.md"
PART2_PATH = DOCS_QUESTIONS_DIR / "interview-question-guide-part2.md"

CEFR_LEVELS = ["A1", "A2", "B1", "B2", "C1", "C2"]

# QUESTION_RULES_v2.md 3~11절 카테고리 순서와 동일 (Category N -> C0N)
CATEGORY_NUMBER_TO_CODE = {i: f"C{i:02d}" for i in range(1, 11)}

CATEGORY_HEADER_RE = re.compile(
    r"^## Category (\d+) — (.+?) \(Q\d+[–-]Q\d+\)\s*$", re.MULTILINE
)
QUESTION_HEADER_RE = re.compile(
    r"^### Q(\d+)\.\s*(.+?)\s*$", re.MULTILINE
)
LEVEL_HEADER_RE = re.compile(
    r"^\*\*(A1|A2|B1|B2|C1|C2)\s*—[^\n]*$", re.MULTILINE
)


@dataclass
class SeedQuestion:
    id: str  # "Q01" ~ "Q60"
    category: str  # "C01" ~ "C10"
    category_name: str
    question_text: str
    cefr_answers: Dict[str, str] = field(default_factory=dict)

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "category": self.category,
            "category_name": self.category_name,
            "question_text": self.question_text,
            "cefr_answers": dict(self.cefr_answers),
        }


def _split_category_blocks(text: str) -> List[tuple]:
    """(category_number, category_name, block_text) 목록을 반환한다."""
    matches = list(CATEGORY_HEADER_RE.finditer(text))
    blocks = []
    for i, m in enumerate(matches):
        start = m.end()
        end = matches[i + 1].start() if i + 1 < len(matches) else len(text)
        blocks.append((int(m.group(1)), m.group(2).strip(), text[start:end]))
    return blocks


def _split_question_blocks(category_block: str) -> List[tuple]:
    """(question_number, question_text, question_body) 목록을 반환한다."""
    matches = list(QUESTION_HEADER_RE.finditer(category_block))
    results = []
    for i, m in enumerate(matches):
        start = m.end()
        end = matches[i + 1].start() if i + 1 < len(matches) else len(category_block)
        results.append((int(m.group(1)), m.group(2).strip(), category_block[start:end]))
    return results


def _parse_cefr_answers(question_body: str) -> Dict[str, str]:
    matches = list(LEVEL_HEADER_RE.finditer(question_body))
    answers = {}
    for i, m in enumerate(matches):
        level = m.group(1)
        start = m.end()
        end = matches[i + 1].start() if i + 1 < len(matches) else len(question_body)
        raw = question_body[start:end]
        raw = raw.split("\n---", 1)[0]  # 다음 구분선 이전까지만 답변 본문으로 취급
        answers[level] = raw.strip()
    return answers


def parse_file(path: Path) -> List[SeedQuestion]:
    text = path.read_text(encoding="utf-8")
    seeds = []
    for cat_num, cat_name, cat_block in _split_category_blocks(text):
        category_code = CATEGORY_NUMBER_TO_CODE[cat_num]
        for q_num, q_text, q_body in _split_question_blocks(cat_block):
            seeds.append(
                SeedQuestion(
                    id=f"Q{q_num:02d}",
                    category=category_code,
                    category_name=cat_name,
                    question_text=q_text,
                    cefr_answers=_parse_cefr_answers(q_body),
                )
            )
    return seeds


def load_all_seed_questions() -> List[SeedQuestion]:
    """Part1 + Part2 전체 60개 시드 질문을 id(Q01~Q60) 순서로 정렬해 반환한다."""
    seeds = parse_file(PART1_PATH) + parse_file(PART2_PATH)
    seeds.sort(key=lambda s: int(s.id[1:]))
    return seeds


def load_seed_questions_by_category(category: str) -> List[SeedQuestion]:
    """특정 카테고리(예: "C04")에 속한 시드 질문만 반환한다."""
    return [s for s in load_all_seed_questions() if s.category == category]
