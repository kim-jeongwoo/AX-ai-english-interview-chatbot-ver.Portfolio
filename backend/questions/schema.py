from typing import List, Optional
from pydantic import BaseModel


class QuestionItem(BaseModel):
    part: str
    questionEN: str
    questionKR: str
    docRef: Optional[str] = None
    pinnedSlot: Optional[int] = None


class QuestionsConfig(BaseModel):
    questions: List[QuestionItem]
    interviewCount: int = 6
    maxFollowupsPerInterview: int = 3


class QuestionsConfigUpdate(BaseModel):
    questions: List[QuestionItem]
    interviewCount: Optional[int] = None
    maxFollowupsPerInterview: Optional[int] = None
    # min~max 범위 설정 (Phase 3): 공통질문 수는 세션 시작 시 범위 내에서 고정,
    # 꼬리질문 수는 답변에 따라 범위 내 유동
    commonQuestionsMin: Optional[int] = None
    commonQuestionsMax: Optional[int] = None
    followupsPerQuestionMin: Optional[int] = None
    followupsPerQuestionMax: Optional[int] = None
    # 합격 컷 점수 (총점이 이 값 이상이면 합격)
    passingScore: Optional[int] = None
