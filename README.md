# 선물 실패 방지 처방전 (Gift Rx)

**GenRank 2027 개발·영상 공모전 — 개발 트랙 출품작 (참가 번호 0712)**

- **배포 주소**: https://genrank-gift-rx.pages.dev
- **대표 결과 데모**: https://genrank-gift-rx.pages.dev/result/?s=parents-birthday&b=5-10&c=taste
- **선물 지뢰 검사**: https://genrank-gift-rx.pages.dev/mine/?q=건강식품&s=holiday-gift&b=5-10
- **소스 저장소**: https://github.com/joh729627-code/genrank-gift-rx
- **업데이트**: 2026-12-27 (v3)

> 선물, 실패하기 전에 처방받으세요.
> 상대와 상황만 고르면, 피해야 할 선물과 안전한 대안을 알려드립니다.

### 📱 실제 동작 화면 (390px 모바일 · 2026-12-27 캡처 · `docs/screenshots/`)

| 입력 (홈 첫 화면) | 결과 (처방전) | 저장 (PNG 저장 완료) |
|---|---|---|
| ![입력](docs/screenshots/v3-mobile-390-01-input.png) | ![결과](docs/screenshots/v3-mobile-390-02-result.png) | ![저장](docs/screenshots/v3-mobile-390-03-save.png) |

**같은 예산(5~10만원) · 다른 조건 → 다른 결과 비교** (조건 A 부모님 생신·취향 모름 No.019 ↔ 조건 B 연인 생일·부담스러움 No.128)

![같은 예산 다른 조건 비교](docs/screenshots/v3-compare-same-budget-different-conditions.png)

| 조건 A | 조건 B |
|---|---|
| ![비교 A](docs/screenshots/v3-compare-a-parents-5-10-taste.png) | ![비교 B](docs/screenshots/v3-compare-b-lovers-5-10-burden.png) |

**선물 지뢰 검사** — “설 앞두고 부모님 선물 · 건강식품 조심스러움” (문구 클릭 → 즉시 판정) · “이 선물은 왜 위험할까” 카드 PNG

| 지뢰 검사 화면 (390px) | 카드 PNG (1080×1350) |
|---|---|
| ![지뢰 검사](docs/screenshots/v3-mine-check-390.png) | ![지뢰 검사 카드](docs/screenshots/v3-mine-card.png) |

| 내 선물 처방전 PNG | 기념일 수첩 · 상단 D-day 배너 |
|---|---|
| ![공유 카드](docs/screenshots/v3-share-card.png) | ![수첩·배너](docs/screenshots/v3-notebook-banner-390.png) |

| 데스크톱 1280 홈 | 데스크톱 1280 결과 | 데스크톱 1280 지뢰 검사 |
|---|---|---|
| ![데스크톱 홈](docs/screenshots/v3-desktop-1280-home.png) | ![데스크톱 결과](docs/screenshots/v3-desktop-1280-result.png) | ![데스크톱 지뢰 검사](docs/screenshots/v3-desktop-1280-mine.png) |

> 모든 스크린샷은 Playwright(Chromium)로 로컬·배포본을 **실제 클릭 조작**해 캡처했습니다(합성·편집 없음). 지뢰 검사·공유 카드 PNG는 앱의 저장 버튼으로 실제 다운로드된 파일입니다.

받는 분(7종) · 상황(13종) · 예산(6구간) · 가장 피하고 싶은 실패(5종)를 고르면,
GenRank.com 한국 지수(2026-12-20 주, 방법론 v7.2)를 근거로

1. **① 실패 위험 판정** — 걱정 유형·예산 불확실성·금지 품목 위험 태그로 계산한 참고 지수(100점)와 ‘높음/보통/낮음’
2. **② 피해야 할 선물 — 금지 목록** — 규칙 근거(취향·사이즈·고가·내구재…) + GenRank 데이터(카테고리 1위 브랜드·4주 언급률·브랜드 수) + 참고 가격대 + GenRank 카테고리 링크
3. **③ 안전한 처방 대안 3안** — 카드마다 ‘AI 6곳 중 ○곳 언급 · 측정 주 2026-12-20 · 출처 GenRank.com’ 배지와 브랜드·카테고리·질문 페이지 **직접 링크**, 4주 언급률·주간 지수·공동 언급·소비자 질문 근거
4. **④ 건네는 말** — 카드에 적기 좋은 짧은 문구
5. **⑤ 주문 마감일 계산기 · 캘린더 알림 · D-day** — 받을 날짜 → 주말·공휴일(2027년 월력요항) 제외 주문 마감일 역산, 기념일 저장(localStorage D-day), 기념일 2주 전 알림 + 현재 처방 URL이 담긴 `.ics` 파일
6. **⑥ 구매 전 체크리스트** (브라우저에 체크 상태 저장) · **⑦ 내 선물 처방전 PNG 저장 / 결과 링크·텍스트 복사·공유 / 예산 맞는 네이버 쇼핑·쿠팡 검색 링크 / 다른 상황 다시 진단** (다음 행동 3종 고정 바)
7. **⑧ 이 처방의 근거**(질문 원문·출처·측정 주·모델 6곳)

을 처방합니다. 은사·직장동료(공직자등) 선물에는 **청탁금지법(김영란법) 기준 배지와 유의사항**(선물 1회 5만원 이하, 농수산물 15만원·설·추석 30만원 — 2024.8.27. 시행령 개정 기준)을 함께 붙입니다.

### v3 고도화 (2026-12-27 · 2차 AI 심사 50.4/80의 감점 항목 반영)

2차 심사에서 크게 깎인 **독창성 ‘알리고 싶을 만큼 새롭다’ 0/5 · 디자인 ‘휴대폰 완성도’ 0/5(화면 증거 부족) · ’다시 찾아올 이유’ 0.8/5 · ’구체적 이용자·순간’ 0.5/3 · ’데모 결과가 증거에 안 보임’ 1.5/3 · 콘텐츠 깊이 7.2/15**를 겨냥해 v3에서 다음을 더했습니다(API 추가 호출 0건 · 지출 0원).

1. **선물 지뢰 검사 모드 (`/mine/`)** — 사려는 선물(키워드 56카테고리 별칭 매칭 또는 카테고리 직접 선택) + 관계·상황·예산을 넣으면 **괜찮음 / 주의 / 피하기** 3단계 판정, 이유, **GenRank 데이터 기반 대체 처방 3안**을 제시합니다. 결과는 **‘이 선물은 왜 위험할까’ 한 장 카드(1080×1350 PNG)**로 저장됩니다. **알레르기·건강 관련 항목은 ‘안전 보장’이 아닌 ‘확인 필요’**로 명시합니다. 기념일 수첩에 저장한 지난 선물과 겹치면 경고합니다.
2. **기념일 수첩 — 기기 내 저장(localStorage)** — 로그인 없이 **별명·기념일·취향 메모·지난 선물**을 브라우저에만 저장(항목별 삭제 / 전체 초기화 2회 확인). 재방문 시 화면 상단에 **`D-14 · 작년 선물과 겹치지 않게`** 알림 바로가기가 뜨고, 결과 화면에도 지난 선물 겹침 알림을 띄웁니다.
3. **구체적 이용자·순간 원클릭 예시 버튼 6개** — 첫 화면 상단에 `내일이 동료 송별회 · 2만원 · 취향 모름`, `설 앞두고 부모님 선물 · 건강식품 조심스러움` 등 실제 상황 버튼을 배치해 **클릭 한 번으로 조건이 채워진 결과/지뢰 검사**로 이동합니다.
4. **추천 카드마다 근거 3종 고정** — 각 카드에 **맞는 이유(관계·상황·예산) / 피해야 할 경우(제외 조건) / 실패 방지 체크(주문 마감일·포장/메시지 카드·교환 가능 여부)** 블록을 고정 표시합니다(정적 상황 페이지·JS 결과 화면 모두).
5. **검색 질문형 FAQ 12개 (`/faq/`)** — 2~3문장 답변 + 관련 상황·카테고리·처방 내부 링크(FAQPage JSON-LD).
6. **상황별 처방 사례 6개 (`/cases/`)** — 직장 상사 / 부모님 / 연인 / 친구 집들이 / 출산·육아 가정 / 취향 모르는 상대. **모두 `예시`로 명시한 가상 시나리오**(실제 후기처럼 쓰지 않음).
7. **방법론·한계 안내 보강 (`/about/#methodology`)** — 추천 기준, GenRank 출처/측정 주(2026-12-20), 가격·재고 변동 고지, 판매처 최종 확인, 건강·알레르기 고지, **업데이트 날짜(2026-12-27)**.

### v2 고도화 (2026-12-26 · 1차 AI 심사 40.1/80 반영)

- **버그 수정**: ① ‘예산 미정’이면 참고 가격대 상한 **30만원 이내** 카테고리를 우선해 안마의자(바디프랜드 300만원대)·명품 주얼리 같은 고가품이 추천 3안에 나오지 않습니다(실패 위험·금지 목록에는 위험 근거로 남습니다). ② 모바일(390×844) **첫 화면 상단에서 바로 진단 시작** — 히어로를 압축하고 데스크톱 전용 처방전 예시(슬립)는 모바일에서 숨겼습니다.
- **의외의 선물 데이터 팩트 4개**(홈): 105개 선물 카테고리·40,773개 브랜드·954개 질문(active 709) 스냅샷에서 빌드 타임에 직접 계산 — ‘선물’ 질문 14/709(2.0%), 대표 브랜드 4주 언급률 11.5%↔96.2%(8.4배), 이번 주 최대 상승 BOOCCE +5계단, AI 6곳 모두 언급 18.5%. 모두 GenRank.com 근거 링크 포함.
- **결과 첫 화면 = 실패 위험 판정 + 금지 목록**(규칙·데이터 근거), **청탁금지법 배지**, **주문 마감일 역산 계산기**, **`.ics` 캘린더(2주 전 알림·처방 URL)**, **D-day·최근 처방(localStorage)**, **다음 행동 3종 고정 바**, **3안 카드 내부 GenRank 배지·직접 링크**.
- 스냅샷·API 호출은 추가하지 않았습니다(기존 스냅샷 재사용, 지출 0원).

- 배포: https://genrank-gift-rx.pages.dev (Cloudflare Pages, 정적 HTML `dist/` — 서버 런타임 의존성 없음)
- 스냅샷 측정 주: **2026-12-20** (한국 지수) · 스냅샷 생성 2026-12-25 · 방법론 **7.2**
- 출처: **GenRank.com** — 모든 결과·상세 화면에 `출처: GenRank.com`, 측정 주, 해당 GenRank 카테고리/브랜드/질문 페이지 링크를 표시합니다.

---

## 1. 무엇이 다른가 (기존 '순위표'가 아닌 이유)

- 순위표·대시보드·AI별 비교·챗봇이 아니라 **선물 결정과 행동**을 만드는 도구입니다.
  받는 사람·상황·예산·걱정이라는 GenRank에 없는 축을 데이터 위에 씌워, 카테고리 순서와 처방 브랜드·피해야 할 선물·건네는 말·체크리스트·공유 카드를 계산합니다.
- GenRank 주간 지수에서 **각 카테고리 상위 3곳 안에 오른 브랜드**만 사용하고, 순위는 “AI 6곳에 같은 질문을 했을 때 답변에 가장 많이 언급된 브랜드”라는 뜻으로만 표기합니다. 품질·판매량 순위나 GenRank의 보증이 아닙니다.
- 가격은 GenRank API에 없으므로 **단정하지 않습니다**. 예산은 ⑴ 가격 상한/구간이 들어간 **active 질문**과 ⑵ 서비스 자체의 **참고 가격대 가이드**(GenRank 데이터 아님을 화면에 명시)로만 안내하고, 체크리스트 첫 항목이 “최종 가격은 구매처에서 확인”입니다.
- **retired 질문은 어디에도 쓰지 않습니다** (전부 active 질문만 사용).

## 2. 실행·빌드 방법

필요: Python 3.10+ (빌드 의존 패키지 없음 · 선택: OG 이미지용 Pillow + 한글 폰트)

```bash
git clone https://github.com/joh729627-code/genrank-gift-rx.git
cd genrank-gift-rx

# 1) (스냅샷은 저장소에 포함) 새 주 측정으로 갱신할 때만 — GENRANK_API_KEY 환경변수 필요
export GENRANK_API_KEY="발급받은_API_키"
python3 scripts/fetch_snapshot.py              # 브랜드 overview 167건 (없는 것만)
python3 scripts/fetch_snapshot.py --refresh-base  # 카테고리·질문·모델·runs 갱신

# 2) 정적 사이트 빌드 → dist/
python3 scripts/build_site.py                      # OG 이미지 포함
python3 scripts/build_site.py --no-og              # 빠른 빌드
python3 scripts/build_site.py --site-url https://your-domain.example   # canonical / og:url / sitemap 도메인 지정

# 3) 로컬 미리보기
python3 -m http.server 8000 --directory dist       # http://localhost:8000/
```

- `scripts/config.py` — 수령인·상황·예산·걱정·카테고리 참고 가이드 + v3 설정(지뢰 검사 별칭·건강 고지, 원클릭 예시, FAQ 12, 사례 6)
- `scripts/dataset.py` — 스냅샷 → 브랜드/카테고리/질문 레코드 + (13 상황 × 6 예산 × 5 걱정 = **390개 처방전**) 계산. v3에서 카드마다 `fitWhy`(맞는 이유)·`avoidIf`(피해야 할 경우)·`failCheck`(실패 방지 체크) 생성
- `scripts/build_site.py` — HTML 557쪽 + OG 이미지 + sitemap + robots 생성 (`/mine/`, `/faq/`, `/cases/`, `/about/#methodology` 포함)
- `static/assets/styles.css`, `static/assets/app.js` — 디자인·진단 마법사·결과 렌더·공유 카드(Canvas)·**지뢰 검사 판정·‘이 선물은 왜 위험할까’ 카드(Canvas)·기념일 수첩·상단 D-day 배너**
- `docs/screenshots/` — v3 실증 스크린샷(390 모바일 입력→결과→저장, 같은 예산 다른 조건 비교 2장+합성, 지뢰 검사, 카드 PNG, 데스크톱 1280)
- `data/snapshot/` — API 응답 스냅샷(카테고리, 질문 105카테고리 중 페르소나 풀 56곳, 브랜드 overview 167건, models, runs) · 키 없음
- `dist/` — 빌드 산출물(.gitignore 대상)

### 빌드 산출물

| 종류 | 경로 | 수 |
|---|---|---|
| 메인(진단 마법사) | `/` | 1 |
| 결과 화면 셸(상태는 쿼리로 복원) | `/result/?s={상황}&b={예산}&c={걱정}` | 1 |
| 상황별 SEO 랜딩 | `/situations/{slug}/` (예: `/situations/parents-birthday/`) | 13 + 목록 1 |
| 선물 지뢰 검사 (v3) | `/mine/` (쿼리 `?q=향수&s=lovers-birthday&b=5-10&c=taste`) | 1 |
| FAQ 12 (v3) | `/faq/` (FAQPage JSON-LD) | 1 |
| 상황별 처방 사례 6 (v3) | `/cases/` (예시 명시) | 1 |
| 카테고리 상세 | `/c/{key}/` (예: `/c/products-food-tea/`) | 56 + 목록 1 |
| 브랜드 상세 | `/brand/{slug}/` (예: `/brand/osulloc/`) | 167 |
| 질문 상세 | `/q/{slug}/` (예: `/q/food-tea-best-gift-set/`) | 313 |
| 소개·방법론 | `/about/` | 1 |
| 404 · sitemap · robots | `/404.html`, `/sitemap.xml`, `/robots.txt` | — |

모든 페이지 고유 `<title>`·`<meta name="description">`·Open Graph(`og:title/description/image/url`)·canonical을 가지며 `noindex`는 쓰지 않습니다.
`og:image`는 1200×630 PNG(기본 1 + 상황 13 + 카테고리 56)이며, 브랜드·질문 페이지는 해당 카테고리 이미지를 씁니다.

## 3. 사용한 GenRank API v2 경로

Base: `https://www.genrank.com/api/v2` · 인증 `Authorization: Bearer <GENRANK_API_KEY>`(서버/빌드 타임 전용, 브라우저에 노출 안 함) · 모두 GET

| 경로 | 용도 | 스냅샷 |
|---|---|---|
| `GET /categories?language=ko&limit=1000` | 카테고리 622개 + `leaders`(상위 3 브랜드 id/slug/score) | `data/snapshot/categories.json` |
| `GET /categories/{key}/questions?language=ko&limit=200` | 질문 원문·intent·status (페르소나 풀 56카테고리, active 405개) | `data/snapshot/questions/{key}.json` |
| `GET /entities/{id}/overview?language=ko` | 브랜드 167곳: 4주 언급률/시도·언급, 카테고리 순위, 4주 추세, 주요 질문(표면별 언급), 공동 언급, 인용 출처 | `data/snapshot/overviews/{id}.json` |
| `GET /models?language=ko` | 측정 표면 6곳·가중치 | `data/snapshot/models.json` |
| `GET /runs?language=ko&weeks=6` | 최신 완료 주 확인(2026-12-20) | `data/snapshot/runs.json` |
| `GET /methodology?language=ko` | 방법론 버전 표기 | `data/snapshot/methodology.json` |

- **이번 작업에서 추가로 쓴 호출**: 위 overview 167건 (+ `--refresh-base` 시 카테고리·질문·모델·runs). 이미 조사 단계에서 받아 둔 `categories.json`·`questions/*.json`·`models.json`·`runs.json`은 **재사용**했습니다. 하루 한도(1,000건) 안에서 끝났고(이날 약 285건 사용), 일요일(주간 측정일)에는 스냅샷 갱신을 돌리지 마세요(일요일 한도 100건/일).
- **갱신 주기**: GenRank 한국 지수는 매주 일요일 00:00 KST 시작 주로 확정됩니다. 주 1회(월~토) `fetch_snapshot.py --refresh-base` → `build_site.py` → 재배포. 스냅샷이 없으면 건너뛰고(재개 가능), 429는 `Retry-After`만큼 쉬고 재시도합니다.
- API 응답은 `Cache-Control: private`이고 **CORS가 없어** 브라우저에서 직접 부를 수 없습니다 → 빌드 타임 스냅샷으로 JSON 번들(`/assets/gift-data.json`)에 넣어 정적 배포합니다.

## 4. 처방 로직 (결정적·투명)

1. **후보**: 수령인 7종 × 선물 카테고리 56개 (`config.PERSONAS`). 각 카테고리의 대표 브랜드는 2026-12-20 주 GenRank 한국 지수 상위 3곳.
2. **카테고리 점수** (`dataset.py`)
   - 상황: `focus` 우선순위 (12점에서 0.85씩 감소)
   - 선물/상황 질문: active 질문에 ‘선물’·수령인·상황 표현이 있으면 가점
   - 브랜드 언급률: 카테고리 1위 브랜드의 4주 언급률 × 8 (최대 2.5)
   - 예산: “N만원 이하/대” 가격 표현이 있는 active 질문(+3.5~4.5) · 참고 가격대 겹침(+≤2) · 가성비 질문(5만원 이하 +0.6) · 예산 초과/과소 감점
   - 걱정: 취향(taste/size 태그 −)·부담(expensive/personal −)·이미 보유(durable −, 소모품 +)·가격 판단(가격 폭 큰 품목 −)
3. **3안**: ⑴ 정석 처방(1순위 카테고리 × 1위 브랜드) ⑵ 조합 처방(2·3순위, 예산 상한 안에서 합산) ⑶ 예산 맞춤(가격 질문이 있는 카테고리) 또는 한 수 더한 처방(4순위). 후보가 5개뿐인 수령인(아이·조카)과 3만원 이하 예산은 한 가지씩 3안으로 나눕니다.
4. **피해야 할 선물**: 걱정 태그(취향·사이즈·내구재·고가·개인적·가격 폭)와 예산으로 고른 2~3개 + 이유(`config.CATEGORY_RISK`). 예산에 맞는 카테고리가 4개 미만이면 “조건이 좁아 후보를 넓혔습니다” 안내를 띄웁니다.
5. **건네는 말**: 상황별 카드 문구(`config.CARD_MESSAGES`) 중 조합 해시로 결정.
6. **공유 카드**: 결과 화면에서 HTML5 Canvas(1080×1350)로 `내 선물 처방전`을 그리고 PNG 저장.
7. **예산 미정(any) 규칙**: 참고 가격대 max가 `ANY_BUDGET_MAX=30`(만원)을 넘는 카테고리(안마의자·명품 주얼리 등)는 적합(`cat_fit`)=False로 뒤로 빼고 감점합니다. 후보가 4곳 미만일 때만 안내와 함께 넓힙니다.
8. **실패 위험 판정·청탁금지법 배지·주문 여유(`SITUATION_LEAD`, 영업일)**: 모두 `dataset.py`의 결정적 규칙이며 화면에 ‘규칙 기반·참고’로 표기합니다.
9. **의외의 데이터 팩트**: `dataset.py._build_facts()`가 스냅샷에서 빌드 타임에 계산합니다(질문 709개 중 ‘선물’ 14개, 4주 언급률 격차, 주간 순위 변동, overlay 질문별 6곳 언급 빈도).
10. **주문 마감일 계산기**: 2027년 관공서 공휴일(월력요항, 대체공휴일 포함)을 `app.js`에 내장하고, 상황별 주문 여유(영업일)만큼 주말·공휴일을 건너뛰어 역산합니다.
11. **카드 근거 3종 (v3)**: `dataset.py`가 카드마다 `fitWhy`(관계·상황·예산 + 4주 언급률) · `avoidIf`(태그별 제외 조건 + 카테고리 위험 이유) · `failCheck`(주문 마감일·포장/메시지 카드·교환 가능 여부 + 카테고리 체크)를 결정적으로 생성합니다.
12. **선물 지뢰 검사 (v3)**: `app.js`의 `mineAssess()` — 카테고리 위험 태그(취향 12·사이즈 6·개인 6·내구재 8·고가 10·가격폭 8) + 걱정 강조(취향 +14·사이즈 +8 / 부담 +10·개인 +8 / 중복 +16 / 가격 +10) + 관계 후보 아님 +18 + 상황 우선 아님 +10 + 예산 초과(가이드 최소 ≥ 예산 상한 +40, 가이드 최대 > 예산 상한 +6) + 청탁금지법 초과(5만원 초과 +22, 15만원 초과 +36) + 수첩 지난 선물 겹침 +20 → 100점 참고 지수, **≥65 피하기 / ≥30 주의 / <30 괜찮음**. 키워드는 `config.MINE_ALIASES`(56카테고리 별칭)에서 긴 별칭 우선으로 매칭합니다. 건강·알레르기 카테고리는 `MINE_HEALTH` 문구를 **‘확인 필요’**로 표시(안전 보장 아님).
13. **기념일 수첩 (v3)**: `localStorage` 키 `giftrx:people`(별명·기념일·상황·취향 메모·지난 선물 배열)만 사용하고, v2의 `giftrx:dates`는 자동 이전합니다. 상단 배너는 가장 가까운 예정 기념일에 대해 `D-N · 작년 선물과 겹치지 않게`(지난 선물이 있을 때) 또는 `D-N · {별명} 선물 준비`를 표시합니다.

같은 입력에는 같은 처방전이, 입력(수령인·상황·예산·걱정)이 다르면 다른 처방전이 나옵니다(390조합). 결과는 URL 쿼리(`/result/?s=…&b=…&c=…`)로 복원되며, 링크를 받은 사람도 같은 처방전을 봅니다.

## 5. AI 도구 활용 범위

- 이 MVP의 **코드·문구 초안·디자인 요소는 AI 코딩 도구(Claude, Anthropic)의 도움으로 작성**했습니다. 공모전 개발 트랙은 “AI 코딩 도구 사용 가능”입니다.
- **런타임에 생성형 AI를 호출하지 않습니다.** 화면의 모든 수치·질문·브랜드·순위는 GenRank.com API v2 스냅샷에서 나온 계산 결과이고, 처방 규칙은 `scripts/dataset.py`·`config.py`의 결정적 코드입니다. 지어낸 브랜드·지어낸 수치는 없습니다.
- GenRank 데이터가 아닌 것: **참고 가격대 가이드**(`CATEGORY_GUIDE` min/max), **피해야 할 선물 이유**(`CATEGORY_RISK`), **체크리스트**, **건네는 말**, 상황 소개 문구 — 이는 서비스 기획·편집 정보이며 화면과 `/about/`에 그렇게 표시합니다.

## 6. 개인정보·키 관리

- API 키는 환경변수 `GENRANK_API_KEY`로만 읽습니다(로컬 셸 또는 배포 플랫폼의 환경변수). 저장소·`dist/`·스냅샷 어디에도 키 평문이 없습니다.
- 로그인·결제·분석 도구·추적 없음. 선택 조건은 결과 링크에 담기고, 체크리스트·최근 처방전·**기념일 수첩(별명·기념일·취향 메모·지난 선물)**은 브라우저 `localStorage`(`giftrx:people`·`giftrx:recent`·`giftrx:checks`)에만 저장됩니다(개별 삭제·전체 초기화 가능). `.ics` 캘린더 파일과 PNG 공유 카드·지뢰 검사 카드는 브라우저에서 바로 만들어 내려받으며 서버로 보내지 않습니다.

## 7. 배포

현재 배포본은 Cloudflare Pages(**Direct Upload**)로 올린 정적 사이트입니다.

- 배포 주소: **https://genrank-gift-rx.pages.dev**
- 빌드 명령: `python3 scripts/build_site.py --site-url https://genrank-gift-rx.pages.dev` → `dist/` 업로드

정적 사이트라 어디든 `dist/`만 올리면 됩니다. 다른 도메인에 배포할 때는 **사이트 도메인을 넣어 다시 빌드**하세요.

```bash
python3 scripts/build_site.py --site-url https://<배포-도메인>
```

- **Cloudflare Pages**: 빌드 명령 `python3 scripts/build_site.py --site-url "$CF_PAGES_URL"`(또는 커스텀 도메인), 출력 디렉터리 `dist`, Python 3.12. `404.html` 자동 사용, `sitemap.xml`/`robots.txt` 그대로 서빙.
- **Vercel**: Framework “Other”, Build Command 위와 동일, Output Directory `dist`.
- **GitHub Pages**: 저장소에 소스 커밋 후 Actions에서 빌드(또는 `dist/`를 `gh-pages`에 배포). 프로젝트 페이지는 하위 경로(`/repo/`)라 절대경로(`/assets/…`, `/c/…`)를 쓰므로 **커스텀 도메인 또는 사용자 페이지 루트**로 배포해야 깨지지 않습니다.
- 체크: 배포 후 `/`, `/result/?s=parents-birthday&b=5-10&c=taste`, `/situations/parents-birthday/`, `/c/products-food-tea/`, `/brand/osulloc/`, `/q/food-tea-best-gift-set/`, `/sitemap.xml`, `/robots.txt`가 200인지 확인. `og:url`·`canonical`·`sitemap.xml`이 배포 도메인인지 확인.
- 공모전 제출 양식(개발 트랙, https://www.genrank.com/ko-kr/contest/submit/dev): 작품 이름 · GitHub 커밋 주소 · 배포 주소 · 시연 영상 주소(YouTube 등 공개 영상 URL, 길이·형식 자유) · 소셜 게시물 주소(선택, 최대 3개) · 설명(2,000자) · 쓴 AI 도구와 남의 자료(선택, 500자). 이 저장소는 API 키를 포함하지 않습니다.

## 8. 알려진 한계

- **선물 지뢰 검사의 판정(괜찮음/주의/피하기)** 은 카테고리 위험 태그·예산·관계·상황·청탁금지법 기준으로 계산한 서비스 자체 규칙의 참고 지수이며, GenRank 데이터가 아닙니다. **건강·알레르기·안전 정보는 ‘확인 필요’로만 표시하고 안전을 보장하지 않습니다.**
- 키워드 매칭은 56개 선물 카테고리 별칭 기반이라, 사전에 없는 상품명은 카테고리 직접 선택을 안내합니다.
- 가격·재고·구성은 판매처 사정으로 바뀔 수 있고 이 서비스는 실시간 조회를 하지 않습니다 — 결제 전 판매처에서 최종 확인하세요.
- 가격은 GenRank 데이터에 없어 **참고 가이드**입니다(예산과의 “겹침”은 대략적 판단).
- “피해야 할 선물”의 취향·부담·중복·가격 위험 태그는 서비스의 편집 판단입니다.
- 브랜드 overview에서 상위 3곳만 스냅샷에 담으므로, 질문 페이지의 브랜드별 언급은 해당 카테고리 상위 3곳에 한정됩니다(전체 답변은 GenRank 질문 페이지 링크로 안내).
- 브랜드/제품명에 SKU(예: “오설록 티 베리에이션 30 선물세트”)가 섞여 있는 것은 GenRank 지수의 원래 표기 그대로입니다.
- `dist/`는 빌드 산출물이라 저장소에서 제외했습니다(배포 시 빌드 명령 또는 별도 아티팩트로 생성).
