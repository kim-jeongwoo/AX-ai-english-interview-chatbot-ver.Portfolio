"""
docs/questions/generated/*.json (Layer 1~4, 10개 카테고리)을 questions_pool 테이블에 적재한다.

1회성 관리 스크립트다 — 매번 기존 questions_pool 행을 전부 지우고 새로 채운다(재실행해도
question_id unique 제약에 걸리지 않도록). Layer 1/2는 "{category}_base.json"/"{category}_layer2.json",
Layer 3/4는 "{category}_layer3.json"/"{category}_layer4.json"에서 읽는다.

실행: backend/ 디렉토리에서 `python -m scripts.load_question_pool`
"""
import asyncio
import json
import sys
import time
from pathlib import Path
from typing import Iterator

BACKEND_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BACKEND_DIR))

from sqlalchemy import delete, func, insert, select  # noqa: E402

from database import AsyncSessionLocal, create_tables  # noqa: E402
from models.db_model import QuestionPool  # noqa: E402

GENERATED_DIR = BACKEND_DIR.parent / "docs" / "questions" / "generated"
CATEGORIES = [f"C{i:02d}" for i in range(1, 11)]
LAYER_FILE_SUFFIX = {1: "base", 2: "layer2", 3: "layer3", 4: "layer4"}

CHUNK_SIZE = 5000


def _iter_pool_rows() -> Iterator[dict]:
    for category in CATEGORIES:
        for layer, suffix in LAYER_FILE_SUFFIX.items():
            path = GENERATED_DIR / f"{category}_{suffix}.json"
            if not path.exists():
                raise FileNotFoundError(
                    f"생성된 질문 파일이 없습니다: {path}. 먼저 generate_base.py/generate_layer2.py/"
                    f"generate_layer3.py/generate_layer4.py로 {category}를 생성하세요."
                )
            data = json.loads(path.read_text(encoding="utf-8"))
            for q in data["questions"]:
                yield {
                    "question_id": q["id"],
                    "category": q["category"],
                    "cefr_level": q["cefr_level"],
                    "layer": layer,
                    "question_text": q["question_en"],
                    "axis_a_name": q.get("axis_a_name"),
                    "axis_a_value": q.get("axis_a_value"),
                    "axis_b_name": q.get("axis_b_name"),
                    "axis_b_value": q.get("axis_b_value"),
                    "topic_id": q.get("topic"),
                    "question_ko": q.get("question_ko"),
                    # Layer3/4는 "parent_id", Layer2는 "base_question_id" 필드에 원본
                    # 부모 ID를 담는다(generate_layer2/3/4.py 참고) — 지금까지 이 필드가
                    # 드랍되고 있었다. Layer1은 부모가 없어 둘 다 없고 None이 된다.
                    "parent_id": q.get("parent_id") or q.get("base_question_id"),
                }


async def load_pool() -> int:
    await create_tables()

    total = 0
    async with AsyncSessionLocal() as db:
        existing = (await db.execute(select(func.count()).select_from(QuestionPool))).scalar_one()
        if existing:
            print(f"기존 questions_pool {existing}건 삭제 후 재적재합니다.")
            await db.execute(delete(QuestionPool))
            await db.commit()

        chunk = []
        for row in _iter_pool_rows():
            chunk.append(row)
            if len(chunk) >= CHUNK_SIZE:
                await db.execute(insert(QuestionPool), chunk)
                await db.commit()
                total += len(chunk)
                print(f"  {total}건 적재...", flush=True)
                chunk = []
        if chunk:
            await db.execute(insert(QuestionPool), chunk)
            await db.commit()
            total += len(chunk)

    return total


if __name__ == "__main__":
    t0 = time.time()
    loaded = asyncio.run(load_pool())
    elapsed = time.time() - t0
    print(f"총 {loaded}건 적재 완료 ({elapsed:.1f}초, {loaded / elapsed:.0f}건/초)")
