"""
한국어 조사(을/를, 이/가, 은/는, 와/과) 자동 선택.

원리: 한글 음절은 유니코드 0xAC00(가)~0xD7A3(힣) 범위에 완성형으로 배치되어 있고,
(코드값 - 0xAC00) % 28 == 0 이면 받침(종성)이 없는 음절이다 (28 = 종성 종류 수, 0번은 "없음").
받침 유무에 따라 조사 형태가 갈린다 (받침 있음 → 을/이/은/과, 받침 없음 → 를/가/는/와).

한글이 아닌 외래어(영문 약어, 숫자 등)는 표기가 아니라 발음의 마지막 소리로 받침 유무가
결정되므로, 유니코드 계산이 통하지 않는다. 이 경우를 위해 도메인에서 자주 쓰는 용어를
LOANWORD_FINAL_SOUND 테이블에 예외로 등록하고, 테이블에 없는 경우 마지막 알파벳/숫자
하나의 발음(알파벳 이름/숫자 읽기)으로 대체 판별한다.
"""

HANGUL_BASE = 0xAC00
HANGUL_LAST = 0xD7A3
JONGSEONG_COUNT = 28

# particle_type -> (받침 있음일 때 형태, 받침 없음일 때 형태)
PARTICLE_PAIRS = {
    "object": ("을", "를"),       # 을/를
    "subject": ("이", "가"),      # 이/가
    "topic": ("은", "는"),        # 은/는
    "conjunctive": ("과", "와"),  # 와/과
}

# 도메인에서 자주 등장하는 영문 약어/외래어의 발음상 마지막 소리 받침 유무.
# True = 받침 있음(종성 존재), False = 받침 없음(모음으로 끝남)
# 예: "LLM" -> "엘엘엠" (엠, ㅁ받침 있음) -> True
#     "AI"  -> "에이아이" (이, 받침 없음) -> False
LOANWORD_FINAL_SOUND = {
    "AI": False,      # 에이아이 -> 이
    "ML": True,       # 엠엘 -> 엘(ㄹ받침)
    "LLM": True,      # 엘엘엠 -> 엠(ㅁ받침)
    "RAG": True,      # 랙 -> ㄱ받침
    "API": False,     # 에이피아이 -> 이
    "KPI": False,     # 케이피아이 -> 이
    "ROI": False,     # 알오아이 -> 이
    "CI/CD": False,   # 씨아이씨디 -> 디
    "MVP": False,     # 엠브이피 -> 피
    "SaaS": False,    # 사스 -> 스
    "GPT": False,     # 지피티 -> 티
    "NLP": False,     # 엔엘피 -> 피
    "IT": False,      # 아이티 -> 티
    "HR": True,       # 에이치알 -> 알(ㄹ받침)
    "CFO": False,     # 씨에프오 -> 오
    "PM": True,       # 피엠 -> 엠(ㅁ받침)
    "QA": False,      # 큐에이 -> 에이
    "CI": False,      # 씨아이 -> 아이
    "CD": False,      # 씨디 -> 디
    "A/B": False,     # 에이비 -> 비
    "LG": False,      # 엘지 -> 지
    "CNS": False,     # 씨엔에스 -> 스
}

# 알파벳 한 글자의 한국어 이름(발음) 마지막 음절 받침 유무.
# 예: "L" -> "엘" (ㄹ받침, True), "A" -> "에이" (받침 없음, False)
LATIN_LETTER_FINAL_SOUND = {
    "A": False, "B": False, "C": False, "D": False, "E": False,
    "F": True,  "G": False, "H": False, "I": False, "J": False,
    "K": False, "L": True,  "M": True,  "N": True,  "O": False,
    "P": False, "Q": False, "R": True,  "S": False, "T": False,
    "U": False, "V": False, "W": False, "X": False, "Y": False,
    "Z": False,
}

# 숫자 한 글자의 한국어 읽기 마지막 음절 받침 유무.
# 0(영/공: ㅇ받침 있음), 1(일: ㄹ), 2(이: 없음), 3(삼: ㅁ), 4(사: 없음),
# 5(오: 없음), 6(육: ㄱ), 7(칠: ㄹ), 8(팔: ㄹ), 9(구: 없음)
DIGIT_FINAL_SOUND = {
    "0": True, "1": True, "2": False, "3": True, "4": False,
    "5": False, "6": True, "7": True, "8": True, "9": False,
}


def _is_hangul_syllable(ch: str) -> bool:
    return HANGUL_BASE <= ord(ch) <= HANGUL_LAST


def has_final_consonant(word: str) -> bool:
    """word의 마지막 글자를 기준으로 받침(종성) 유무를 판별한다.

    우선순위: 전체 단어 외래어 테이블 → 한글 유니코드 계산 → 마지막 글자 개별 판별(알파벳/숫자).
    어느 것도 해당하지 않으면 받침 없음(False)으로 간주한다 (가장 흔한 형태인 모음 종결 처리).
    """
    stripped = word.strip()
    if not stripped:
        return False

    if stripped.upper() in LOANWORD_FINAL_SOUND:
        return LOANWORD_FINAL_SOUND[stripped.upper()]

    last_char = stripped[-1]

    if _is_hangul_syllable(last_char):
        return (ord(last_char) - HANGUL_BASE) % JONGSEONG_COUNT != 0

    if last_char.isdigit():
        return DIGIT_FINAL_SOUND.get(last_char, False)

    if last_char.isalpha():
        return LATIN_LETTER_FINAL_SOUND.get(last_char.upper(), False)

    return False


def get_particle(word: str, particle_type: str) -> str:
    """word 뒤에 붙일 조사를 받침 유무에 따라 선택해 반환한다.

    particle_type: "object"(을/를), "subject"(이/가), "topic"(은/는), "conjunctive"(와/과)
    """
    if particle_type not in PARTICLE_PAIRS:
        raise ValueError(
            f"알 수 없는 particle_type: {particle_type!r}. "
            f"사용 가능: {list(PARTICLE_PAIRS)}"
        )

    consonant_form, vowel_form = PARTICLE_PAIRS[particle_type]
    return consonant_form if has_final_consonant(word) else vowel_form


def attach_particle(word: str, particle_type: str) -> str:
    """word에 적절한 조사를 붙인 문자열을 반환한다 (예: attach_particle('RAG', 'object') -> 'RAG를')."""
    return f"{word}{get_particle(word, particle_type)}"
