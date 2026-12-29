# -*- coding: utf-8 -*-
"""선물 실패 방지 처방전 — 편집 설정(수령인·상황·예산·카테고리 가이드).

이 파일의 카테고리 가격대(tip/care/price)는 GenRank.com 데이터가 아닌
서비스 자체의 '참고용 가이드'이며 화면에서도 그렇게 표시한다.
GenRank.com 에서 오는 값(순위·언급률·질문·브랜드)은 전부 스냅샷 JSON 에서 읽는다.
"""

SERVICE_NAME = "선물 실패 방지 처방전 · GiftRx"
SERVICE_HERO_TITLE = "선물, 실패하기 전에 처방받으세요"
SERVICE_HERO_SUB = "상대와 상황만 고르면, 피해야 할 선물과 안전한 대안을 알려드립니다."
SERVICE_HERO_CTA = "30초 처방 시작하기"
SERVICE_TAGLINE = "받는 분·상황·예산·걱정만 고르면, AI 6곳이 가장 많이 언급한 브랜드로 실패 확률을 줄이는 선물 3안을 처방합니다."
# 배포 시 --site-url 로 바꾼다 (canonical / og:url / sitemap 용)
DEFAULT_SITE_URL = "https://genrank-gift-rx.pages.dev"

GENRANK_BASE = "https://www.genrank.com/ko-kr"
GENRANK_CAT_URL = GENRANK_BASE + "/c/{key}"
GENRANK_BRAND_URL = GENRANK_BASE + "/e/{slug}"
GENRANK_QUESTION_URL = GENRANK_BASE + "/q/{slug}"

MEASURED_WEEK = "2026-12-20"          # 한국 지수 최신 완료 주 (일요일 시작 주)
PREVIOUS_WEEK = "2026-12-13"
METHODOLOGY_VERSION = "7.2"

# ── 받는 분(수령인) ────────────────────────────────────────────────────────────
PERSONAS = [
    {
        "id": "parents", "name": "부모님", "short": "부모님",
        "line": "건강과 고마움을 담아",
        "desc": "생신·어버이날·명절, 부모님께 드릴 선물",
        "categories": [
            "products-health-vitamins", "products-health-massage", "products-food-tea",
            "products-food-wine", "products-food-spirits", "products-beauty-devices",
            "products-health-sleep", "products-food-makgeolli", "products-home-appliances-small",
        ],
    },
    {
        "id": "lovers", "name": "연인·배우자", "short": "연인·배우자",
        "line": "설렘과 마음을 확인하는 날",
        "desc": "기념일·생일, 가장 가까운 사람에게",
        "categories": [
            "products-beauty-fragrance", "products-fashion-jewelry", "products-fashion-watches",
            "products-food-chocolate", "products-beauty-lip", "products-beauty-skincare",
            "products-fashion-bags", "services-beauty-spa", "services-events-florists",
        ],
    },
    {
        "id": "newlyweds", "name": "집들이·신혼", "short": "집들이·신혼",
        "line": "새 살림에 바로 쓰이는 것",
        "desc": "집들이·결혼·신혼집 축하 선물",
        "categories": [
            "products-home-tableware", "products-home-cookware", "products-home-decor",
            "products-home-bedding", "products-home-lighting", "products-home-coffee-machines",
            "products-home-garden", "products-home-grills",
        ],
    },
    {
        "id": "colleagues", "name": "직장동료·은사", "short": "직장동료·은사",
        "line": "적당한 거리, 실수 없는 선물",
        "desc": "직장동료·선후배·스승께 드릴 선물",
        "categories": [
            "products-food-coffee", "products-food-tea", "products-office-pens",
            "products-office-notebooks", "products-fashion-accessories", "products-beauty-bath",
            "products-food-snacks", "products-beauty-oral",
        ],
    },
    {
        "id": "kids", "name": "아이·조카", "short": "아이·조카",
        "line": "받으면 바로 웃는 것",
        "desc": "어린이날·생일·출산·돌 축하 선물",
        "categories": [
            "products-baby-toys", "products-baby-dolls", "products-baby-educational-toys",
            "products-baby-boardgames", "products-baby-clothing",
        ],
    },
    {
        "id": "pets", "name": "반려동물", "short": "반려동물",
        "line": "우리 집 막내를 위한 것",
        "desc": "반려견·반려묘 생일·입양 기념일 선물",
        "categories": [
            "products-pets-dog-food", "products-pets-cat-food", "products-pets-toys",
            "products-pets-health", "products-pets-grooming", "products-pets-beds",
            "products-pets-walking", "products-pets-tech", "products-pets-small-pets",
        ],
    },
    {
        "id": "hobby", "name": "취미·남성", "short": "취미·남성",
        "line": "장비욕을 자극하는 취미 선물",
        "desc": "골프·낚시·캠핑·오디오·게이밍 취미 선물",
        "categories": [
            "products-sports-golf", "products-sports-fishing", "products-sports-camping",
            "products-electronics-audio", "products-electronics-gaming", "products-electronics-peripherals",
            "products-beauty-mens", "products-sports-fitness", "products-electronics-wearables",
        ],
    },
]

# ── 예산대 ────────────────────────────────────────────────────────────────────
# lo/hi 단위: 만원. hi=None 이면 상한 없음.
# 예산 미정('any')일 때의 적정 참고 가격대 상한(만원) — GenRank 데이터가 아닌 서비스 가이드.
# 참고 가격대 max가 이 상한을 넘는 카테고리(안마의자 300만·명품 주얼리 200만 등)는 예산 미정 처방에서 뒤로 뺀다.
ANY_BUDGET_MAX = 30
ANY_BUDGET_MIN = 1

BUDGETS = [
    {"id": "any", "label": "아직 미정", "short": "예산 미정", "lo": None, "hi": None, "desc": "적정 상한(참고 30만원 이내) 우선 처방"},
    {"id": "under3", "label": "3만원 이하", "short": "3만원 이하", "lo": 0, "hi": 3, "desc": "가볍게 건네는 선물"},
    {"id": "3-5", "label": "3~5만원", "short": "3~5만원", "lo": 3, "hi": 5, "desc": "가장 흔한 선물 예산"},
    {"id": "5-10", "label": "5~10만원", "short": "5~10만원", "lo": 5, "hi": 10, "desc": "정성과 실속 사이"},
    {"id": "10-20", "label": "10~20만원", "short": "10~20만원", "lo": 10, "hi": 20, "desc": "제대로 된 한 방"},
    {"id": "over20", "label": "20만원 이상", "short": "20만원 이상", "lo": 20, "hi": None, "desc": "오래 남는 큰 선물"},
]

# ── 선물 상황(SEO 랜딩) ───────────────────────────────────────────────────────
# focus: 이 상황에서 우선 볼 카테고리(앞일수록 중요). 전부 해당 수령인의 후보 카테고리 안에 있다.
# kw: 이 상황에서 소비자가 실제로 AI에 묻는 질문에 자주 나오는 말.
SITUATIONS = [
    {
        "slug": "parents-birthday", "persona": "parents", "menu": "부모님 생신", "cardName": "부모님 생신",
        "h1": "부모님 생신 선물, 무엇으로 드릴지 고민될 때",
        "title": "부모님 생신 선물 추천 — AI 6곳이 많이 언급한 브랜드 3안",
        "summary": "부모님 생신 선물을 고를 때 AI 6곳이 가장 많이 언급한 브랜드로 차·영양제·마사지기 등 3가지 처방을 만듭니다. 측정 주 2026-12-20, 출처: GenRank.com",
        "intro": "부모님 생신 선물은 오래 기억에 남는 자리입니다. 소비자가 실제로 AI에 묻는 질문(‘부모님 선물용 와인 추천해 줘’, ‘고급스러운 티 선물세트 추천해 줘’)과 2026-12-20 주 GenRank 한국 지수를 대조해 카테고리와 브랜드를 골랐습니다. 가격은 단정하지 않고, 실제 예산 질문이 있는 경우에만 근거로 표시합니다.",
        "focus": ["products-food-tea", "products-health-vitamins", "products-health-massage", "products-food-wine",
                   "products-beauty-devices", "products-health-sleep", "products-food-spirits",
                   "products-home-appliances-small", "products-food-makgeolli"],
        "kw": ["부모님", "선물용", "선물하기", "선물세트", "티 선물", "효도"],
        "timing": "생신 5~7일 전에는 주문하세요 (배송·포장 시간)",
        "note": "부모님은 취향보다 ‘건강하게 오래 쓰는 것’이 안전한 선택지입니다.",
    },
    {
        "slug": "parents-appreciation", "persona": "parents", "menu": "어버이날·효도", "cardName": "어버이날·효도",
        "h1": "어버이날·명절, 부모님께 드릴 효도 선물",
        "title": "어버이날·명절 부모님 선물 추천 — 효도 선물 세트 3안",
        "summary": "어버이날·명절 부모님 선물을 AI 6곳 언급 데이터로 골랐습니다. 홍삼·전통주·차·마사지기 중 3안과 구매 전 체크리스트. 출처: GenRank.com",
        "intro": "명절과 어버이날은 가족이 모이는 날입니다. 전통주 세트·홍삼·차처럼 ‘집에 놓고 같이 나누는’ 카테고리를 앞세우고, AI 6곳이 답변에서 가장 많이 언급한 브랜드를 붙였습니다.",
        "focus": ["products-health-vitamins", "products-food-makgeolli", "products-food-spirits", "products-food-tea",
                   "products-health-massage", "products-health-sleep", "products-home-appliances-small",
                   "products-food-wine", "products-beauty-devices"],
        "kw": ["명절", "전통주", "선물용", "선물세트", "부모님"],
        "timing": "명절·어버이날 7~10일 전에는 주문하세요 (택배 물량 급증)",
        "note": "가족과 나눠 먹거나 함께 쓰는 물건이 ‘혼자 받는 선물’보다 부담이 적습니다.",
    },
    {
        "slug": "lovers-anniversary", "persona": "lovers", "menu": "연인 기념일", "cardName": "연인 기념일",
        "h1": "연인·배우자 기념일 선물, 마음이 전해지는 3안",
        "title": "연인·배우자 기념일 선물 추천 — 꽃·주얼리·향수 3안",
        "summary": "연인·배우자 기념일 선물을 AI 6곳 언급 데이터로. 꽃다발·주얼리·향수·스파 중에서 예산에 맞는 3안과 체크리스트. 출처: GenRank.com",
        "intro": "기념일 선물의 단골은 꽃다발·주얼리·향수·스파입니다. AI 6곳이 ‘기념일 꽃다발 예쁘게 잘하는 꽃집 추천해 줘’, ‘커플링 인기 있는 브랜드’ 같은 질문에 답할 때 가장 많이 언급한 브랜드로 세 가지를 조합했습니다.",
        "focus": ["services-events-florists", "products-fashion-jewelry", "products-beauty-fragrance",
                   "services-beauty-spa", "products-food-chocolate", "products-fashion-watches",
                   "products-fashion-bags", "products-beauty-lip", "products-beauty-skincare"],
        "kw": ["기념일", "커플", "선물하기", "선물용", "꽃다발"],
        "timing": "꽃·스파는 예약·배달 마감이 있으니 2~3일 전에 확인하세요",
        "note": "꽃·스파는 당일 예약 마감이 빠릅니다. 가격대는 매장·시즌별로 크게 달라집니다.",
    },
    {
        "slug": "lovers-birthday", "persona": "lovers", "menu": "연인 생일", "cardName": "연인 생일",
        "h1": "연인 생일 선물, 취향을 맞히는 3가지 처방",
        "title": "연인 생일 선물 추천 — 향수·립·주얼리 예산별 3안",
        "summary": "연인 생일 선물을 예산별로. AI 6곳이 가장 많이 언급한 향수·립·초콜릿·주얼리 브랜드로 3안과 구매 전 체크리스트. 출처: GenRank.com",
        "intro": "향수·립·초콜릿처럼 가볍게 시작해 주얼리·시계까지. 연인 생일은 예산과 취향에 따라 답이 크게 갈리는 자리라, 예산을 바꾸면 처방 순서가 달라집니다.",
        "focus": ["products-beauty-fragrance", "products-beauty-lip", "products-food-chocolate",
                   "products-fashion-jewelry", "products-beauty-skincare", "products-fashion-watches",
                   "products-fashion-bags", "services-events-florists", "services-beauty-spa"],
        "kw": ["선물용", "선물하기", "향수", "립", "초콜릿", "커플"],
        "timing": "생일 3~5일 전에는 주문하세요 (향수·주얼리 각인은 더 여유 있게)",
        "note": "향수는 좋아하는 향 계열(우디·플로럴·시트러스)을 먼저 확인하는 것이 가장 중요합니다.",
    },
    {
        "slug": "wedding-housewarming", "persona": "newlyweds", "menu": "결혼·신혼집", "cardName": "결혼·신혼집",
        "h1": "결혼·신혼집 축하 선물, 새 살림에 바로 쓰이는 것",
        "title": "결혼·신혼집 축하 선물 추천 — 식기·침구·커피머신 3안",
        "summary": "결혼·신혼집 축하 선물을 AI 6곳 언급 데이터로. 신혼부부가 실제로 쓰는 식기·침구·커피머신 3안. 출처: GenRank.com",
        "intro": "신혼집 선물은 예쁜 것보다 ‘바로 쓰이는’ 것이 남습니다. AI 6곳이 ‘신혼부부가 쓰기 좋은 감성 도자기 식기 세트 추천해 줘’ 같은 질문에 답할 때 많이 언급한 식기·침구·커피머신 브랜드를 담았습니다.",
        "focus": ["products-home-tableware", "products-home-bedding", "products-home-cookware",
                   "products-home-coffee-machines", "products-home-lighting", "products-home-decor",
                   "products-home-garden", "products-home-grills"],
        "kw": ["신혼", "집들이", "선물", "혼수", "식기"],
        "timing": "결혼식 1~2주 전에는 주문하세요 (신혼여행·이사 일정 겹침)",
        "note": "신혼집 선물은 ‘이미 산 것’을 피하는 게 절반입니다. 세트 구성·색상을 미리 물어보세요.",
    },
    {
        "slug": "housewarming", "persona": "newlyweds", "menu": "집들이", "cardName": "집들이",
        "h1": "집들이 선물, 부담스럽지 않으면서 센스 있는 것",
        "title": "집들이 선물 추천 — 수건·인테리어 소품·식기 3안",
        "summary": "집들이 선물을 AI 6곳 언급 데이터로. 수건 세트·인테리어 소품·식기 등 3안과 예산별 가이드. 출처: GenRank.com",
        "intro": "집들이 선물의 정답은 ‘소모품’과 ‘오래 쓰는 것’ 사이에 있습니다. ‘집들이 선물용 수건 세트 추천해 줘’, ‘집들이 선물용 인테리어 소품 브랜드 추천해 줘’ 같은 질문과 주간 지수를 함께 보았습니다.",
        "focus": ["products-home-bedding", "products-home-decor", "products-home-tableware",
                   "products-home-lighting", "products-home-garden", "products-home-cookware",
                   "products-home-grills", "products-home-coffee-machines"],
        "kw": ["집들이", "선물용", "선물", "수건", "인테리어"],
        "timing": "집들이 하루 전에는 도착하게 주문하세요",
        "note": "집들이 선물은 ‘집에 이미 있을 수 있는 것’을 조심해야 합니다. 소모품부터 생각해 보세요.",
    },
    {
        "slug": "thank-you", "persona": "colleagues", "menu": "은사·스승 감사", "cardName": "은사·스승 감사",
        "h1": "스승의 날·은사 감사 선물, 품위 있게",
        "title": "스승의 날·은사 감사 선물 추천 — 차·펜·다이어리 3안",
        "summary": "스승의 날·은사 감사 선물을 AI 6곳 언급 데이터로. 차·펜·다이어리·커피 중 품위 있는 3안과 체크리스트. 출처: GenRank.com",
        "intro": "은사 선물은 가격보다 ‘오래 곁에 두는 것’이 좋습니다. 차·펜·다이어리처럼 자주 쓰는 물건 중 AI 6곳이 가장 많이 언급한 브랜드를 골랐습니다.",
        "focus": ["products-food-tea", "products-office-pens", "products-office-notebooks",
                   "products-food-coffee", "products-fashion-accessories", "products-beauty-bath",
                   "products-food-snacks", "products-beauty-oral"],
        "kw": ["선물하기", "선물", "펜", "다이어리", "스승"],
        "timing": "스승의 날 5~7일 전에는 주문하세요",
        "note": "은사 선물은 과한 가격보다 ‘빨리 소비되지 않는 것’이 예의에 맞습니다.",
    },
    {
        "slug": "colleague-gift", "persona": "colleagues", "menu": "직장동료·선후배", "cardName": "직장동료·선후배",
        "h1": "직장동료·선후배 선물, 실수 없는 거리감",
        "title": "직장동료·선후배 선물 추천 — 커피·핸드크림·과자 3안",
        "summary": "직장동료·선후배 선물을 AI 6곳 언급 데이터로. 커피·핸드크림·과자·펜 등 3안과 적정 가격대 안내. 출처: GenRank.com",
        "intro": "직장 선물은 가격과 취향 모두 ‘적당히’가 중요합니다. 커피·핸드크림·과자처럼 나눠 쓰기 좋은 카테고리부터 3안을 만들었습니다.",
        "focus": ["products-food-coffee", "products-food-snacks", "products-beauty-bath",
                   "products-office-pens", "products-office-notebooks", "products-beauty-oral",
                   "products-fashion-accessories", "products-food-tea"],
        "kw": ["선물하기", "선물", "직장", "커피", "핸드크림"],
        "timing": "퇴사·승진·생일 등 날짜 3일 전에는 준비하세요",
        "note": "직장 선물은 ‘나눠 먹는 것’이 가장 안전합니다.",
    },
    {
        "slug": "kids-birthday", "persona": "kids", "menu": "어린이날·조카 생일", "cardName": "어린이날·조카 생일",
        "h1": "어린이날·조카 생일 선물, 받자마자 웃는 것",
        "title": "어린이날·조카 생일 선물 추천 — 장난감·교육 완구·보드게임 3안",
        "summary": "어린이날·조카 생일 선물을 AI 6곳 언급 데이터로. 장난감·교육 완구·보드게임·인형 3안과 연령 확인 체크리스트. 출처: GenRank.com",
        "intro": "아이 선물은 나이와 안전이 먼저입니다. ‘어린이날 선물로 인기 있는 장난감 추천해 줘’ 같은 질문과 AI 6곳의 언급을 바탕으로 장난감·교육 완구·보드게임을 담았습니다.",
        "focus": ["products-baby-toys", "products-baby-educational-toys", "products-baby-dolls",
                   "products-baby-boardgames", "products-baby-clothing"],
        "kw": ["어린이날", "아이", "아기", "선물", "유아"],
        "timing": "어린이날 7~10일 전에는 주문하세요 (품절·배송 지연 잦음)",
        "note": "아이 선물은 ‘권장 연령’ 표시가 가장 중요한 안전 정보입니다.",
    },
    {
        "slug": "baby-celebration", "persona": "kids", "menu": "출산·돌", "cardName": "출산·돌 축하",
        "h1": "출산·돌 축하 선물, 부모가 고마워하는 것",
        "title": "출산·돌 축하 선물 추천 — 아기 옷·장난감·애착인형 3안",
        "summary": "출산·돌 축하 선물을 AI 6곳 언급 데이터로. 아기 옷·장난감·애착인형·교육 완구 3안과 사이즈·안전 체크리스트. 출처: GenRank.com",
        "intro": "출산·돌 선물은 아이 옷·장난감·애착인형처럼 부모가 직접 고르기 바쁜 것부터. AI 6곳이 ‘아기 옷 선물하기 좋은 브랜드 뭐 있어?’ 같은 질문에 답할 때 언급한 브랜드를 모았습니다.",
        "focus": ["products-baby-clothing", "products-baby-toys", "products-baby-dolls",
                   "products-baby-educational-toys", "products-baby-boardgames"],
        "kw": ["아기", "돌", "선물", "신생아", "유아"],
        "timing": "출산·돌잔치 1주 전에는 주문하세요 (사이즈 교환 여유)",
        "note": "출산 초기에는 옷 사이즈가 금방 커집니다. 크게 사거나 교환권을 함께 챙기세요.",
    },
    {
        "slug": "holiday-gift", "persona": "parents", "menu": "명절 선물 세트", "cardName": "명절 선물",
        "h1": "명절 선물 세트, 격식과 실속 사이",
        "title": "명절 선물 세트 추천 — 전통주·차·홍삼 3안",
        "summary": "명절 선물 세트를 AI 6곳 언급 데이터로. 전통주·차·홍삼·위스키 중 3안과 배송 마감 체크리스트. 출처: GenRank.com",
        "intro": "명절 선물은 ‘세트’가 기본입니다. ‘명절 선물로 좋은 전통주 세트 추천해 줘’, ‘고급스러운 티 선물세트 추천해 줘’ 같은 질문과 주간 지수를 대조했습니다.",
        "focus": ["products-food-makgeolli", "products-food-tea", "products-health-vitamins",
                   "products-food-spirits", "products-food-wine", "products-health-massage",
                   "products-health-sleep", "products-home-appliances-small", "products-beauty-devices"],
        "kw": ["명절", "전통주", "선물세트", "선물용", "선물"],
        "timing": "명절 7~10일 전에는 주문하세요 (택배 마감이 빠릅니다)",
        "note": "명절 선물은 배송 마감이 가장 큰 변수입니다. 주문 후 운송장을 꼭 확인하세요.",
    },
    {
        "slug": "pet-birthday", "persona": "pets", "menu": "반려동물 생일", "cardName": "반려동물 생일",
        "h1": "반려동물 생일·입양 기념일 선물",
        "title": "반려동물 생일 선물 추천 — 간식·장난감·영양제 3안",
        "summary": "강아지·고양이 생일·입양 기념일 선물을 AI 6곳 언급 데이터로. 간식·장난감·영양제·미용용품 3안. 출처: GenRank.com",
        "intro": "우리 집 막내 생일은 간식·장난감·영양제로. 반려동물 선물 카테고리 9곳 중 AI 6곳이 가장 많이 언급한 브랜드를 담았습니다.",
        "focus": ["products-pets-toys", "products-pets-dog-food", "products-pets-cat-food",
                   "products-pets-health", "products-pets-grooming", "products-pets-tech",
                   "products-pets-walking", "products-pets-beds", "products-pets-small-pets"],
        "kw": ["강아지", "고양이", "반려", "간식"],
        "timing": "생일 3~5일 전에는 주문하세요 (간식·사료 유통기한 확인)",
        "note": "반려동물 선물은 알레르기·나이·크기를 먼저 확인해야 합니다.",
    },
    {
        "slug": "hobby-gift", "persona": "hobby", "menu": "취미·남성", "cardName": "취미·남성",
        "h1": "취미·관심사 선물, 장비 이름이 확실한 3안",
        "title": "취미·남성 선물 추천 — 골프·낚시·캠핑·오디오 3안",
        "summary": "골프·낚시·캠핑·오디오·게이밍 취미 선물을 AI 6곳 언급 데이터로. 장비 브랜드 3안과 옵션 확인 체크리스트. 출처: GenRank.com",
        "intro": "골프·낚시·캠핑·오디오·게이밍처럼 취미 선물은 장비 이름이 확실해야 합니다. AI 6곳이 가장 많이 언급한 브랜드로 3안을 만들었습니다.",
        "focus": ["products-sports-golf", "products-sports-fishing", "products-sports-camping",
                   "products-electronics-audio", "products-electronics-gaming", "products-electronics-peripherals",
                   "products-beauty-mens", "products-sports-fitness", "products-electronics-wearables"],
        "kw": ["가성비", "선물", "입문", "골프", "캠핑", "낚시"],
        "timing": "취미 장비는 모델·옵션이 많습니다. 3~5일 전에 재고를 확인하세요",
        "note": "취미 장비는 ‘이미 가진 모델’을 피하는 게 가장 중요합니다. 모델명을 직접 확인하세요.",
    },
]

# ── 주문 마감일 역산용 상황별 주문 여유(영업일, 주말·공휴일 제외) ──────────────
# (늦어도 이만큼 전, 여유 있게 이만큼 전) — 각 상황 timing 문구에서 뽑았다.
SITUATION_LEAD = {
    "parents-birthday": (5, 7),
    "parents-appreciation": (7, 10),
    "lovers-anniversary": (2, 3),
    "lovers-birthday": (3, 5),
    "wedding-housewarming": (10, 14),
    "housewarming": (1, 2),
    "thank-you": (5, 7),
    "colleague-gift": (3, 3),
    "kids-birthday": (7, 10),
    "baby-celebration": (5, 7),
    "holiday-gift": (7, 10),
    "pet-birthday": (3, 5),
    "hobby-gift": (3, 5),
}
DEFAULT_LEAD = (3, 5)

# 실패 위험 태그 한글 표기 (금지 목록의 '규칙 근거'에 쓴다)
RISK_TAG_KO = {
    "taste": "취향 의존", "size": "사이즈·호수 맞춤", "personal": "개인 취향",
    "durable": "내구재·중복 위험", "expensive": "고가", "wide": "가격 폭 큼",
}

# ── 청탁금지법(김영란법) 참고 기준 ──────────────────────────────────────────────
# 부정청탁 및 금품등 수수의 금지에 관한 법률 시행령 [별표 1] (2024.8.27. 개정 시행) 기준.
# 법률 자문이 아닌 참고 안내 — 화면에서도 그렇게 표시한다.
LEGAL = {
    "name": "청탁금지법(김영란법)",
    "gift": "선물 1회 5만원 이하",
    "agri": "농수산물·농수산가공품(그 상품권 포함) 평상시 15만원, 설·추석 기간 30만원 이하",
    "meal": "음식물 5만원",
    "condolence": "경조사비 축의금·조의금 5만원, 화환·조화 10만원",
    "excluded": "백화점·온누리·문화상품권 등 금액상품권은 선물 가액에서 제외",
    "non_duty": "직무 관련성이 없는 공직자 등에게는 100만원 이하",
    "note": "직무 관련성과 상대방이 공직자등(공직자·교원·언론인 등)에 해당하는지에 따라 달라집니다. 참고용이며 최종 판단은 국민권익위 안내와 소속 기관 규정을 확인하세요.",
    "asof": "2024.8.27. 시행령 개정 기준",
    "url": "https://www.law.go.kr/법령/부정청탁및금품등의수수의금지에관한법률시행령",
}

# ── 카테고리 참고 가이드 (GenRank 데이터 아님 · 서비스 자체 참고용) ────────────
# min/max: 만원 단위 참고 가격대(대표 상품 기준, 매우 대략적). tip: 선물 포인트. care: 이 카테고리 체크리스트.
CATEGORY_GUIDE = {
    "products-health-vitamins": {"min": 3, "max": 30, "tip": "홍삼·비타민처럼 매일 먹는 건강 선물", "care": "유통기한과 섭취 대상(임신·질환·복용 약)을 확인하세요"},
    "products-health-massage": {"min": 8, "max": 300, "tip": "어깨·종아리 마사지기부터 안마의자까지", "care": "설치 공간·무게·AS 기간을 확인하세요 (안마의자는 크기가 큽니다)"},
    "products-food-tea": {"min": 1.5, "max": 15, "tip": "티백·잎차 세트, 어르신이 부담 없이 드시기 좋음", "care": "유통기한과 포장 상태, 카페인 유무를 확인하세요"},
    "products-food-wine": {"min": 1.5, "max": 20, "tip": "레드·화이트·스파클링 중 취향 확인", "care": "와인 종류(레드/화이트)와 보관·배송 방식을 확인하세요"},
    "products-food-spirits": {"min": 3, "max": 30, "tip": "위스키·증류주, 취향이 확실한 분께", "care": "도수와 용량, 선물 포장 가능 여부를 확인하세요"},
    "products-beauty-devices": {"min": 10, "max": 40, "tip": "홈케어 뷰티 기기, 실용적인 효도 선물", "care": "사용 부위·부속품·보증 기간을 확인하세요"},
    "products-health-sleep": {"min": 3, "max": 30, "tip": "수면안대·베개 등 숙면을 돕는 선물", "care": "사이즈와 소재, 세탁 가능 여부를 확인하세요"},
    "products-food-makgeolli": {"min": 1.5, "max": 8, "tip": "전통주 세트, 명절 선물로 격식 있음", "care": "도수·용량·배송 시 파손 보상 여부를 확인하세요"},
    "products-home-appliances-small": {"min": 3, "max": 30, "tip": "에어프라이어·쿠쿠 등 생활 가전", "care": "가전은 설치·AS·전압을 확인하세요"},
    "products-beauty-fragrance": {"min": 5, "max": 30, "tip": "향수, 취향을 가장 많이 타는 선물", "care": "좋아하는 향 계열(우디/플로럴/시트러스)과 용량을 확인하세요"},
    "products-fashion-jewelry": {"min": 10, "max": 200, "tip": "반지·목걸이 등 오래 남는 선물", "care": "반지 호수·소재(금/은/도금)·각인 여부를 확인하세요"},
    "products-fashion-watches": {"min": 15, "max": 200, "tip": "시계, 격식 있는 자리에 어울림", "care": "손목 둘레·줄 길이 조절·보증서를 확인하세요"},
    "products-food-chocolate": {"min": 1, "max": 5, "tip": "초콜릿, 가볍게 마음을 전할 때", "care": "유통기한·보냉 배송 여부를 확인하세요"},
    "products-beauty-lip": {"min": 1, "max": 4, "tip": "립 메이크업, 가벼운 선물에 좋음", "care": "색상·피부 톤·향을 확인하세요"},
    "products-beauty-skincare": {"min": 1.5, "max": 6, "tip": "스킨케어 세트, 매일 쓰는 실용 선물", "care": "피부 타입·성분(알레르기)·유통기한을 확인하세요"},
    "products-fashion-bags": {"min": 20, "max": 300, "tip": "가방·지갑, 오래 쓰는 선물", "care": "가방 크기·수납·소재와 교환 규정을 확인하세요"},
    "services-beauty-spa": {"min": 5, "max": 30, "tip": "스파·마사지, 함께 가는 경험 선물", "care": "예약 가능 시간·주차·커플룸 여부를 확인하세요"},
    "services-events-florists": {"min": 3, "max": 15, "tip": "꽃다발·꽃바구니, 기념일 단골", "care": "배달 시간·꽃 종류·꽃이 시들었을 때 보상 규정을 확인하세요"},
    "products-home-tableware": {"min": 2, "max": 20, "tip": "식기 세트, 신혼·집들이 단골", "care": "세트 구성(인원)·식기세척기 사용 가능 여부를 확인하세요"},
    "products-home-cookware": {"min": 2, "max": 15, "tip": "조리도구, 요리하는 분께 실용적", "care": "재질(스텐/무쇠/코팅)·인덕션 사용 여부를 확인하세요"},
    "products-home-decor": {"min": 1, "max": 10, "tip": "인테리어 소품, 집들이 센스 선물", "care": "집 인테리어 색감·크기를 확인하세요"},
    "products-home-bedding": {"min": 3, "max": 20, "tip": "수건·침구, 집들이 안전한 선택", "care": "침구 사이즈(싱글/퀸/킹)·소재를 확인하세요"},
    "products-home-lighting": {"min": 1, "max": 15, "tip": "조명, 분위기를 바꾸는 선물", "care": "전구 규격·밝기·설치 방식(스탠드/벽등)을 확인하세요"},
    "products-home-coffee-machines": {"min": 10, "max": 100, "tip": "커피머신, 매일 쓰는 홈카페 선물", "care": "캡슐 호환 여부·물탱크 크기·AS를 확인하세요"},
    "products-home-garden": {"min": 1, "max": 10, "tip": "원예·식물, 집들이 신선한 선택", "care": "키우기 난이도·햇빛·배송 중 파손 여부를 확인하세요"},
    "products-home-grills": {"min": 5, "max": 30, "tip": "그릴, 가족 모임에 좋은 선물", "care": "인원수·전기/가스 방식·세척 편의성을 확인하세요"},
    "products-food-coffee": {"min": 1, "max": 5, "tip": "원두·드립백, 직장 동료에게 무난", "care": "원두 분쇄도·로스팅 날짜·유통기한을 확인하세요"},
    "products-office-pens": {"min": 0.5, "max": 3, "tip": "펜, 은사·선후배에게 품위 있는 선물", "care": "잉크 종류(만년필/볼펜)·각인 여부를 확인하세요"},
    "products-office-notebooks": {"min": 0.5, "max": 3, "tip": "노트·다이어리, 새해·입학 선물", "care": "내지(줄노트/무지)·사이즈·표지 재질을 확인하세요"},
    "products-fashion-accessories": {"min": 3, "max": 30, "tip": "스카프·잡화, 격식 있는 선물", "care": "소재·색상·사이즈를 확인하세요"},
    "products-beauty-bath": {"min": 1, "max": 4, "tip": "핸드크림·바디케어, 선물하기 좋은 소모품", "care": "향·용량·피부 민감도를 확인하세요"},
    "products-food-snacks": {"min": 1, "max": 3, "tip": "과자·스낵 세트, 나눠 먹기 좋음", "care": "유통기한·알레르기 성분·개별 포장 여부를 확인하세요"},
    "products-beauty-oral": {"min": 2, "max": 20, "tip": "구강 케어, 실용적인 선물", "care": "칫솔 호환·배터리 방식·교체 주기를 확인하세요"},
    "products-baby-toys": {"min": 1, "max": 10, "tip": "장난감, 어린이날 단골 선물", "care": "권장 연령·KC 인증·작은 부품 여부를 확인하세요"},
    "products-baby-dolls": {"min": 1, "max": 8, "tip": "인형·피규어, 캐릭터를 좋아하는 아이에게", "care": "권장 연령·크기·세탁 가능 여부를 확인하세요"},
    "products-baby-educational-toys": {"min": 1, "max": 10, "tip": "교육·STEM 완구, 부모가 반기는 선물", "care": "권장 연령·구성품·배터리 필요 여부를 확인하세요"},
    "products-baby-boardgames": {"min": 1, "max": 5, "tip": "보드게임, 온 가족이 함께", "care": "인원수·플레이 시간·권장 연령을 확인하세요"},
    "products-baby-clothing": {"min": 1, "max": 5, "tip": "아기 옷, 실용적인 출산·돌 선물", "care": "사이즈(개월 수)·소재(순면)·교환 가능 여부를 확인하세요"},
    "products-pets-dog-food": {"min": 1, "max": 8, "tip": "강아지 사료·간식", "care": "체중·나이·알레르기와 유통기한을 확인하세요"},
    "products-pets-cat-food": {"min": 1, "max": 8, "tip": "고양이 사료·간식", "care": "나이·요로 건강·기호성을 확인하세요"},
    "products-pets-toys": {"min": 0.5, "max": 3, "tip": "반려동물 장난감", "care": "크기·소재(파손 시 삼킬 위험)를 확인하세요"},
    "products-pets-health": {"min": 1, "max": 5, "tip": "반려동물 영양제", "care": " 급여량·복용 중인 약·수의사 상담 여부를 확인하세요"},
    "products-pets-grooming": {"min": 0.5, "max": 5, "tip": "미용용품, 장모종에게 특히 유용", "care": "반려동물 털 길이·크기에 맞는지 확인하세요"},
    "products-pets-beds": {"min": 1, "max": 8, "tip": "방석·이동장·배변용품", "care": "체중·크기·세탁 가능 여부를 확인하세요"},
    "products-pets-walking": {"min": 1, "max": 5, "tip": "하네스·산책용품", "care": "목둘레·가슴둘레를 재서 주문하세요"},
    "products-pets-tech": {"min": 5, "max": 70, "tip": "자동 급식기·캠 등 펫테크", "care": "와이파이·전원·앱 지원·AS를 확인하세요"},
    "products-pets-small-pets": {"min": 1, "max": 8, "tip": "조류·어류·소동물 용품", "care": "사육 환경(수조 크기·온도)에 맞는지 확인하세요"},
    "products-sports-golf": {"min": 3, "max": 100, "tip": "골프 장비, 취미가 확실한 분께", "care": "성별·오른손/왼손·클럽 스펙을 확인하세요"},
    "products-sports-fishing": {"min": 2, "max": 30, "tip": "낚시 장비", "care": "낚시 방식(민물/바다)·로드 길이·릴 방향을 확인하세요"},
    "products-sports-camping": {"min": 2, "max": 50, "tip": "캠핑·등산 장비", "care": "인원수·계절·무게와 수납 크기를 확인하세요"},
    "products-electronics-audio": {"min": 3, "max": 50, "tip": "헤드폰·이어폰·스피커", "care": "기기 호환(USB-C/블루투스)·노이즈캔슬링 여부를 확인하세요"},
    "products-electronics-gaming": {"min": 10, "max": 100, "tip": "게이밍 장비, 게이머에게 확실한 선물", "care": "기종 호환(PC/콘솔)·지역 코드·보증을 확인하세요"},
    "products-electronics-peripherals": {"min": 2, "max": 20, "tip": "키보드·마우스, 재택·사무용 선물", "care": "연결 방식(무선/유선)·배열(풀배열/텐키리스)을 확인하세요"},
    "products-beauty-mens": {"min": 1, "max": 6, "tip": "남성 화장품·올인원", "care": "피부 타입·향·성분을 확인하세요"},
    "products-sports-fitness": {"min": 2, "max": 30, "tip": "홈트·피트니스 기구", "care": "설치 공간·하중·소음과 AS를 확인하세요"},
    "products-electronics-wearables": {"min": 10, "max": 50, "tip": "스마트워치·밴드", "care": "스마트폰 호환(OS)·밴드 크기·방수 등급을 확인하세요"},
}

# ── 공통 체크리스트 ────────────────────────────────────────────────────────────
GENERIC_CHECKLIST = [
    {"id": "price", "text": "최종 가격은 구매처에서 확인하세요 — 이 처방의 가격대는 GenRank 데이터가 아닌 참고용 가이드입니다"},
    {"id": "option", "text": "세트 구성·옵션·사이즈·용량을 주문 전에 한 번 더 확인하세요"},
    {"id": "return", "text": "교환·환불 규정을 확인하세요 (포장 개봉·각인 시 교환 불가인 경우가 있습니다)"},
    {"id": "taste", "text": "받는 분이 이미 가진 물건이나 취향과 겹치지 않는지 확인하세요"},
    {"id": "receipt", "text": "영수증·교환권은 따로 챙겨 두세요"},
]

# 상황별 체크리스트 앞에 붙는 항목
SITUATION_CHECKLIST = {
    "parents-birthday": [{"id": "ship", "text": "생신 5~7일 전에는 주문하고, 배송 도착 예정일을 확인하세요"}],
    "parents-appreciation": [{"id": "ship", "text": "명절·어버이날 7~10일 전에는 주문하세요. 택배 물량이 몰립니다"}],
    "lovers-anniversary": [{"id": "ship", "text": "꽃·스파는 예약·배달 마감 시간을 미리 확인하세요"}],
    "lovers-birthday": [{"id": "ship", "text": "생일 3~5일 전에는 주문하세요. 각인·포장은 더 여유 있게"}],
    "wedding-housewarming": [{"id": "ship", "text": "결혼식 1~2주 전에는 주문하세요. 신혼부부 일정과 겹칩니다"}],
    "housewarming": [{"id": "ship", "text": "집들이 하루 전에는 도착하게 배송 예정일을 확인하세요"}],
    "thank-you": [{"id": "ship", "text": "스승의 날 5~7일 전에는 주문하세요"}],
    "colleague-gift": [{"id": "ship", "text": "날짜 3일 전에는 준비하세요. 배송이 늦을 수 있습니다"}],
    "kids-birthday": [{"id": "ship", "text": "어린이날 7~10일 전에는 주문하세요. 품절·배송 지연이 잦습니다"}],
    "baby-celebration": [{"id": "ship", "text": "출산·돌잔치 1주 전에는 주문하세요. 사이즈 교환 여유를 두세요"}],
    "holiday-gift": [{"id": "ship", "text": "명절 7~10일 전에는 주문하세요. 택배 마감이 빠릅니다"}],
    "pet-birthday": [{"id": "ship", "text": "생일 3~5일 전에는 주문하세요. 간식·사료 유통기한을 확인하세요"}],
    "hobby-gift": [{"id": "ship", "text": "취미 장비는 모델·옵션이 많습니다. 3~5일 전에 재고를 확인하세요"}],
}

# ── 가장 피하고 싶은 실패(걱정) ───────────────────────────────────────────────
# 1인칭 일상어. 처방 알고리드에서 카테고리 가점·감점과 '피해야 할 선물' 고르기에 쓰인다.
CONCERNS = [
    {"id": "taste", "label": "취향을 잘 몰라요", "short": "취향 모름",
     "line": "취향을 모르는 상대에게, 무난함이 필요한 상황입니다.",
     "avoidTitle": "취향을 모르면 피하는 게 나은 선물",
     "help": "향·색·사이즈처럼 취향 정보가 있어야 실패가 줄어드는 품목은 뒤로 뺐습니다.",
     "tags": ["taste", "size"]},
    {"id": "burden", "label": "너무 부담스러워 보일까 걱정돼요", "short": "부담스러움",
     "line": "가까운 사이라도 부담스러운 선물은 어색함을 남깁니다. 가격 부담과 개인 취향 의존도를 낮춰 골랐습니다.",
     "avoidTitle": "상대가 부담스러워할 수 있는 선물",
     "help": "가격대가 높거나 지나치게 개인적인 품목은 뒤로 뺐습니다.",
     "tags": ["expensive", "personal"]},
    {"id": "duplicate", "label": "이미 갖고 있을 것 같아요", "short": "이미 보유",
     "line": "이미 갖고 있을 가능성이 높은 물건은 피했습니다. 새로 생겨도 겹치지 않는 쪽으로 골랐습니다.",
     "avoidTitle": "이미 갖고 있을 수 있는 선물",
     "help": "한 번 사면 오래 쓰는 내구재는 뒤로 뺐습니다.",
     "tags": ["durable"]},
    {"id": "price", "label": "가격이 적정한지 모르겠어요", "short": "가격 판단",
     "line": "가격 판단이 어려운 상황이라, 예산 범위와 가격대 가이드가 겹치는 카테고리로 추렸습니다.",
     "avoidTitle": "가격 판단이 어려운 선물",
     "help": "같은 카테고리 안에서도 가격 차이가 큰 품목은 뒤로 뺐습니다.",
     "tags": ["wide"]},
    {"id": "none", "label": "딱히 없어요, 무난하게", "short": "걱정 없음",
     "line": "특별한 걱정 없이 무난하게 가는 상황입니다. 실패 확률을 줄이는 순서로 3안을 골랐습니다.",
     "avoidTitle": "이 상황에서 먼저 거르는 선물",
     "help": "겹치기 쉽거나 예산을 넘기 쉬운 품목은 뒤로 뺐습니다.",
     "tags": ["durable", "expensive"]},
]

# 카테고리별 '실패 위험' 태그와 한 줄 이유 (서비스 자체 판단 · GenRank 데이터 아님)
# tags: taste(취향) size(사이즈/호수) personal(개인적) durable(내구재) expensive(고가) wide(가격 폭 큼)
CATEGORY_RISK = {
    "products-health-vitamins": (["durable", "personal"], "섭취 대상·복용 중인 약을 확인해야 하고, 이미 먹고 있는 영양제와 겹치기 쉬워요"),
    "products-health-massage": (["expensive", "durable", "size"], "가이드상 8만~300만원대로 폭이 크고, 설치할 공간과 이미 가진 기기가 있는지 확인해야 해요"),
    "products-food-tea": (["taste"], "카페인·녹차/홍차 취향을 타니 무난한 세트가 안전해요"),
    "products-food-wine": (["taste", "personal"], "레드·화이트·스파클링과 단맛 여부를 모르면 남기 쉬워요"),
    "products-food-spirits": (["taste", "expensive"], "도수와 향(피트향 등)이 호불호를 크게 갈라요"),
    "products-beauty-devices": (["expensive", "personal", "durable"], "피부 고민·사용 습관이 맞지 않으면 집에서 안 쓰이기 쉬워요"),
    "products-health-sleep": (["durable", "size"], "이미 쓰는 베개·안대가 있거나 소재·높이 취향이 있어요"),
    "products-food-makgeolli": (["taste"], "도수와 단맛·탄산 여부가 갈려요"),
    "products-home-appliances-small": (["durable", "expensive"], "이미 가진 주방가전과 겹치기 쉬워요"),
    "products-beauty-fragrance": (["taste", "personal"], "향 계열(우디·플로럴·시트러스)을 모르면 호불호가 크게 갈립니다"),
    "products-fashion-jewelry": (["expensive", "personal", "size"], "디자인·소재(금/은/도금)·호수를 알아야 하고 가격대가 높아요"),
    "products-fashion-watches": (["expensive", "personal", "size", "wide"], "손목 둘레와 취향을 타고, 가이드상 15만~200만원대로 폭이 커요"),
    "products-food-chocolate": (["taste"], "단맛·카카오 함량을 타요"),
    "products-beauty-lip": (["taste", "personal"], "색상·피부 톤·향이 맞지 않으면 쓰지 않게 됩니다"),
    "products-beauty-skincare": (["taste", "personal"], "피부 타입·성분 알레르기가 있으면 쓰기 어렵습니다"),
    "products-fashion-bags": (["expensive", "personal", "wide"], "디자인·크기 취향을 크게 타고 가이드상 가격 폭이 커요"),
    "services-beauty-spa": (["personal", "taste"], "강도·향·시설 취향이 갈리고, 예약 시간에 맞춰 함께 가야 해요"),
    "services-events-florists": (["taste", "personal"], "꽃 종류·색 취향과 배달 시간이 맞지 않으면 아쉬워요"),
    "products-home-tableware": (["durable", "size", "taste"], "이미 세트가 있거나 인원·색상 취향이 다르면 겹쳐요"),
    "products-home-cookware": (["durable", "taste"], "코팅·재질(인덕션 호환)과 기존 냄비·팬과 겹치기 쉬워요"),
    "products-home-decor": (["durable", "taste"], "집 인테리어 색감과 맞아야 해요"),
    "products-home-bedding": (["durable", "size", "taste"], "침구 사이즈(싱글/퀸/킹)와 소재 취향을 타요"),
    "products-home-lighting": (["durable", "taste"], "전구 규격·설치 방식이 집에 맞아야 해요"),
    "products-home-coffee-machines": (["expensive", "durable", "wide"], "캡슐 호환·물탱크 크기와 이미 가진 기기 여부를 확인해야 해요"),
    "products-home-garden": (["durable", "taste"], "키우는 환경(햇빛·공간)과 식물 취향을 타요"),
    "products-home-grills": (["durable", "expensive"], "가족 인원과 이미 가진 조리기기와 겹치기 쉬워요"),
    "products-food-coffee": (["taste"], "원두 분쇄도와 산미·로스팅 취향을 타요"),
    "products-office-pens": (["taste", "durable"], "필기 습관(만년필·볼펜)을 타지만 가격 부담이 적어 무난해요"),
    "products-office-notebooks": (["taste"], "줄노트·무지, 사이즈 취향을 타요"),
    "products-fashion-accessories": (["taste", "personal"], "색상·소재 취향을 타요"),
    "products-beauty-bath": (["taste"], "향과 피부 민감도를 타요"),
    "products-food-snacks": (["taste"], "알레르기 성분만 확인하면 실패가 적어요"),
    "products-beauty-oral": (["durable"], "이미 쓰는 칫솔·구강기기가 있을 수 있어요"),
    "products-baby-toys": (["durable", "size"], "권장 연령이 맞지 않으면 쓰지 못하고, 이미 가진 장난감과 겹치기 쉬워요"),
    "products-baby-dolls": (["durable", "taste"], "좋아하는 캐릭터가 따로 있을 수 있어요"),
    "products-baby-educational-toys": (["durable", "size"], "권장 연령·구성품이 아이 발달 단계에 맞아야 해요"),
    "products-baby-boardgames": (["durable", "size"], "인원수·권장 연령이 가족 구성과 맞아야 해요"),
    "products-baby-clothing": (["size", "taste"], "월령별 사이즈와 소재를 맞춰야 하고 금방 작아져요"),
    "products-pets-dog-food": (["taste"], "체중·나이·알레르기에 따라 못 먹을 수 있어요"),
    "products-pets-cat-food": (["taste"], "나이·요로 건강에 따라 못 먹을 수 있어요"),
    "products-pets-toys": (["taste"], "크기·소재(파손 시 삼킴 위험)를 확인해야 해요"),
    "products-pets-health": (["taste"], "급여 중인 약·질환에 따라 주의가 필요해요"),
    "products-pets-grooming": (["taste", "durable"], "털 종류·크기에 맞지 않으면 쓰기 어려워요"),
    "products-pets-beds": (["durable", "size"], "체중·크기와 배변 습관을 확인해야 해요"),
    "products-pets-walking": (["size", "durable"], "목·가슴 둘레를 재서 주문해야 해요"),
    "products-pets-tech": (["expensive", "durable", "wide"], "가이드상 5만~70만원대로 폭이 크고 이미 있는 기기와 겹치기 쉬워요"),
    "products-pets-small-pets": (["taste"], "사육 환경(수조·온도)에 맞아야 해요"),
    "products-sports-golf": (["expensive", "taste", "durable", "wide"], "클럽 스펙(성별·오른손잡이·로프트)과 이미 가진 장비를 확인해야 해요"),
    "products-sports-fishing": (["taste", "durable"], "낚시 방식(민물/바다)과 장비 취향을 타요"),
    "products-sports-camping": (["durable", "expensive"], "인원수·계절·무게를 따져야 하고 이미 가진 장비가 있을 수 있어요"),
    "products-electronics-audio": (["expensive", "durable", "taste"], "기종 호환과 음향 취향을 타요"),
    "products-electronics-gaming": (["expensive", "durable", "wide"], "기종 호환(PC/콘솔)·지역 코드를 확인해야 해요"),
    "products-electronics-peripherals": (["durable", "taste"], "연결 방식·배열 취향을 타요"),
    "products-beauty-mens": (["taste", "personal"], "피부 타입·향에 따라 만족도가 갈려요"),
    "products-sports-fitness": (["durable", "expensive"], "설치할 공간과 소음, 이미 가진 기구를 확인해야 해요"),
    "products-electronics-wearables": (["expensive", "durable", "size"], "스마트폰 호환(OS)·밴드 크기와 방수 여부를 확인해야 해요"),
}

# ④ 건네는 말 — 상황별 카드 문구(조합마다 결정적으로 하나를 고른다)
CARD_MESSAGES = {
    "parents-birthday": ["늘 건강하시고 오래오래 곁에 있어 주세요. 생신 축하드려요.", "받으실 때마다 기분 좋으셨으면 해서 골랐어요. 늘 감사합니다."],
    "parents-appreciation": ["항상 든든한 버팀목이 되어 주셔서 감사합니다.", "맛있게 드시고 늘 건강하세요. 감사하는 마음을 담았습니다."],
    "lovers-anniversary": ["우리 함께한 시간이 늘 고마워. 오늘도 그리고 앞으로도 좋아해.", "네가 있어서 평범한 날도 기념일이 돼. 고마워."],
    "lovers-birthday": ["생일 축하해. 네가 좋아하는 것만 골라 담아 봤어.", "오늘 하루는 네가 제일 주인공이야. 생일 축하해."],
    "wedding-housewarming": ["새 출발을 진심으로 축하해요. 둘의 집이 늘 따뜻하길 바라요.", "새 살림에 보태는 마음이에요. 예쁘게 쓰세요."],
    "housewarming": ["집들이 축하해요. 새 집에서의 매일이 즐겁길 바라요.", "새 보금자리에 작은 마음을 보탭니다. 예쁘게 쓰세요."],
    "thank-you": ["가르침 잊지 않고 있습니다. 늘 건강하시길 바랍니다.", "선생님 덕분에 여기까지 왔습니다. 진심으로 감사드립니다."],
    "colleague-gift": ["그동안 수고 많으셨어요. 새 출발을 응원합니다.", "항상 고맙습니다. 작은 마음이에요. 맛있게 드세요."],
    "kids-birthday": ["생일 축하해! 올해도 신나게 놀자.", "어린이날 축하해요. 가지고 잘 놀았으면 좋겠어요!"],
    "baby-celebration": ["축하드려요! 아기가 건강하고 행복하게 자라길 바라요.", "예쁜 아기 탄생을 진심으로 축하합니다."],
    "holiday-gift": ["새해 복 많이 받으세요. 온 가족 건강하시길 바랍니다.", "명절 잘 보내세요. 정성 담아 준비했습니다."],
    "pet-birthday": ["우리 집 막내 생일 축하해! 오래오래 건강하게 함께하자.", "생일 축하해. 맛있는 거 잔뜩 먹자!"],
    "hobby-gift": ["취미 생활이 더 즐거워지라고 골랐어요. 즐겁게 써 주세요!", "마음에 들면 좋겠어요. 하나씩 써 보세요."],
}

# '선물' 언어가 들어간 active 질문 표시용 키워드
GIFT_QUESTION_KEYWORDS = ["선물", "집들이", "명절", "기념일", "어린이날", "신혼", "커플", "돌", "퇴사", "감사"]
SITUATION_GIFT_KEYS = ["선물", "선물하기", "선물용", "선물세트", "집들이", "명절", "기념일", "어린이날", "신혼", "커플"]

# 가격 표현이 있는 active 질문 파서 (만원 단위)
import re as _re
_PRICE_RANGE = _re.compile(r"(\d+)\s*만원\s*이하")
_PRICE_TIER = _re.compile(r"(\d+)\s*만원\s*대")
_PRICE_ONE = _re.compile(r"(?<![\d])만원\s*이하")
_VALUE = _re.compile(r"가성비|저렴|가격\s*합리적|가격\s*대비|알뜰")


def parse_budget_question(text):
    """질문 원문에서 예산 표현을 읽는다. 반환: {'max': N, 'n': 1} | {'tier': N} | {'value': True} | None"""
    m = _PRICE_RANGE.search(text)
    if m:
        return {"max": int(m.group(1))}
    if _PRICE_ONE.search(text):
        return {"max": 1}
    m = _PRICE_TIER.search(text)
    if m:
        return {"tier": int(m.group(1))}
    if _VALUE.search(text):
        return {"value": True}
    return None


def budget_matches(spec, budget):
    """예산 표현 스펙이 예산대(lo, hi)에 맞는지.

    'N만원 이하' 질문은 그 상한 N이 이 예산대의 안쪽/경계에 있을 때만 연결한다.
    (예: '10만원 이하' → 5~10만원 ✓, 3~5만원 ✗ / '200만원 이하' → 20만원 이상 ✓)
    'N만원대' 질문은 N이 예산대 안에 있을 때. '가성비' 질문은 5만원 이하 예산에만 약하게.
    """
    if not spec or budget["lo"] is None:
        return False
    lo, hi = budget["lo"], budget["hi"]
    if "max" in spec:
        m = spec["max"]
        return (lo < m <= hi) if hi is not None else (m >= lo)
    if "tier" in spec:
        n = spec["tier"]
        return (lo <= n < hi) if hi is not None else (n >= lo)
    if spec.get("value"):
        return hi is not None and hi <= 5
    return False

# ════════════════════════════════════════════════════════════════════════════
# v3 (2026-12-27) — 선물 지뢰 검사 · 원클릭 예시 · 기념일 수첩 · FAQ · 사례
# ════════════════════════════════════════════════════════════════════════════
SITE_UPDATED = "2026-12-27"

# ── 첫 화면 원클릭 예시 버튼 (실제 상황 그대로) ────────────────────────────────
EXAMPLES = [
    {"label": "내일이 동료 송별회 · 2만원 · 취향 모름", "href": "/result/?s=colleague-gift&b=under3&c=taste", "kind": "처방"},
    {"label": "설 앞두고 부모님 선물 · 건강식품 조심스러움", "href": "/mine/?q=건강식품&s=holiday-gift&b=5-10", "kind": "지뢰 검사"},
    {"label": "연인 생일 · 10~20만원 · 무난하게", "href": "/result/?s=lovers-birthday&b=10-20&c=none", "kind": "처방"},
    {"label": "집들이 · 3~5만원 · 이미 있을까 걱정", "href": "/result/?s=housewarming&b=3-5&c=duplicate", "kind": "처방"},
    {"label": "부모님 생신 · 5~10만원 · 취향을 잘 몰라요", "href": "/result/?s=parents-birthday&b=5-10&c=taste", "kind": "처방"},
    {"label": "은사 스승의 날 · 3~5만원 · 부담스러움", "href": "/result/?s=thank-you&b=3-5&c=burden", "kind": "처방"},
]

# ── 선물 지뢰 검사: 인기 검사 키워드 (첫 화면 칩) ───────────────────────────────
MINE_POPULAR = ["향수", "홍삼", "마사지기", "와인", "핸드크림", "다이어리", "커피", "꽃다발", "수건", "장난감", "주얼리", "위스키"]

# ── 선물 지뢰 검사: 위험 태그 → '이런 경우 피하세요' 문구 ────────────────────────
MINE_TAG_ADVICE = {
    "taste": "향·맛·색 같은 취향을 모르는 경우",
    "size": "사이즈·호수·인원을 모르는 경우",
    "personal": "개인 취향이 뚜렷한 경우",
    "durable": "이미 같은 물건을 갖고 있을 수 있는 경우",
    "expensive": "예산을 넘거나 부담스러워할 경우",
    "wide": "가격 폭이 커서 예산 판단이 어려운 경우",
}

# ── 선물 지뢰 검사: 키워드 → 카테고리 별칭 (긴 별칭 우선 매칭) ──────────────────
MINE_ALIASES = {
    "products-health-vitamins": ["비타민", "영양제", "홍삼", "건강식품", "건강기능식품", "오메가3", "유산균", "비타민C", "홍삼정", "보약", "건강 보조"],
    "products-health-massage": ["마사지기", "안마의자", "안마기", "목마사지", "발마사지", "어깨마사지", "마사지건", "마사지"],
    "products-food-tea": ["차", "티", "녹차", "홍차", "티백", "보이차", "허브차", "차세트", "티세트", "matcha", "말차"],
    "products-food-wine": ["와인", "레드와인", "화이트와인", "샴페인", "스파클링", "스파클링와인"],
    "products-food-spirits": ["위스키", "증류주", "보드카", "꼬냑", "브랜디", "럼주", "진"],
    "products-beauty-devices": ["뷰티디바이스", "미용기기", "고데기", "드라이기", "헤어드라이어", "피부관리기", "클렌징기기"],
    "products-health-sleep": ["수면용품", "수면안대", "안대", "귀마개", "베개", "수면등"],
    "products-food-makgeolli": ["막걸리", "전통주", "동동주", "탁주", "약주", "청주"],
    "products-home-appliances-small": ["소형가전", "주방가전", "에어프라이어", "토스터", "전기포트", "밥솥", "믹서기", "블렌더", "커피포트"],
    "products-beauty-fragrance": ["향수", "퍼퓸", "오드퍼퓸", "코롱", "바디미스트"],
    "products-fashion-jewelry": ["주얼리", "목걸이", "반지", "귀걸이", "팔찌", "커플링", "귀고리"],
    "products-fashion-watches": ["시계", "손목시계", "명품시계", "쿼츠", "오토매틱"],
    "products-food-chocolate": ["초콜릿", "초코", "초코렛", "캔디", "사탕", "젤리", "발렌타인"],
    "products-beauty-lip": ["립", "립스틱", "립글로스", "립밤", "립틴트", "틴트"],
    "products-beauty-skincare": ["스킨케어", "화장품", "크림", "로션", "세럼", "토너", "에센스", "마스크팩", "선크림", "앰플"],
    "products-fashion-bags": ["가방", "핸드백", "지갑", "카드지갑", "토트백", "크로스백", "백팩", "클러치"],
    "services-beauty-spa": ["스파", "마사지샵", "아로마", "온천", "스파권", "마사지권"],
    "services-events-florists": ["꽃", "꽃다발", "꽃바구니", "화환", "꽃집", "꽃꽂이"],
    "products-home-tableware": ["식기", "그릇", "접시", "컵", "머그컵", "텀블러", "와인잔", "드링크웨어", "냄비세트"],
    "products-home-cookware": ["조리도구", "프라이팬", "냄비", "주방용품", "베이킹", "식칼", "도마", "쿡웨어"],
    "products-home-decor": ["홈데코", "인테리어", "소품", "데코", "액자", "쿠션", "캔들", "디퓨저", "화병", "조화"],
    "products-home-bedding": ["침구", "수건", "타월", "이불", "담요", "베개커버", "매트리스", "수건세트"],
    "products-home-lighting": ["조명", "스탠드", "무드등", "램프", "전등", "무드램프"],
    "products-home-coffee-machines": ["커피머신", "에스프레소머신", "캡슐머신", "드립머신", "캡슐커피머신"],
    "products-home-garden": ["식물", "화분", "원예", "플랜테리어", "화초", "정원"],
    "products-home-grills": ["그릴", "바비큐", "바베큐", "bbq", "전기그릴"],
    "products-food-coffee": ["커피", "원두", "드립백", "콜드브루", "커피콩", "핸드드립"],
    "products-office-pens": ["펜", "만년필", "볼펜", "필기구", "샤프", "고급펜"],
    "products-office-notebooks": ["다이어리", "노트", "수첩", "플래너", "캘린더", "일기장"],
    "products-fashion-accessories": ["스카프", "머플러", "모자", "벨트", "넥타이", "장갑", "양산", "우산", "패션잡화", "잡화"],
    "products-beauty-bath": ["핸드크림", "바디로션", "배스", "바디케어", "비누", "입욕제", "핸드워시", "샤워젤", "바디워시"],
    "products-food-snacks": ["과자", "스낵", "쿠키", "스낵세트", "과자세트"],
    "products-beauty-oral": ["칫솔", "구강", "가글", "치약", "전동칫솔", "구강케어", "워터픽"],
    "products-baby-toys": ["장난감", "완구", "레고", "블록", "소꿉놀이"],
    "products-baby-dolls": ["인형", "피규어", "봉제인형", "애착인형", "캐릭터인형"],
    "products-baby-educational-toys": ["교육완구", "학습완구", "코딩완구", "자석블록", "STEM", "몬테소리"],
    "products-baby-boardgames": ["보드게임", "퍼즐", "젠가", "카드게임", "보드게임세트"],
    "products-baby-clothing": ["아기옷", "아기 옷", "유아복", "아동복", "돌옷", "유아동의류", "아기용품"],
    "products-pets-dog-food": ["강아지 사료", "개사료", "강아지 간식", "애견", "강아지", "멍멍이"],
    "products-pets-cat-food": ["고양이 사료", "고양이 간식", "캣푸드", "고양이", "냥이"],
    "products-pets-toys": ["반려동물 장난감", "강아지 장난감", "고양이 장난감", "펫토이"],
    "products-pets-health": ["반려동물 영양제", "강아지 영양제", "고양이 영양제", "펫 영양제", "반려동물 건강"],
    "products-pets-grooming": ["반려동물 미용", "강아지 미용", "고양이 미용", "미용가위", "펫브러시", "빗"],
    "products-pets-beds": ["방석", "하우스", "이동장", "켄넬", "배변패드", "강아지 집", "펫하우스"],
    "products-pets-walking": ["하네스", "목줄", "산책", "강아지 옷", "산책줄"],
    "products-pets-tech": ["자동급식기", "펫캠", "급식기", "반려동물 카메라", "펫테크"],
    "products-pets-small-pets": ["앵무새", "수조", "어항", "햄스터", "조류", "소동물", "토끼"],
    "products-sports-golf": ["골프", "골프채", "골프공", "골프장갑", "골프용품", "골프클럽"],
    "products-sports-fishing": ["낚시", "낚싯대", "릴", "미끼", "낚시용품", "낚시대"],
    "products-sports-camping": ["캠핑", "등산", "텐트", "침낭", "캠핑의자", "등산용품", "캠핑용품"],
    "products-electronics-audio": ["헤드폰", "이어폰", "헤드셋", "스피커", "오디오", "에어팟", "버즈", "블루투스 스피커"],
    "products-electronics-gaming": ["게이밍", "게임기", "닌텐도", "플레이스테이션", "콘솔", "게임패드", "그래픽카드"],
    "products-electronics-peripherals": ["키보드", "마우스", "주변기기", "무선마우스"],
    "products-beauty-mens": ["남성화장품", "남자화장품", "올인원", "남성 스킨", "남자 스킨"],
    "products-sports-fitness": ["홈트", "피트니스", "덤벨", "요가", "운동기구", "폼롤러", "헬스기구"],
    "products-electronics-wearables": ["스마트워치", "스마트밴드", "핏비트", "웨어러블", "밴드"],
}

# ── 선물 지뢰 검사: 건강·안전 '확인 필요' 고지 (안전 보장 아님) ─────────────────
MINE_HEALTH = {
    "products-health-vitamins": "건강기능식품은 알레르기·복용 중인 약·임신·질환에 따라 섭취가 달라질 수 있어요 — 안전을 보장하지 않으며, 구매 전 성분표와 섭취 대상을 확인해야 합니다.",
    "products-health-massage": "질환·임신·수술 이력이 있으면 사용 전 의사와 확인이 필요해요 — 안전을 보장하지 않습니다.",
    "products-beauty-devices": "피부 타입·피부 질환·복용 중인 약에 따라 자극이 될 수 있어요 — 사용 전 확인이 필요합니다.",
    "products-health-sleep": "목·허리 질환이나 수면 장애가 있으면 소재·높이를 전문가와 확인하세요 — 확인 필요.",
    "products-beauty-skincare": "피부 타입·성분 알레르기·유통기한을 확인하세요 — 안전을 보장하지 않습니다.",
    "products-beauty-lip": "색상·피부 톤·향·성분 알레르기를 확인하세요 — 확인 필요.",
    "products-beauty-bath": "향·성분 알레르기와 피부 민감도를 확인하세요 — 확인 필요.",
    "products-beauty-mens": "피부 타입·성분 알레르기·향을 확인하세요 — 확인 필요.",
    "products-food-wine": "음주 여부·도수·복용 중인 약(상호작용)을 확인하세요 — 임신 중이거나 약을 복용 중이면 주의가 필요합니다.",
    "products-food-spirits": "음주 여부·도수·복용 중인 약(상호작용)을 확인하세요 — 임신 중이거나 약을 복용 중이면 주의가 필요합니다.",
    "products-food-makgeolli": "음주 여부·도수·복용 중인 약(상호작용)을 확인하세요 — 임신 중이거나 약을 복용 중이면 주의가 필요합니다.",
    "products-food-snacks": "알레르기 성분(견과·유제품·밀)·유통기한을 확인하세요 — 확인 필요.",
    "products-food-chocolate": "알레르기 성분(견과·유제품)·카페인·유통기한을 확인하세요 — 확인 필요.",
    "products-food-tea": "카페인 민감도·수면 영향·임신 여부를 확인하세요 — 확인 필요.",
    "products-food-coffee": "카페인 민감도·수면 영향·임신 여부를 확인하세요 — 확인 필요.",
    "products-pets-health": "반려동물의 질환·복용 중인 약·알레르기를 수의사와 확인하세요 — 확인 필요.",
    "products-pets-dog-food": "체중·나이·알레르기·질환에 따라 맞지 않을 수 있어요 — 수의사·성분표 확인 필요.",
    "products-pets-cat-food": "나이·요로 건강·알레르기에 따라 맞지 않을 수 있어요 — 확인 필요.",
    "products-pets-toys": "파손 시 삼킬 수 있는 작은 부품과 소재를 확인하세요 — 확인 필요.",
    "products-baby-toys": "권장 연령·KC 인증·작은 부품 여부를 확인하세요 — 안전 인증 확인 필요.",
    "products-baby-dolls": "권장 연령·KC 인증·세탁 가능 여부를 확인하세요 — 확인 필요.",
    "products-baby-educational-toys": "권장 연령·KC 인증·작은 부품 여부를 확인하세요 — 확인 필요.",
    "products-baby-boardgames": "권장 연령·인원수·작은 부품 여부를 확인하세요 — 확인 필요.",
    "products-baby-clothing": "월령별 사이즈·소재(순면)·KC 인증 여부를 확인하세요 — 확인 필요.",
    "products-home-appliances-small": "전압·KC 인증·AS 기간을 확인하세요 — 확인 필요.",
    "products-home-coffee-machines": "전압·KC 인증·캡슐 호환·AS를 확인하세요 — 확인 필요.",
    "products-electronics-audio": "기기 호환·KC 인증·보증 기간을 확인하세요 — 확인 필요.",
    "products-electronics-gaming": "기종 호환·KC 인증·보증 기간을 확인하세요 — 확인 필요.",
    "products-electronics-peripherals": "연결 방식·기기 호환을 확인하세요 — 확인 필요.",
    "products-electronics-wearables": "스마트폰 호환(OS)·방수 등급·KC 인증을 확인하세요 — 확인 필요.",
    "products-sports-golf": "성별·오른손/왼손·클럽 스펙을 확인하세요 — 확인 필요.",
    "products-sports-fishing": "낚시 방식(민물/바다)·로드 길이·릴 방향을 확인하세요 — 확인 필요.",
    "products-sports-camping": "인원수·계절·무게와 안전 인증을 확인하세요 — 확인 필요.",
    "products-sports-fitness": "설치 공간·하중·부상 이력과 안전 사용법을 확인하세요 — 확인 필요.",
    "services-beauty-spa": "임신·피부 질환 시 마사지 가능 여부는 예약 시 확인하세요 — 확인 필요 신호.",
}

# ── 검색 질문형 FAQ 12 ────────────────────────────────────────────────────────
FAQ = [
    {"q": "부모님 생신 선물로 무엇이 좋을까요?",
     "a": "부모님 생신에는 차·영양제·마사지기처럼 건강과 고마움을 담는 카테고리가 먼저 오릅니다. GenRank.com 2026-12-20 주 한국 지수에서 AI 6곳이 가장 많이 언급한 브랜드를 붙여 3안을 처방했고, 예산과 걱정을 바꾸면 순서가 달라집니다. 2026-12-27 기준 처방은 부모님 생신 상황 페이지에서 볼 수 있습니다.",
     "links": [("부모님 생신 상황", "/situations/parents-birthday/"), ("5~10만원·취향 모름 처방", "/result/?s=parents-birthday&b=5-10&c=taste"), ("비타민·영양제 카테고리", "/c/products-health-vitamins/")]},
    {"q": "직장 상사·은사 선물은 얼마가 적당한가요?",
     "a": "공직자·교원·언론인 등 직무 관련 상대에게는 청탁금지법(김영란법)상 선물 1회 5만원 이하 기준이 적용됩니다(농수산물 15만원, 설·추석 30만원 — 2024.8.27. 시행령 개정). 이 서비스는 직장동료·은사 조건을 고르면 3안 카드마다 법 기준 배지를 붙이고 5만원을 넘길 수 있는 조합을 경고합니다. 일반 직장동료에게는 3~5만원대 커피·핸드크림·과자가 무난합니다.",
     "links": [("은사·스승 감사 상황", "/situations/thank-you/"), ("직장동료 3~5만원·부담스러움 처방", "/result/?s=colleague-gift&b=3-5&c=burden"), ("방법론과 한계", "/about/")]},
    {"q": "선물 예산이 정해지지 않았을 때는 어떻게 고르나요?",
     "a": "예산을 ‘아직 미정’으로 두면 참고 가격대 상한 30만원 이내 카테고리를 우선 처방하고, 안마의자·명품 주얼리처럼 가격대가 큰 품목은 추천 3안에서 빼고 ‘피해야 할 선물’에만 근거와 함께 남깁니다. 가격은 GenRank 데이터에 없어 참고 가격대 가이드로만 판단하니, 결제 전 판매처 가격을 확인하세요.",
     "links": [("예산 미정 처방 예시", "/result/?s=parents-birthday&b=any&c=none"), ("주문 마감일 계산기", "/#datecalc"), ("선물 지뢰 검사", "/mine/")]},
    {"q": "AI가 많이 언급한 브랜드가 실제로 좋은 브랜드인가요?",
     "a": "GenRank 순위는 AI 6곳에 같은 질문을 했을 때 답변에 가장 많이 언급된 브랜드를 센 것이며, 제품 품질·판매량 순위가 아닙니다. 이 서비스는 ‘AI가 많이 말한 브랜드’를 선물 결정의 출발점으로만 쓰고, 공동 언급·질문 원문·측정 주를 함께 공개합니다. 브랜드 선택은 참고하되 실제 후기와 매장 확인을 더해 판단하세요.",
     "links": [("데이터 쓰임과 한계", "/about/"), ("처방 카테고리 56", "/categories/")]},
    {"q": "선물이 작년 선물과 겹치지 않게 하려면 어떻게 하나요?",
     "a": "홈의 ‘내 기념일 수첩’에 별명·기념일·취향 메모·지난 선물을 저장해 두면 로그인 없이 이 브라우저(localStorage)에만 남고, 재방문 때 화면 상단에 ‘D-14 · 작년 선물과 겹치지 않게’ 알림이 뜹니다. 선물 지뢰 검사에서도 저장한 지난 선물과 겹칠 수 있는지 경고합니다. 수첩은 항목별 삭제와 전체 초기화가 가능합니다.",
     "links": [("기념일 수첩", "/#notebook"), ("선물 지뢰 검사", "/mine/")]},
    {"q": "향수·주얼리처럼 취향을 타는 선물, 실패를 줄이려면?",
     "a": "향수는 좋아하는 향 계열(우디·플로럴·시트러스)을, 주얼리는 소재와 호수를 먼저 확인하세요. ‘취향을 잘 몰라요’를 고르면 취향 의존 품목을 뒤로 빼고 소모품·세트처럼 무난한 카테고리로 3안을 다시 짭니다. 그래도 사야 한다면 교환·환불 가능한 판매처와 선물 포장을 확인하세요.",
     "links": [("연인 생일 상황", "/situations/lovers-birthday/"), ("향수 카테고리", "/c/products-beauty-fragrance/"), ("향수 지뢰 검사", "/mine/?q=향수&s=lovers-birthday&b=5-10")]},
    {"q": "집들이 선물로 무난한 것은 무엇인가요?",
     "a": "집들이에는 수건·침구 같은 소모품이나 식기·인테리어 소품처럼 ‘이미 있어도 겹치지 않는’ 것이 안전합니다. ‘이미 갖고 있을 것 같아요’를 고르면 내구재를 뒤로 빼고 소모품 위주로 3안을 짭니다. 집들이 하루 전에는 도착하게 주문 마감일을 계산해 두세요.",
     "links": [("집들이 상황", "/situations/housewarming/"), ("집들이 3~5만원 처방", "/result/?s=housewarming&b=3-5&c=duplicate")]},
    {"q": "출산·돌 축하 선물은 무엇이 좋나요?",
     "a": "출산·돌에는 아기 옷·장난감·애착인형처럼 부모가 직접 고르기 바쁜 실용 품목이 먼저 오릅니다. 옷은 월령별 사이즈와 순면 소재, 장난감은 권장 연령과 KC 인증을 확인하세요 — 안전을 보장하지 않고 ‘확인 필요’로 표시합니다. 사이즈가 금방 커지니 교환권을 함께 챙기면 좋습니다.",
     "links": [("출산·돌 축하 상황", "/situations/baby-celebration/"), ("유아동 의류 카테고리", "/c/products-baby-clothing/"), ("장난감 카테고리", "/c/products-baby-toys/")]},
    {"q": "설·추석 명절 선물은 언제 주문해야 하나요?",
     "a": "명절에는 택배 물량이 몰려 7~10일 전에는 주문하는 것이 안전합니다. 받을 날짜를 주문 마감일 계산기에 넣으면 주말·공휴일(2027년 월력요항, 대체공휴일 포함)을 건너뛴 권장 주문일과 늦어도 이 날을 거꾸로 계산합니다. 기념일은 D-day로 저장하거나 .ics 캘린더 파일로 2주 전 알림을 받을 수 있습니다.",
     "links": [("명절 선물 세트 상황", "/situations/holiday-gift/"), ("주문 마감일 계산기", "/#datecalc"), ("부모님 명절 처방", "/result/?s=holiday-gift&b=5-10&c=duplicate")]},
    {"q": "건강식품·영양제 선물은 안전한가요?",
     "a": "건강기능식품은 알레르기·복용 중인 약·임신·질환에 따라 섭취가 달라질 수 있어 이 서비스는 ‘안전 보장’이 아니라 ‘확인 필요’로 표시합니다. 이미 먹고 있는 영양제와 겹치기 쉬워 ‘이미 갖고 있을 것 같아요’ 걱정을 고르면 순위가 달라집니다. 구매 전 성분표와 섭취 대상, 유통기한을 꼭 확인하세요.",
     "links": [("비타민·영양제 카테고리", "/c/products-health-vitamins/"), ("부모님 생신 처방", "/result/?s=parents-birthday&b=5-10&c=duplicate"), ("홍삼 지뢰 검사", "/mine/?q=홍삼&s=parents-birthday&b=5-10")]},
    {"q": "선물 주문 마감일은 어떻게 계산하나요?",
     "a": "받을 날짜와 상황을 넣으면 상황별 주문 여유(영업일)만큼 주말과 공휴일을 건너뛰어 ‘권장 주문일’과 ‘늦어도 이 날’을 계산합니다. 예를 들어 부모님 생신(5~7영업일 전)에 2027년 1월 8일 받으려면 권장 주문일은 2026년 12월 29일, 늦어도 12월 31일입니다. 임시공휴일과 택배사 사정은 반영되지 않으니 판매처 배송 안내를 함께 보세요.",
     "links": [("주문 마감일 계산기", "/#datecalc"), ("부모님 생신 상황", "/situations/parents-birthday/")]},
    {"q": "이 서비스의 데이터는 어디서 오며, 얼마나 자주 바뀌나요?",
     "a": "모든 순위·언급률·질문은 GenRank.com API v2의 한국 지수 스냅샷(2026-12-20 주 측정, 방법론 v7.2)에서 가져왔고 화면에 ‘출처: GenRank.com’과 측정 주를 표시합니다. GenRank 한국 지수는 매주 일요일 시작 주로 확정되므로 스냅샷 갱신은 주 1회(월~토) 합니다. 가격·재고는 데이터에 없어 실시간으로 바뀔 수 있으며, 최종 확인은 판매처 몫입니다 — 이 페이지 업데이트 2026-12-27.",
     "links": [("방법론과 한계", "/about/"), ("의외의 선물 데이터 팩트", "/#facts"), ("상황별 처방 사례 6", "/cases/")]},
]

# ── 상황별 처방 사례 6 (예시 명시 — 실제 후기 아님) ─────────────────────────────
CASES = [
    {"id": "boss", "who": "직장 상사", "title": "6년 함께한 팀장님께 3~5만원 선물",
     "s": "colleague-gift", "b": "3-5", "c": "burden",
     "scenario": "팀장님이 다른 부서로 옮기게 됐어요. 예산은 3~5만원, 너무 부담스러워 보이지 않으면서 실수 없는 선물을 고르고 싶어요."},
    {"id": "parents", "who": "부모님", "title": "부모님 생신, 5~10만원으로 무난하게",
     "s": "parents-birthday", "b": "5-10", "c": "taste",
     "scenario": "어머니 생신이 2주 남았어요. 예산은 5~10만원, 취향은 잘 몰라서 실패하지 않을 선물이 필요해요."},
    {"id": "lovers", "who": "연인", "title": "100일 기념일, 5~10만원으로 마음을 전하기",
     "s": "lovers-anniversary", "b": "5-10", "c": "burden",
     "scenario": "100일 기념일이 다가와요. 5~10만원 예산으로 부담스럽지 않게 마음을 전하고 싶어요."},
    {"id": "housewarming", "who": "친구 집들이", "title": "친구 집들이, 3~5만원에 이미 가진 것 걱정",
     "s": "housewarming", "b": "3-5", "c": "duplicate",
     "scenario": "오랜 친구가 첫 집으로 이사했어요. 3~5만원 예산인데 이미 같은 물건이 있을까 봐 걱정돼요."},
    {"id": "baby", "who": "출산·육아 가정", "title": "출산·돌 축하, 3~5만원으로 부모가 반길 선물",
     "s": "baby-celebration", "b": "3-5", "c": "none",
     "scenario": "동료가 곧 돌을 맞아요. 3~5만원 예산으로 부모가 실제로 쓰는 선물을 주고 싶어요."},
    {"id": "unknown-taste", "who": "취향 모르는 상대", "title": "직장 동료 생일, 3~5만원·취향 모름",
     "s": "colleague-gift", "b": "3-5", "c": "taste",
     "scenario": "같은 팀 동료 생일인데 취향을 잘 몰라요. 3~5만원 예산으로 무난하면서 겹치지 않을 선물이 필요해요."},
]
