# 채점 골든셋 가이드 (Phase C — 채점 검증 체계)

> **목적**: 표본이 작고 개발 당사자만 검증해 온 채점 로직을, 팀 누구나 같은 기준으로
> 재검증할 수 있게 한다 (수현님 피드백 — 소표본·확증 편향 대응).
> STT를 우회해 텍스트를 직접 채점하므로 **STT 품질과 채점 품질을 분리 진단**할 수 있다.

## 구성

- 데이터: [`backend/tests/golden/golden_set.json`](../backend/tests/golden/golden_set.json) — 20케이스
  - 수준별: low(A1~A2) 5개 · mid(B1대) 5개 · high(B2~C2) 5개
  - 경계: 한국어 전용 / 한·영 혼용 / 극단적으로 짧은 답변 / 전문용어 다수 / 주제 이탈 각 1개
  - 각 케이스에 기대 등급 범위(`expected_min`~`expected_max`)와 라벨 근거(`rationale`)
- **테스트 픽스처 전용** — 서비스 DB에 시드하지 않는다.

## 실행 방법

```bash
cd backend

# 골든셋 전체 (3회 반복, 편차 측정) — 로컬 LLM(Ollama) 필요, 30분 이상 소요
python scripts/golden_eval.py --repeats 3 --out /tmp/golden-report.md

# 특정 케이스만 / 단일 텍스트 디버그 채점 (STT 우회)
python scripts/golden_eval.py --case edge-offtopic --repeats 1
python scripts/golden_eval.py --text "I like coding." --question "Why do you want to join us?"

# pytest 통합 (기본 스킵 — 명시 실행)
RUN_GOLDEN=1 pytest tests/test_golden_scoring.py -s
```

리포트에는 케이스별 기대 vs 실제 등급, 3회 반복 점수 편차(max−min), 불일치 케이스의
채점 근거(LLM 응답)가 포함된다.

## 운영 원칙 (중요)

1. **판정은 사람이 한다** — 골든셋 결과가 기대와 달라도 채점 로직이나 기대 라벨을
   결과에 맞춰 임의 수정해 통과시키지 않는다. 불일치는 근거와 함께 팀에 보고한다.
2. **라벨은 교차 리뷰 대상** — 현재 기대 라벨은 작성자(정우) 1인의 판단이다.
   확증 편향을 줄이려면 팀원(특히 채점 담당 수현님, 기준 설계 채원님)이 라벨의
   타당성을 독립적으로 검토해야 한다.
3. **케이스 추가 환영** — 실제 면접에서 관찰된 특이 답변은 익명화해서 골든셋에
   추가하는 것이 가장 가치 있다 (텍스트만, 개인정보 제거).

## 한계

- 합성/작성된 답변 20케이스는 소표본이다 — 경향 확인용이지 통계적 보증이 아니다.
- 로컬 LLM 채점의 비결정성 때문에 반복 간 점수 흔들림이 존재한다 (리포트의 편차 항목).
- 실사용 음성 데이터 기반 검증(STT 포함 end-to-end)은 별도 과제로 남아 있다.
