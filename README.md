# 선물 실패 방지 처방전 · GiftRx

**AI는 선물을 추천하면서, 무엇을 말하지 않았을까** — GenRank에 올라온 선물 질문 14개에 AI 6곳이 답한 **응답 원문 84개**를 전수 검사해, 복용약·알레르기·교환·환불·유통기한·보관 같은 **주의를 말한 답변 수**를 세고, 빠진 주의를 공식 자료로 채워 주는 도구입니다. (GenRank 2027 개발·영상 공모전 **개발 트랙** 출품작 · 참가 번호 0712)

## 라이브 주소

- **https://genrank-gift-rx.pages.dev**
- 대표 결과 (첫 화면 HTML에 버튼 클릭 없이 바로 표시): https://genrank-gift-rx.pages.dev/#unspoken-hero — **술·차 4개 질문(와인·위스키·전통주·차) 답변 24개 중 복용약 주의 0/24** · 대표 와인 질문 “부모님 선물용 와인 추천해 줘” AI 6곳 답변 6개 모두 6가지 주의 0/6
- 14개 질문 전체 집계·셈 방법: https://genrank-gift-rx.pages.dev/unspoken/
- 질문별 상세 (답변 6개 원문·문맥): https://genrank-gift-rx.pages.dev/unspoken/food-wine-best-wine-gift/
- 상태 화면 재현 (빈 결과·지연·API 오류·출처 링크 실패): https://genrank-gift-rx.pages.dev/status/
- 선물 처방 위저드: https://genrank-gift-rx.pages.dev/#diagnose · 도구(기념일 수첩·마감일 계산기): https://genrank-gift-rx.pages.dev/tools/
- 소스 저장소: https://github.com/joh729627-code/genrank-gift-rx
- **업데이트**: 2026-12-29 (v4.1 표기·용어 정리)

### 한 줄 요약 (실측 — GenRank API 응답 원문)

GenRank API v2 `GET /questions/{slug}/results?language=ko`로 선물 관련 active 질문 **14개**(스냅샷 선물 관련 카테고리 105곳 중 처방에 쓰는 56곳을 포함한 active 질문 중 원문에 ‘선물’)의 AI 6곳 답변 원문 **84개(116,382자)**를 실제 조회해(**2026-12-27 주 · 방법론 v7.3 · 조회 2026-12-27 07:39 KST**), 표면별 `responses[].response_text`에서 아래 주의 표현이 들어 있는 답변을 정규식 규칙으로 셌습니다.

| 주의 항목 | 말한 답변 | 질문 커버리지 |
|---|---:|---:|
| 복용약·약물 (공통) | **0 / 84 (0.0%)** | 0 / 14 |
| 알레르기·피부 반응 (공통) | 1 / 84 (1.2%) | 1 / 14 |
| 교환·환불 (공통) | 5 / 84 (6.0%) | 2 / 14 |
| 유통기한·보관 (공통) | 6 / 84 (7.1%) | 2 / 14 |
| 카페인·임신·수유 (추가) | 3 / 84 (3.6%) | 1 / 14 |
| 어린이 안전·KC (추가) | 2 / 84 (2.4%) | 1 / 14 |
| **공통 4종 중 하나라도** | **11 / 84 (13.1%)** | 4 / 14 |
| **와인·위스키·전통주·차 4개 질문만** | **0 / 24 (0.0%)** | 0 / 4 |
| **6종 중 하나라도** | **16 / 84 (19.0%)** | 6 / 14 |

- **지표 보강 (v4.1)**: 펜·스카프·화병까지 포함한 84개 전체의 0개가 ‘억지 지표’가 아니라는 점을 따로 적었습니다 — **술·차 4개 질문(와인·위스키·전통주·차)의 답변 24개 중에서도 복용약·약물 주의를 말한 답변은 0개**(초콜릿까지 5개 질문 답변 30개도 0개)입니다. 이 한 줄은 히어로·대표 결과 카드·`/unspoken/` 상단에 들어갑니다.
- **표기 정리 (2026-12-29)**: ① 핵심 근거로 **술·차 0/24**를 앞세움 — 히어로 첫 문장·대표 결과 카드 첫 숫자(0/24)·홈 집계 요약 첫 지표·`/unspoken/` 상단·메타 설명. ② 카테고리 숫자 구분 — FACT는 선물 관련 105곳 전체, 처방 3안은 이 중 처방에 쓰는 56곳(`처방 카테고리 56`)이라고 FACT·사이드바·`/categories/`·푸터에 명시. ③ 첫 화면 ‘내 선물 처방 받기’ 버튼은 히어로 1개만(아래 안내 카드의 중복 버튼 제거). ④ 브랜드 표기는 **GiftRx** 하나로 통일(`GIFT Rx`·`Gift Rx` 없음). ⑤ 푸터 AI 6곳 목록 = 본문 6곳(Claude Haiku 5.5 · Gemini 3.5 Flash-Lite · GPT-6 Luna · Google AI Overviews · Naver AI Tab · Naver AI Briefing) 일치 확인.

- 대표 사례: “부모님 선물용 와인 추천해 줘” — AI 6곳(Claude Haiku 5.5 · Gemini 3.5 Flash-Lite · GPT-6 Luna · Google AI Overviews · Naver AI Tab · Naver AI Briefing) 답변 6개 **모두** 6가지 주의가 0/6.
- **셈 규칙(서비스 자체 규칙)**: 각 주의 항목마다 정해진 표현(정규식)이 응답 원문에 있는지만 셉니다. 같은 답변에서 여러 번 나와도 1개, 응답 상태가 `ok`이고 원문이 비어 있지 않은 답변 84개가 분모입니다(제외 0개). 표현이 다르면 같은 뜻이어도 놓칠 수 있습니다 — 참고로 ‘약사·의사·상담·음주·과음’이 들어간 답변도 0개였습니다. **음주·과음 자체 주의 항목은 본 6종 집계 범위에 포함되지 않습니다(방법론 한계).** 이 숫자는 의학적 판정이 아니라 답변 원문에 해당 표현이 있는지 센 **확인 필요 신호**입니다. 전체 정규식과 일치 문맥은 `/unspoken/`과 질문별 페이지에 공개되어 있습니다.
- **세 가지 구분**: ① 답변 원문·표면·질문·측정 주는 **GenRank API 데이터**, ② 주의 포함 여부 O/X는 **이 서비스의 정규식 규칙**(GenRank의 판정 아님), ③ 공식 자료 링크는 식약처·한국소비자원·공정거래위원회·국가기술표준원·국민권익위원회 페이지로 서비스가 덧붙인 **참고 링크**(GenRank 데이터 아님)입니다.

## 실제 사용한 GenRank API v2 경로

Base: `https://www.genrank.com/api/v2` · 인증 `Authorization: Bearer <GENRANK_API_KEY>` (빌드 타임 전용, 브라우저에 노출 안 함) · 모두 GET

| 경로 | 용도 | 스냅샷 / 호출 |
|---|---|---|
| `GET /questions/{slug}/results?language=ko` | **v4 핵심** — 질문 1개: AI 6곳 원문 답변(`responses[].response_text`)·인용·측정 주 | 선물 질문 14개 × 1회 = 14건 (2026-12-27, 일일 쿼터 100건 중 14건) → `data/snapshot/gift-answers/{slug}.json` |
| `GET /runs?language=ko&weeks=1` | 최신 완료 측정 주 확인 (갱신 스크립트) | `--check` 1건 → 2026-12-27 주 확인 |
| `GET /categories?language=ko&limit=1000` | 카테고리 622개 + `leaders`(상위 3 브랜드) | `data/snapshot/categories.json` (2026-12-20 주) |
| `GET /categories/{key}/questions?language=ko&limit=200` | 질문 원문·intent·status (선물 105카테고리) | `data/snapshot/questions/{key}.json` |
| `GET /entities/{id}/overview?language=ko` | 브랜드 167곳: 4주 언급률·추세·공동 언급·인용 출처 | `data/snapshot/overviews/{id}.json` |
| `GET /models?language=ko` | 측정 표면 6곳·가중치 | `data/snapshot/models.json` |
| `GET /runs?language=ko&weeks=6` | 스냅샷 기준 최신 완료 주 | `data/snapshot/runs.json` |
| `GET /methodology?language=ko` | 방법론 버전 표기 | `data/snapshot/methodology.json` |

- **출처·측정 주 한 줄**: [GenRank.com](https://www.genrank.com/ko-kr) — **처방 스냅샷(브랜드·질문) 2026-12-20 주 · 방법론 v7.2**(스냅샷 2026-12-25) / **AI 답변 원문 집계 2026-12-27 주 · 방법론 v7.3**(조회 2026-12-27 07:39 KST). 같은 한 줄이 푸터·홈 히어로(`.date-line`)·`/unspoken/`·`/about/`에 그대로 표시됩니다. 모든 결과·상세 화면에 `출처: GenRank.com`과 해당 GenRank 질문/브랜드/카테고리 페이지 링크를 표시합니다.
- **공식 자료 링크** (GenRank 데이터 아님 · 빠진 주의를 채우는 참고 링크): 식약처 의약품안전나라 `nedrug.mfds.go.kr/cntnts/180` · 식약처 “의약품 복용 시 주의해야 할 식품” `korea.kr/news/healthView.do?newsId=148901697` · 식약처 고시 “화장품 알레르기 유발성분 표시” `law.go.kr` · 식약처 “식품등의 표시기준” `mfds.go.kr/brd/m_205/view.do?seq=14968` · 한국소비자원 소비자분쟁해결기준 `kca.go.kr/odr/cm/in/rsltnCrtral.do` · 식약처 “올바른 식품 보관방법” `mfds.go.kr/brd/m_1105/view.do?seq=33674` · 식약처 고카페인 안내 `mfds.go.kr/brd/m_227/view.do?seq=27563` · 국가기술표준원 어린이제품 안전확인 `kats.go.kr/content.do?cmsid=499` · 국민권익위원회 “한눈에 보는 청탁금지법 — 금품등 수수 금지(선물 가액 기준)” `acrc.go.kr/menu.es?mid=a10101060300` (전체 링크는 `/unspoken/#official` · 외부 링크 HTTP 200 확인)

## 실행법

필요: Python 3.10+ (빌드 의존 패키지 없음 · 선택: OG 이미지용 Pillow + 한글 폰트). `dist/`는 빌드 산출물입니다.

```bash
git clone https://github.com/joh729627-code/genrank-gift-rx.git
cd genrank-gift-rx

# 1) (스냅샷은 저장소에 포함) 새 측정 주로 AI 답변 원문을 갱신할 때만 — GENRANK_API_KEY 필요
export GENRANK_API_KEY="발급받은_API_키"
python3 scripts/fetch_gift_answers.py --check   # 최신 완료 주 확인 (1건)
python3 scripts/fetch_gift_answers.py           # 선물 질문 14개 결과 → data/snapshot/gift-answers/ (같은 주는 건너뜀)

# 2) (처방 데이터 스냅샷도 새 주로 갱신할 때만)
python3 scripts/fetch_snapshot.py --refresh-base

# 3) 정적 사이트 빌드 → dist/
python3 scripts/build_site.py                     # OG 이미지 포함
python3 scripts/build_site.py --no-og             # 빠른 빌드
python3 scripts/build_site.py --site-url https://your-domain.example

# 4) 로컬 미리보기
python3 -m http.server 8000 --directory dist      # http://localhost:8000/
```

- `scripts/gift_answers.py` — v4 핵심: `gift-answers/*.json`의 `responses[].response_text`에서 6가지 주의 표현을 정규식으로 세어 질문별·전체 집계·일치 문맥을 만듭니다. 빌드는 **가장 최신 `week_start`를 자동으로 골라** 홈·`/unspoken/`·질문별 페이지·OG에 반영합니다.
- `scripts/fetch_gift_answers.py` — 새 측정 주만 받아 저장(같은 주 건너뜀, 429는 안내 시간만큼 대기, 실패 시 기존 파일 유지, `gift-answers-log.json` 기록, 하루 쿼터 보호).
- `scripts/dataset.py` — 스냅샷 → 브랜드/카테고리/질문 + 390개 처방전 + v4 답변 집계(`ds.answers`).
- `scripts/build_site.py` — 홈(대표 결과 HTML 내장) · `/unspoken/` · `/unspoken/{slug}/` 14 · `/status/` · `/tools/` · `/mine/` · `/faq/` · `/cases/` · `/about/` · `/situations/` · `/categories/` · `/brand/` · `/q/` · OG · sitemap.
- `static/assets/app.js`, `static/assets/styles.css` — 진단 마법사·결과 렌더·지뢰 검사·수첩·계산기·공유 카드 + v4 상태 재현(`?state=empty|slow|error|linkfail`).
- 빌드 결과(v4, 2026-12-27): HTML **574페이지**(홈 · `/unspoken/` · `/unspoken/{slug}/` 14 · `/status/` · `/tools/` · `/mine/` · `/faq/` · `/cases/` · `/about/` · `/situations/` 13+1 · `/categories/` 56+1 · `/brand/` 167 · `/q/` 313 · `/result/` · 404) · 사이트맵 573 URL · 전체 파일 651 · OG 이미지 70장(기본 1 + 상황 13 + 카테고리 56) · 처방전 조합 390.

## 모바일 흐름 캡처 (390×844 모바일 뷰포트 · Playwright Chromium 실제 조작 · 2026-12-27)

모든 이미지는 저장소 `docs/screenshots/`에 있고, 로컬·배포본을 Playwright(Chromium)로 **실제 클릭·스크롤**해 캡처했습니다(합성·편집 없음; 텍스트 설명을 함께 적습니다).

**1) 첫 화면 → 빠른 진입 CTA → 대표 결과 (버튼 클릭 없이 첫 HTML)** — 히어로 제목 아래에 **‘내 선물 처방 받기’(→ `#diagnose`) 기본 버튼**과 빠른 진입 CTA 카드(`#quick-start`), 완성 처방 예시 링크가 바로 오고, 그 아래에 “AI가 말해주지 않은 것 · 대표 결과” 카드가 이어집니다. 질문 “부모님 선물용 와인 추천해 줘”, **복용약 주의를 말한 답변 0/6**, 술·차 24개 중 0개 한 줄, 6가지 주의 셀(모두 0/6), 방법론 한계(음주·과음은 6종 범위 밖), 셈 기준·정규식, 공식 자료 링크, 답변 원문 링크가 한 화면에 있습니다. 14개 질문 전수 집계(감사 리포트)와 정규식은 처방 위저드 아래로 내렸습니다.

| 첫 화면 (390) | 대표 결과 카드 (390, 전체) |
|---|---|
| ![홈 첫 화면](docs/screenshots/v4-mobile-390-01-home-top.png) | ![대표 결과](docs/screenshots/v4-mobile-390-02-representative-result.png) |

**2) 14개 질문 전체 집계 (`/unspoken/`)** — 요약 5칸(질문 14 · 답변 84 · 공통 4종 11/84 · 6종 16/84 · 복용약 0/84), 주의 항목별 표(말한 답변·질문 커버리지·공식 자료), 셈 방법, 질문 카드 14개.

| 집계 요약 (390) | 질문 카드 14개 (390) |
|---|---|
| ![집계 요약](docs/screenshots/v4-mobile-390-03-summary.png) | ![질문 카드](docs/screenshots/v4-mobile-390-05-unspoken-questions.png) |

**3) 질문별 상세 (`/unspoken/{slug}/`)** — AI 6곳 답변 카드 6개: 모델명·가중치·글자 수, 주의 일치 칩(표현·문맥), **답변 원문 전체 펼치기**, 인용 출처, GenRank 질문 페이지 링크. 아래에 이 질문에서 AI가 말하지 않은 주의의 공식 자료가 붙습니다.

| 질문 상세 상단 (390) | 답변 6개 원문·문맥 (390) |
|---|---|
| ![상세 상단](docs/screenshots/v4-mobile-390-06-detail-top.png) | ![답변 원문](docs/screenshots/v4-mobile-390-07-detail-answers.png) |

**4) 상태 화면 재현 (`/status/` → `?state=…`)** — 빈 결과 · 지연 · API 오류(503) · 출처 링크 실패. 모두 “상태 화면 재현 · 실제 장애가 아닙니다” 배너가 붙고, 정상 화면 링크가 있습니다.

| 빈 결과 | 지연 | API 오류 | 출처 링크 실패 |
|---|---|---|---|
| ![빈 결과](docs/screenshots/v4-mobile-390-08-state-empty.png) | ![지연](docs/screenshots/v4-mobile-390-09-state-slow.png) | ![오류](docs/screenshots/v4-mobile-390-10-state-error.png) | ![링크 실패](docs/screenshots/v4-mobile-390-11-state-linkfail.png) |

**5) 데스크톱 1280** — 홈(대표 결과·집계·처방 위저드), `/unspoken/`, 주얼리 질문 상세(알레르기·교환 일치 문맥이 보이는 예).

| 1280 홈 | 1280 대표 결과 | 1280 `/unspoken/` | 1280 상세(일치 문맥) |
|---|---|---|---|
| ![1280 홈](docs/screenshots/v4-desktop-1280-01-home.png) | ![1280 대표 결과](docs/screenshots/v4-desktop-1280-02-representative-result.png) | ![1280 목록](docs/screenshots/v4-desktop-1280-03-unspoken.png) | ![1280 상세](docs/screenshots/v4-desktop-1280-04-detail-jewelry.png) |

---

## v4.1·v4 고도화 (2026-12-27 · 3차 43.7/80 감점 원인 + 셋톡 최종 검수 반영)

3차 심사에서 드러난 감점 원인 — ① 지뢰 검사·마감일 계산이 GenRank 데이터가 아닌 자체 규칙으로 돌아 ‘데이터의 새 쓰임(4.2/10)·독창성’ 감점 ② README 상단 이미지로 API 경로 표·실행법이 뒤로 밀려 ‘GenRank 연결·안정성’ 감점 ③ FAQ·사례 등 설명 페이지가 늘어 ‘선물 사이트’처럼 보임 — 을 겨냥해 v4에서 다음을 했습니다(지출 0원 · 유료 LLM 호출 0건 · GenRank `questions/{slug}/results` 14건만 추가 조회).

1. **핵심 가치 전환 — “AI가 말해주지 않은 것”**: GenRank API `GET /questions/{slug}/results?language=ko`의 **응답 원문**을 실제로 세어 “답변 N개 중 복용약·알레르기·교환·환불·유통기한·보관을 말한 답변 M개”를 **첫 화면 HTML에 완성 결과 1건**(“부모님 선물용 와인 추천해 줘”, 복용약 0/6)으로 바로 보여줍니다. 질문별 페이지 14개(`/unspoken/{slug}/`)에서 답변 6개 원문 전체와 일치 문맥을 확인할 수 있습니다.
2. **빠진 주의를 채우는 공식 자료**: 식약처(의약품안전나라·의약품 복용 시 주의 식품·화장품 알레르기 고시·식품 표시기준·식품 보관방법·카페인)·한국소비자원(소비자분쟁해결기준)·공정거래위원회·국가기술표준원(어린이제품 KC 안전확인)·국민권익위원회(청탁금지법) 링크를 항목별로 붙이고 **“GenRank 데이터 아님”**으로 구분 표기했습니다.
3. **첫 화면·README 정리**: 홈은 `히어로 → 대표 결과(HTML) → 14개 질문 집계 → 내 선물 처방(4단계 위저드) → 데이터 팩트 → 다른 도구` 순서로 재배치하고, v3의 기념일 수첩·주문 마감일 계산기는 `/tools/`로 옮겼습니다(FAQ·사례·지뢰 검사는 링크로 유지). README는 `한 줄 설명 → 라이브 주소 → API 경로 표·출처 → 실행법 → 모바일 흐름 캡처` 순서로 복구했습니다.
4. **안정성 & 갱신**: `/status/`에서 빈 결과·지연·API 오류·출처 링크 실패 화면을 `?state=empty|slow|error|linkfail`로 직접 재현할 수 있습니다. 빈 결과는 실제 빈 집계로도 빌드가 “아직 집계된 AI 답변이 없습니다”를 표시하도록 처리했고, 새 측정 주는 `fetch_gift_answers.py`가 받아 저장하면 빌드가 가장 최신 `week_start`를 자동 반영합니다. 마지막 갱신 시각(2026-12-27 07:39 KST)을 화면·푸터·상태 페이지에 표기합니다.
5. **검증**: Playwright(Chromium)로 로컬 빌드 **138/138 PASS**, 배포본 **138/138 PASS** (v4.1에서 PC 1040×800·1280×800 상세 14개 전수 레이아웃 검사 28건 추가). JS를 끈 첫 HTML에도 대표 결과·24개 지표·이름·날짜가 들어 있는지, 390×844·1280×800 가로 넘침 0·콘솔 오류 0, **1040·1280 상세 14개 결론 문장 1~2줄·가로 넘침 0·잘림 0**, 14개 상세 200, 상태 재현 4종, `/tools/` 계산기, 기존 위저드→`/result/` 회귀를 점검했습니다.

### v4.1 (2026-12-27 · 셋톡 최종 검수 반영)
- **PC 상세 레이아웃 수정**: `.us-detail-top` 그리드의 3번째 자식(셈 기준)이 좁은 `auto` 열에 떨어져 결론 문장을 밀어내던 버그를 고쳐, 결론·셈 기준을 `.us-dtop-main`으로 묶었습니다. 1040px에서 결론 문장이 0~76px 폭으로 5~11줄 쌓이고 5개 페이지에 가로 스크롤(최대 1070px)이 생기던 문제 → 14개 페이지 모두 결론 1줄(794~834px), 가로 넘침 0.
- **지표 설득력**: “와인·위스키·전통주·차 4개 질문 답변 24개 중에서도 복용약 주의 0개(초콜릿까지 30개도 0개)”를 히어로·대표 결과·`/unspoken/` 상단·`/about/`에 명시(`gift_answers.py`의 `drink_group`/`food_group`을 카테고리 키로 실제 집계).
- **첫 화면 위계**: 히어로 첫 버튼을 ‘내 선물 처방 받기’로 바꾸고 바로 아래에 `#quick-start` 빠른 진입 CTA(+완성 처방 예시 링크) → 대표 결과 → 완성 처방 예시 6 → 처방 위저드 → 14개 질문 전수 집계 → 데이터 팩트 → 도구 순으로 재배치(새 기능 없음).
- **이름·날짜·표현 통일**: 사이트 제목·히어로·헤더·푸터·README·결과 화면 제목을 `선물 실패 방지 처방전 · GiftRx`로 통일. 처방 스냅샷(2026-12-20 주 · v7.2) / AI 답변 원문 집계(2026-12-27 주 · v7.3)를 한 줄(`.date-line`)로 구분. ‘금기’·의학적 판정 표현을 없애고 **확인 필요 신호**로 순화, 와인 대표 사례에 **음주·과음 자체 주의 항목은 6종 집계 범위 밖(방법론 한계)** 명시.
- **청탁금지법 링크**: `acrc.go.kr` 첫 화면 → 국민권익위원회 “한눈에 보는 청탁금지법 — 금품등 수수 금지” `https://www.acrc.go.kr/menu.es?mid=a10101060300` (HTTP 200 확인).
- 추가 스크린샷: `docs/screenshots/v41-desktop-1040-home.png`, `v41-desktop-1040-detail-wine.png`, `v41-desktop-1040-detail-wine-top.png`.

### v3 (2026-12-27 · 2차 50.4/80 반영, 유지)
- 선물 지뢰 검사 `/mine/`(괜찮음/주의/피하기 + 대체 3안 + ‘이 선물은 왜 위험할까’ PNG 카드, 알레르기·건강은 **확인 필요 신호**)
- 기념일 수첩(localStorage `giftrx:people`, 별명·기념일·취향 메모·지난 선물, 개별 삭제/전체 초기화) → v4에서 `/tools/`로 이동
- 원클릭 예시 6개 · 추천 카드 근거 3종(맞는 이유/피해야 할 경우/실패 방지 체크) · FAQ 12 `/faq/` · 상황별 처방 사례 6 `/cases/`(가상 예시 명시) · 방법론·한계 안내 `/about/#methodology`

### v2 (2026-12-26 · 1차 40.1/80 반영, 유지)
- 예산 미정 시 참고 상한 30만원 이내 카테고리 우선(안마의자·명품 등 고가품 제외)
- 모바일(390×844) 첫 화면에서 바로 진단 시작 · 데이터 팩트 4개 · 실패 위험 판정 · 청탁금지법 배지 · 주문 마감일 계산기(2027년 월력요항) · `.ics` 캘린더(2주 전 알림) · D-day 저장 · 다음 행동 3종 고정 바 · 3안 카드 내부 GenRank 배지·직접 링크

### v1 (2026-12-25 MVP)
- 받는 분 7종 × 상황 13종 × 예산 6구간 × 걱정 5종 = **390개 처방전** 정적 생성 · 3안 카드 · 금지 목록 · 건네는 말 · 체크리스트 · 공유 카드 PNG

---

## 1. 무엇이 다른가 (기존 ‘순위표’가 아닌 이유)

- 순위표·대시보드·AI별 비교·챗봇이 아니라 **선물 결정과 행동**을 만드는 도구입니다. 그리고 v4에서는 **GenRank 응답 원문 자체를 검사해 “AI가 추천하면서 말하지 않은 주의”를 드러냅니다** — 순위를 다시 그리는 것이 아니라 답변 원문을 새로 세는 쓰임입니다.
- GenRank 주간 지수에서 **각 카테고리 상위 3곳 안에 오른 브랜드**만 사용하고, 순위는 “AI 6곳에 같은 질문을 했을 때 답변에 가장 많이 언급된 브랜드”라는 뜻으로만 표기합니다. 품질·판매량 순위나 GenRank의 보증이 아닙니다.
- 가격은 GenRank API에 없으므로 **단정하지 않습니다**. 예산은 ⑴ 가격 상한/구간이 들어간 active 질문과 ⑵ 서비스 자체의 **참고 가격대 가이드**(GenRank 데이터 아님)로만 안내하고, 체크리스트 첫 항목이 “최종 가격은 구매처에서 확인”입니다.
- **retired 질문은 어디에도 쓰지 않습니다** (전부 active 질문만 사용).

## 2. 처방 로직 (결정적·투명)

1. **후보**: 수령인 7종 × 선물 카테고리 56개 (`config.PERSONAS`). 각 카테고리의 대표 브랜드는 2026-12-20 주 GenRank 한국 지수 상위 3곳.
2. **카테고리 점수** (`dataset.py`): 상황(`focus`) + 선물/상황 질문 가점 + 브랜드 언급률 + 예산(가격 표현 질문·참고 가격대 겹침·가성비) + 걱정(취향·부담·중복·가격 판단) 태그.
3. **3안**: ⑴ 정석 처방(1순위 카테고리 × 1위 브랜드) ⑵ 조합 처방(2·3순위, 예산 상한 안에서 합산) ⑶ 예산 맞춤 또는 한 수 더한 처방(4순위). 후보가 5개뿐인 수령인(아이·조카)과 3만원 이하 예산은 한 가지씩 3안으로 나눕니다.
4. **피해야 할 선물**: 걱정 태그(취향·사이즈·내구재·고가·개인적·가격 폭)와 예산으로 고른 2~3개 + 이유(`config.CATEGORY_RISK`). 예산에 맞는 카테고리가 4개 미만이면 “조건이 좁아 후보를 넓혔습니다” 안내.
5. **건네는 말**: 상황별 카드 문구(`config.CARD_MESSAGES`) 중 조합 해시로 결정. **공유 카드**: Canvas 1080×1350 PNG 저장.
6. **예산 미정(any) 규칙**: 참고 가격대 max가 `ANY_BUDGET_MAX=30`(만원)을 넘는 카테고리는 적합(`cat_fit`)=False로 뒤로 빼고 감점.
7. **실패 위험 판정·청탁금지법 배지·주문 여유(`SITUATION_LEAD`, 영업일)**: `dataset.py`의 결정적 규칙이며 화면에 ‘규칙 기반·참고’로 표기.
8. **의외의 데이터 팩트**: `dataset.py._build_facts()`가 스냅샷에서 빌드 타임에 계산(질문 709개 중 ‘선물’ 14개, 4주 언급률 격차 8.4배, 주간 순위 변동, overlay 질문별 6곳 언급 빈도).
9. **주문 마감일 계산기**: 2027년 관공서 공휴일(월력요항, 대체공휴일 포함)을 `app.js`에 내장하고, 상황별 주문 여유만큼 주말·공휴일을 건너뛰어 역산 → `/tools/`.
10. **카드 근거 3종 (v3)**: `fitWhy`(관계·상황·예산 + 4주 언급률) · `avoidIf`(태그별 제외 조건 + 카테고리 위험 이유) · `failCheck`(주문 마감일·포장/메시지 카드·교환 가능 여부 + 카테고리 체크).
11. **선물 지뢰 검사 (v3)**: `app.js`의 `mineAssess()` — 카테고리 위험 태그 + 걱정 강조 + 관계·상황 + 예산 초과 + 청탁금지법 초과 + 수첩 지난 선물 겹침 → 100점 참고 지수, **≥65 피하기 / ≥30 주의 / <30 괜찮음**. 건강·알레르기 카테고리는 `MINE_HEALTH` 문구를 **‘확인 필요 신호’**로 표시(의학적 판정 아님).
12. **기념일 수첩 (v3→v4 `/tools/`)**: `localStorage` 키 `giftrx:people`만 사용, 상단 배너 `D-N · 작년 선물과 겹치지 않게`.
13. **AI가 말해주지 않은 것 (v4)**: `gift_answers.py`의 `CAUTIONS` 6항목(정규식 6개)으로 `gift-answers/*.json`의 `responses[].response_text`를 결정적으로 셉니다. 항목별 `count/84`, 질문별 `counts`, 일치 표현·문맥(snippet)을 보관하고 `/unspoken/`·질문별 페이지·홈에 그대로 표시합니다.

같은 입력에는 같은 처방전이, 입력(수령인·상황·예산·걱정)이 다르면 다른 처방전이 나옵니다(390조합). 결과는 URL 쿼리(`/result/?s=…&b=…&c=…`)로 복원됩니다.

## 3. AI 도구 활용 범위

- 이 MVP의 **코드·문구 초안·디자인 요소는 AI 코딩 도구(Claude, Anthropic)의 도움으로 작성**했습니다. 공모전 개발 트랙은 “AI 코딩 도구 사용 가능”입니다.
- **런타임에 생성형 AI를 호출하지 않습니다.** 화면의 모든 수치·질문·브랜드·순위·답변 원문은 GenRank.com API v2 스냅샷에서 나온 것이고, 처방 규칙과 주의 셈 규칙은 `scripts/dataset.py`·`gift_answers.py`·`config.py`의 결정적 코드입니다. 지어낸 브랜드·지어낸 수치는 없습니다.
- GenRank 데이터가 아닌 것: **참고 가격대 가이드**, **피해야 할 선물 이유**, **체크리스트**, **건네는 말**, 상황 소개 문구, **정규식 O/X 판정**, **공식 자료 링크** — 화면과 `/about/`에 그렇게 표시합니다.

## 4. 개인정보·키 관리

- API 키는 환경변수 `GENRANK_API_KEY`로만 읽습니다. 저장소·`dist/`·스냅샷 어디에도 키 평문이 없습니다.
- 로그인·결제·분석 도구·추적 없음. 선택 조건은 결과 링크에 담기고, 체크리스트·최근 처방전·기념일 수첩은 브라우저 `localStorage`(`giftrx:people`·`giftrx:recent`·`giftrx:checks`)에만 저장됩니다. `.ics`·PNG 카드는 브라우저에서 바로 만들어 내려받습니다.

## 5. 배포

Cloudflare Pages(**Direct Upload**)로 올린 정적 사이트입니다.

- 배포 주소: **https://genrank-gift-rx.pages.dev**
- 빌드 명령: `python3 scripts/build_site.py --site-url https://genrank-gift-rx.pages.dev` → `dist/` 업로드
- 체크 경로: `/`, `/unspoken/`, `/unspoken/food-wine-best-wine-gift/`, `/status/`, `/tools/`, `/result/?s=parents-birthday&b=5-10&c=taste`, `/situations/parents-birthday/`, `/c/products-food-tea/`, `/brand/osulloc/`, `/q/food-wine-best-wine-gift/`, `/sitemap.xml`, `/robots.txt`, `/assets/gift-data.json`
- 공모전 제출 양식(개발 트랙, https://www.genrank.com/ko-kr/contest/submit/dev): 작품 이름 · GitHub 커밋 주소 · 배포 주소 · 시연 영상 주소 · 소셜 게시물 주소(선택) · 설명(2,000자) · 쓴 AI 도구와 남의 자료(선택, 500자).

## 6. 알려진 한계

- **정규식 키워드 셈의 한계**: 표현이 다르면 같은 뜻이어도 놓칩니다(예: 돌려 말한 주의). 숫자는 응답 원문에서 기계적으로 센 결과이며, 질문별 페이지에서 원문 전체와 일치 문맥을 직접 확인할 수 있습니다.
- **두 측정 주의 차이**: 처방 스냅샷(브랜드·질문)은 **2026-12-20 주 · 방법론 v7.2**(스냅샷 2026-12-25), AI 답변 원문 집계는 **2026-12-27 주 · 방법론 v7.3**(조회 2026-12-27 07:39 KST)입니다. 한 줄 표기: “처방 스냅샷 2026-12-20 주 · 방법론 v7.2 / AI 답변 원문 집계 2026-12-27 주 · 방법론 v7.3”.
- **집계 범위 밖 주의**: 음주·과음 자체 주의 항목은 본 6종 집계 범위에 포함되지 않습니다(방법론 한계). 이 숫자들은 의학적 판정이 아니라 답변 원문에 표현이 있는지 센 **확인 필요 신호**입니다.
- **선물 지뢰 검사 판정**은 서비스 자체 규칙의 참고 지수이며 GenRank 데이터가 아닙니다. **건강·알레르기·안전 정보는 ‘확인 필요 신호’로만 표시하고 안전을 보장하지 않습니다(의학적 판정 아님).**
- 가격·재고·구성은 판매처 사정으로 바뀌며 실시간 조회하지 않습니다. 가격은 GenRank 데이터에 없는 **참고 가이드**입니다.
- 브랜드 overview에서 상위 3곳만 스냅샷에 담으므로 질문 페이지의 브랜드별 언급은 해당 카테고리 상위 3곳에 한정됩니다.
- 오늘(12/27, 일요일)은 GenRank 개발 트랙 키의 일일 한도가 100건이라 `questions/{slug}/results` 14건과 `--check` 1건만 사용했습니다(월 한도 10,000건 중 잔여 9,886건). 일요일에는 자동 갱신을 돌리지 말고 평일(월~토)에 돌리세요.
