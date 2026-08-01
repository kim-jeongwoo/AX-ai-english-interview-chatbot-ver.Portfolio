# 연계 기업 납품용 스타일 가이드

> 출처: partner-company.com/kr 분석 기반 | 2025.06.27

---

## 빠른 참고 프롬프트

```
연계 기업 납품 UI를 제작합니다.
- Primary 컬러: #A50034 (LG Red) — CTA, 강조에만 사용
- 배경/텍스트: #1A1A1A (딥블랙), #FFFFFF, #F5F5F5
- 폰트: 한글 'Noto Sans KR', 영문/숫자 'Inter' (fallback: Pretendard, 'Malgun Gothic')
- 스타일: 다크 헤더 + 라이트 콘텐츠 + 레드 CTA, 모서리 border-radius 4px 이하, 여백 넉넉히
- B2B 전문기업 톤: 심플하고 단정하게, 소비자 앱처럼 둥글게 만들지 않기
```

---

## 1. 컬러 시스템

### Primary — 브랜드 핵심 3색

| 이름 | HEX | 용도 |
|------|-----|------|
| 연계 기업 Red | `#A50034` | Primary 버튼, 강조 포인트, 아이콘 accent |
| Deep Black | `#1A1A1A` | Header 배경, 본문 제목, 강한 텍스트 |
| White | `#FFFFFF` | 페이지 배경, 카드 표면, 텍스트 on dark |

> **원칙:** 레드(`#A50034`)는 CTA 버튼 1개와 핵심 강조에만 집중 사용. 여러 곳에 분산하면 브랜드 임팩트가 희석됨.

---

### LG Red 명도 스케일

| 단계 | HEX | 용도 |
|------|-----|------|
| Red 50 (Tint) | `#FDEAF0` | 호버 배경, 선택 항목 하이라이트 |
| Red 200 | `#F5A8BE` | 비활성 강조, 보조 장식 |
| Red 400 | `#D4306A` | 중간 강조 |
| Red 600 ★ | `#A50034` | **메인 브랜드 컬러** |
| Red 800 | `#6E0023` | 호버 시 어두운 버튼 상태 |
| Red 900 | `#3D0012` | 눌림(Active) 상태 |

---

### UI 서브 컬러

| 이름 | HEX | 용도 |
|------|-----|------|
| Surface Gray | `#F5F5F5` | 페이지 배경, 카드 배경 |
| Border Gray | `#E0E0E0` | 구분선, 테두리 |
| Text Secondary | `#6B6B6B` | 보조 텍스트, 캡션 |
| Red Tint | `#FDEAF0` | 강조 배경, hover 상태 |

---

### Semantic 상태 컬러

| 이름 | HEX | 용도 |
|------|-----|------|
| Success Green | `#00A651` | 완료, 정상, 재고 있음 |
| Warning Orange | `#FF6B00` | 경고, 주의 (레드 대신 사용해 충돌 방지) |
| Info Blue | `#0057A8` | 링크, 정보성 배지 |

> **주의:** 에러/경고에 `#A50034`를 쓰지 않는다. 레드는 브랜드 컬러로만 남겨두고, 경고는 오렌지, 에러는 별도 다크 레드로 구분.

---

## 2. 타이포그래피

### 폰트 패밀리

#### 한글 — Noto Sans KR (Primary)
```css
font-family: 'Noto Sans KR', sans-serif;
```
- 출처: Google Fonts (무료)
- 사용 위치: 모든 한글 UI, 본문, 제목
- 사용 웨이트: 300 / 400 / 500 / 700

#### 영문·숫자 — Inter (Primary)
```css
font-family: 'Inter', sans-serif;
```
- 출처: Google Fonts (무료)
- 사용 위치: 영문 텍스트, 숫자 데이터, 코드성 정보
- 사용 웨이트: 300 / 400 / 500 / 600 / 700

#### 통합 스택 (권장)
```css
font-family: 'Inter', 'Noto Sans KR', 'Apple SD Gothic Neo', 'Malgun Gothic', sans-serif;
```

#### 폐쇄망·오프라인 환경 대안
```css
font-family: 'Pretendard', 'Apple SD Gothic Neo', 'Malgun Gothic', sans-serif;
```
> 내부 인트라넷, 폐쇄망 납품 시 웹폰트 로딩이 불가할 수 있으므로 **Pretendard**를 로컬 설치해 사용 권장.  
> LG 계열 전용서체(LG Smart / LG EI)는 외부 납품 시 사용 불가.

---

### 타입 스케일

| 단계 | 크기 | 웨이트 | 자간 | 용도 |
|------|------|--------|------|------|
| Hero / D1 | 36px | 700 | -0.02em | 메인 히어로 문구 |
| H1 | 26px | 700 | -0.01em | 섹션 대제목 |
| H2 | 20px | 600 | 0 | 소제목, 카드 헤더 |
| H3 | 16px | 600 | 0 | 컴포넌트 타이틀 |
| Body | 14px | 400 | 0 | 본문, 설명 텍스트 |
| Caption | 12px | 400 | 0 | 날짜, 태그, 부가 정보 |

```css
/* Hero */
font-size: 36px; font-weight: 700; letter-spacing: -0.02em; line-height: 1.2;

/* H1 */
font-size: 26px; font-weight: 700; letter-spacing: -0.01em; line-height: 1.3;

/* H2 */
font-size: 20px; font-weight: 600; line-height: 1.4;

/* Body */
font-size: 14px; font-weight: 400; line-height: 1.7;

/* Caption */
font-size: 12px; font-weight: 400; color: #6B6B6B; line-height: 1.5;
```

---

## 3. 전반적인 스타일

### 핵심 구조 — 3단 레이어

```
┌──────────────────────────────┐
│  Header  #1A1A1A (Dark)      │  ← 로고, 네비게이션, 흰 텍스트
├──────────────────────────────┤
│  Content  #FFFFFF / #F5F5F5  │  ← 서비스 카드, 본문, 이미지
├──────────────────────────────┤
│  CTA Button  #A50034 (Red)   │  ← 문의하기, 자세히 보기
└──────────────────────────────┘
```

---

### 레이아웃 & 여백

```css
/* 페이지 최대 너비 */
max-width: 1280px;
margin: 0 auto;
padding: 0 40px;

/* 섹션 간격 */
section { padding: 80px 0; }

/* 카드 내부 패딩 */
.card { padding: 24px 28px; }

/* 그리드 */
display: grid;
grid-template-columns: repeat(3, 1fr);
gap: 20px;
```

---

### Border Radius — Sharp Edge 원칙

```css
/* 버튼 */
border-radius: 4px;

/* 카드 */
border-radius: 6px;

/* 배지/태그 */
border-radius: 3px;

/* 인풋 */
border-radius: 4px;
```

> B2B 전문기업 이미지 유지. 소비자 앱처럼 12px 이상 크게 둥글게 하지 않는다.

---

### 버튼 스타일

```css
/* Primary Button */
.btn-primary {
  background: #A50034;
  color: #FFFFFF;
  border: none;
  border-radius: 4px;
  padding: 10px 24px;
  font-size: 14px;
  font-weight: 600;
  cursor: pointer;
}
.btn-primary:hover { background: #6E0023; }
.btn-primary:active { background: #3D0012; }

/* Outline Button */
.btn-outline {
  background: transparent;
  color: #1A1A1A;
  border: 1.5px solid #1A1A1A;
  border-radius: 4px;
  padding: 10px 24px;
  font-size: 14px;
  font-weight: 600;
}

/* Ghost (Red Outline) */
.btn-ghost {
  background: transparent;
  color: #A50034;
  border: 1.5px solid #A50034;
  border-radius: 4px;
  padding: 10px 24px;
  font-size: 14px;
  font-weight: 600;
}
```

---

### 카드 스타일

```css
.service-card {
  background: #FFFFFF;
  border: 0.5px solid #E0E0E0;
  border-radius: 6px;
  padding: 24px 28px;
  position: relative;
  overflow: hidden;
}

/* 좌측 레드 액센트 바 — 연계 기업 시그니처 */
.service-card::before {
  content: '';
  position: absolute;
  top: 0; left: 0;
  width: 3px; height: 100%;
  background: #A50034;
}
```

---

### 네비게이션

```css
.nav {
  background: #1A1A1A;
  height: 60px;
  display: flex;
  align-items: center;
  padding: 0 40px;
}

.nav-link {
  color: rgba(255, 255, 255, 0.7);
  font-size: 14px;
  font-weight: 400;
  text-decoration: none;
}
.nav-link:hover,
.nav-link.active {
  color: #FFFFFF;
  font-weight: 600;
}

.nav-cta {
  background: #A50034;
  color: #FFFFFF;
  border: none;
  border-radius: 3px;
  padding: 7px 18px;
  font-size: 13px;
  font-weight: 600;
  margin-left: auto;
}
```

---

### 배지 & 태그

```css
/* Red (카테고리 강조) */
.badge-red   { background: #FDEAF0; color: #A50034; }

/* Dark (주요 키워드) */
.badge-dark  { background: #1A1A1A; color: #FFFFFF; }

/* Gray (일반 태그) */
.badge-gray  { background: #F5F5F5; color: #555; border: 0.5px solid #E0E0E0; }

/* Outline */
.badge-outline { background: transparent; color: #A50034; border: 1px solid #A50034; }

/* 공통 */
.badge {
  padding: 4px 12px;
  border-radius: 3px;
  font-size: 11px;
  font-weight: 600;
  letter-spacing: 0.04em;
}
```

---

### 디자인 원칙 요약

| 원칙 | 내용 |
|------|------|
| **Simple & Bold** | 여백 넉넉히. 레드 강조는 한 곳만. 복잡함 제거. |
| **Sharp Edge** | 모서리 4px 이하. 날카롭고 단정한 B2B 느낌 유지. |
| **Dark Header** | `#1A1A1A` 헤더 + 흰 콘텐츠 + 레드 CTA 3단 구조. |
| **레드 절제** | `#A50034`는 페이지당 1~2개 포인트에만. 남발 금지. |
| **폰트 혼용 금지** | 한/영 폰트 패밀리 외 다른 폰트 추가 금지. |

---

## 4. CSS 변수 정의 (토큰)

```css
:root {
  /* Brand */
  --color-primary:       #A50034;
  --color-primary-hover: #6E0023;
  --color-primary-active:#3D0012;
  --color-primary-tint:  #FDEAF0;

  /* Neutral */
  --color-black:         #1A1A1A;
  --color-white:         #FFFFFF;
  --color-surface:       #F5F5F5;
  --color-border:        #E0E0E0;
  --color-text-primary:  #1A1A1A;
  --color-text-secondary:#6B6B6B;

  /* Semantic */
  --color-success:       #00A651;
  --color-warning:       #FF6B00;
  --color-info:          #0057A8;

  /* Typography */
  --font-kr:   'Noto Sans KR', 'Apple SD Gothic Neo', 'Malgun Gothic', sans-serif;
  --font-en:   'Inter', sans-serif;
  --font-main: 'Inter', 'Noto Sans KR', 'Apple SD Gothic Neo', 'Malgun Gothic', sans-serif;

  /* Radius */
  --radius-btn:  4px;
  --radius-card: 6px;
  --radius-badge:3px;

  /* Spacing */
  --space-xs:  8px;
  --space-sm:  16px;
  --space-md:  24px;
  --space-lg:  40px;
  --space-xl:  80px;
}
```

---

*연계 기업 납품용 스타일 가이드 — partner-company.com/kr 분석 기반*
