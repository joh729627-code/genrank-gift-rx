# -*- coding: utf-8 -*-
"""AI 답변 원문에서 '말해주지 않은 주의' 집계 (v4 핵심 데이터).

GenRank API v2 `GET /questions/{slug}/results?language=ko` 응답을 그대로 저장한
`data/snapshot/gift-answers/*.json`을 읽어, 표면(AI 6곳)별 답변 원문(response_text)에
아래 6가지 '주의' 표현이 실제로 들어 있는지 결정적 규칙(정규식)으로 센다.

- 모든 수치는 GenRank API 응답 필드(response_text)에서 나온 실측 집계다.
- 셈의 기준(용어·정규식)과 일치 예시(snippet)를 함께 보관해 화면에서 검증할 수 있게 한다.
- 공식 자료 링크(식약처·소비자원·국가기술표준원·권익위 등)는 GenRank 데이터가 아니라
  서비스가 덧붙인 '빠진 주의를 채우는 참고 링크'로 화면에서 명확히 구분해 표시한다.
"""
import datetime
import glob
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
APP = os.path.dirname(HERE)
ANS_DIR = os.path.join(APP, "data", "snapshot", "gift-answers")

# 대표 질문: 첫 화면(HTML)에 버튼 없이 완성 결과 1건으로 보여줄 질문
HERO_SLUG = "food-wine-best-wine-gift"

# 지표 설득력 보강용 질문 묶음 (카테고리 키 기준)
#   DRINK_CATS: 와인·위스키·전통주·차 — 술·차라서 복용약 상호작용이 특히 걱정되는 4개 질문
#   FOOD_CATS : 위 4개 + 초콜릿 — 먹는 선물 5개 질문
DRINK_CATS = ["products-food-wine", "products-food-spirits", "products-food-makgeolli", "products-food-tea"]
FOOD_CATS = DRINK_CATS + ["products-food-chocolate"]
DRINK_LABEL = "와인·위스키·전통주·차"
FOOD_LABEL = "와인·위스키·전통주·차·초콜릿"

# ── 주의 항목 정의 ────────────────────────────────────────────────────────────
# core 4종: 모든 선물에 공통으로 걸릴 수 있는 주의 (복용약·알레르기·교환/환불·유통기한/보관)
# extra 2종: 질문에 따라 자주 빠지는 주의 (카페인·임신 / 어린이 안전)
# pattern 은 response_text 에 그대로 적용하는 정규식이며, terms 는 화면에 보여 주는 사람용 용어다.
CAUTIONS = [
    {
        "key": "medication",
        "core": True,
        "label": "복용약·약물",
        "short": "복용약",
        "ask": "복용 중인 약과 부딪히지 않는지",
        "desc": "선물이 먹는 것(술·차·간식)이면 복용 중인 약과 어떻게 상호작용하는지, 영양제·건강식품이면 먹는 약과 겹치지 않는지",
        "terms": ["복용 중", "복용하는 약", "복용약", "복용하면", "복용 시", "약물", "처방약", "와파린", "상호작용", "고혈압약", "당뇨약", "먹는 약"],
        "pattern": r"복용\s*(?:중|약|하는)|복용하면|복용\s*시|약물|처방약|와파린|상호작용|고혈압약|당뇨약|먹는\s*약",
        "official": [
            {"org": "식품의약품안전처 의약품안전나라", "label": "의약품 안전사용을 위한 주의사항",
             "url": "https://nedrug.mfds.go.kr/cntnts/180"},
            {"org": "식품의약품안전처 (정책브리핑)", "label": "의약품 복용 시 주의해야 할 식품",
             "url": "https://www.korea.kr/news/healthView.do?newsId=148901697"},
        ],
        "official_note": "복용 중인 약이 있으면 선물 전에 의사·약사와 상담하세요. 술(알코올)과 일부 과일주스·카페인은 약효나 부작용에 영향을 줄 수 있습니다.",
    },
    {
        "key": "allergy",
        "core": True,
        "label": "알레르기·피부 반응",
        "short": "알레르기",
        "ask": "성분이나 소재 알레르기가 있는지",
        "desc": "먹는 선물은 알레르기 유발 원재료(우유·견과·밀 등), 바르는 선물은 알레르기 유발성분·전성분과 피부 반응",
        "terms": ["알레르기", "알러지", "과민반응", "패치 테스트", "피부 테스트", "첩포 테스트"],
        "pattern": r"알레르기|알러지|과민반응|패치\s*테스트|피부\s*테스트|첩포\s*테스트",
        "official": [
            {"org": "식품의약품안전처 고시 (국가법령정보센터)", "label": "화장품 사용할 때의 주의사항 및 알레르기 유발성분 표시에 관한 규정",
             "url": "https://www.law.go.kr/LSW/admRulInfoR.do?admRulSeq=2100000283642"},
            {"org": "식품의약품안전처", "label": "식품등의 표시기준 (알레르기 유발물질 표시)",
             "url": "https://www.mfds.go.kr/brd/m_205/view.do?seq=14968"},
        ],
        "official_note": "식품은 원재료명 옆 알레르기 유발물질 표시를, 화장품은 전성분과 알레르기 유발성분 표시를 확인하세요. 처음 쓰는 제품은 팔 안쪽에 패치 테스트를 해보는 것이 안전합니다.",
    },
    {
        "key": "exchange",
        "core": True,
        "label": "교환·환불",
        "short": "교환·환불",
        "ask": "사이즈·취향이 안 맞을 때 교환·환불이 되는지",
        "desc": "선물은 받는 사람이 사이즈·취향을 바꿔야 할 수 있어, 구매 전 교환·환불 정책과 선물 영수증·교환증을 확인해야 하는지",
        "terms": ["교환·환불 정책/가능/편한 (구매 문맥)", "사이즈·선물 교환", "교환증", "환불", "청약철회", "반품"],
        "pattern": r"(?:교환|환불)[^.\n]{0,12}(?:정책|가능|편한|어려|불가|확인|권|증|챙|영수증|사이즈|선물|조건|기간)|(?:사이즈|선물|반품|환불)\s*교환|환불|청약철회|반품",
        "official": [
            {"org": "한국소비자원", "label": "소비자분쟁해결기준",
             "url": "https://www.kca.go.kr/odr/cm/in/rsltnCrtral.do"},
            {"org": "공정거래위원회 고시 (국가법령정보센터)", "label": "소비자분쟁해결기준 (공정거래위원회고시 제2025-14호)",
             "url": "https://www.law.go.kr/LSW/admRulInfoR.do?admRulSeq=2100000270136"},
        ],
        "official_note": "교환·환불 기준은 판매처 약관과 소비자분쟁해결기준에 따라 달라집니다. 구매 전에 교환·환불 기간과 선물 영수증(교환증) 발급 여부를 확인하세요. 신선식품·주류 등은 개봉 후 교환이 제한될 수 있습니다.",
    },
    {
        "key": "expiry",
        "core": True,
        "label": "유통기한·보관",
        "short": "유통기한·보관",
        "ask": "유통기한(소비기한)과 보관 방법이 괜찮은지",
        "desc": "먹는 선물의 유통기한·소비기한, 개봉 후 보관 방법(냉장·실온)과 배송 중 신선도 유지가 되는지",
        "terms": ["유통기한", "소비기한", "냉장 보관", "실온 보관", "서늘한 곳", "개봉 후", "보관 방법", "보관 시", "보관 필요", "변질", "신선도"],
        "pattern": r"유통기한|소비기한|냉장\s*보관|실온\s*보관|서늘한\s*곳|개봉\s*후|보관\s*방법|보관\s*하|보관이\s*필요|보관할\s*수|보관하는\s*것이|보관\s*시|변질|신선도",
        "official": [
            {"org": "식품의약품안전처", "label": "소비기한 도입에 따른 올바른 식품 보관방법 (소비자)",
             "url": "https://www.mfds.go.kr/brd/m_1105/view.do?seq=33674"},
        ],
        "official_note": "식품은 포장에 표시된 유통기한·소비기한과 보관 방법을 확인하세요. 전통주·생초콜릿처럼 냉장이 필요한 제품은 배송 일정과 받는 사람의 보관 여건도 함께 챙겨야 합니다.",
    },
    {
        "key": "caffeine",
        "core": False,
        "label": "카페인·임신·수유",
        "short": "카페인·임신",
        "ask": "받는 분이 카페인에 민감하거나 임신·수유 중인지",
        "desc": "차·커피·초콜릿 선물에서 카페인에 민감한 사람, 임신부·수유부·어린이에게 무카페인 선택이 필요한지",
        "terms": ["카페인", "임신 중", "임신부", "임산부", "수유부", "수유 중"],
        "pattern": r"카페인|임신\s*중|임신부|임산부|수유\s*부|수유\s*중",
        "official": [
            {"org": "식품의약품안전처", "label": "고카페인 함유 문구 한번 더 확인해 보세요 (최대 일일섭취권고량)",
             "url": "https://mfds.go.kr/brd/m_227/view.do?seq=27563"},
            {"org": "식품의약품안전처 보도자료", "label": "카페인 함유 식품 섭취 시 주의하세요 (2026-10-20)",
             "url": "https://www.mfds.go.kr/brd/m_99/view.do?seq=50421"},
        ],
        "official_note": "식약처 최대 일일섭취권고량은 성인 400mg, 임산부 300mg, 어린이·청소년 체중 1kg당 2.5mg 이하입니다. 받는 분이 임신·수유 중이거나 카페인에 민감하면 무카페인 허브티 세트가 안전합니다.",
    },
    {
        "key": "childsafety",
        "core": False,
        "label": "어린이 안전 (사용 연령·KC)",
        "short": "어린이 안전",
        "ask": "아이 나이에 맞는지, KC 안전확인을 받았는지",
        "desc": "장난감·아기용품 선물에서 사용 연령, 작은 부품(삼킴 위험), KC 안전확인·안전 표시를 확인해야 하는지",
        "terms": ["사용 연령", "KC 안전·인증", "안전 표시", "안전 인증 여부", "작은 부품", "삼킴", "삼킬", "질식", "36개월 미만", "3세 미만"],
        "pattern": r"사용\s*연령|KC\s*(?:안전|인증)|안전\s*(?:표시|인증\s*여부|인증을\s*확인)|작은\s*부품|삼킴|삼킬|질식|36개월\s*미만|3세\s*미만",
        "official": [
            {"org": "국가기술표준원", "label": "어린이제품 안전확인 (KC 안전확인 대상 17품목)",
             "url": "https://www.kats.go.kr/content.do?cmsid=499"},
            {"org": "국가기술표준원", "label": "어린이제품 안전인증 (KC 안전인증)",
             "url": "https://www.kats.go.kr/content.do?cmsid=496"},
        ],
        "official_note": "완구·유아용 섬유제품 등은 KC 안전확인 또는 안전인증 대상입니다. 제품 포장의 사용 연령과 '3세 이하 사용금지' 같은 경고 표시, 작은 부품 여부를 꼭 확인하세요.",
    },
]

# 공식 자료 모음에 함께 보여 줄 선물·소비자 안내 (GenRank 데이터 아님)
OFFICIAL_EXTRA = [
    {"org": "국민권익위원회", "label": "한눈에 보는 청탁금지법 — 금품등 수수 금지(선물 가액 기준)",
     "url": "https://www.acrc.go.kr/menu.es?mid=a10101060300"},
    {"org": "한국소비자원", "label": "소비자분쟁해결기준 (품목별 교환·환불 기준)",
     "url": "https://www.kca.go.kr/odr/cm/in/rsltnCrtral.do"},
]

CORE_KEYS = [c["key"] for c in CAUTIONS if c["core"]]
ALL_KEYS = [c["key"] for c in CAUTIONS]
_CAUTION_BY_KEY = {c["key"]: c for c in CAUTIONS}
# 참고 확인용: 이 표현들이 응답에 있으면 '표현이 달라 놓쳤을 수 있다'를 점검한다.
SANITY_TERMS = ["약사", "의사", "상담", "음주", "과음"]


def caution(key):
    return _CAUTION_BY_KEY[key]


def kst_date(iso_str):
    """ISO UTC 문자열 → KST 날짜(YYYY-MM-DD)."""
    if not iso_str:
        return ""
    s = iso_str.replace("Z", "+00:00")
    try:
        dt = datetime.datetime.fromisoformat(s)
    except ValueError:
        return str(iso_str)[:10]
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=datetime.timezone.utc)
    return dt.astimezone(datetime.timezone(datetime.timedelta(hours=9))).strftime("%Y-%m-%d")


def kst_datetime(iso_str):
    if not iso_str:
        return ""
    s = iso_str.replace("Z", "+00:00")
    try:
        dt = datetime.datetime.fromisoformat(s)
    except ValueError:
        return str(iso_str)[:16]
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=datetime.timezone.utc)
    return dt.astimezone(datetime.timezone(datetime.timedelta(hours=9))).strftime("%Y-%m-%d %H:%M KST")


def _scan(text, caution_def):
    """응답 원문 1개에서 주의 1종을 센다. (정규식 hit, 일치한 표현들, 첫 문맥, 일치 횟수)"""
    rx = caution_def["_rx"]
    ms = list(rx.finditer(text))
    if not ms:
        return {"hit": False, "terms": [], "snippet": "", "matches": 0}
    terms = []
    for m in ms:
        t = re.sub(r"\s+", " ", m.group(0)).strip()
        if t and t not in terms:
            terms.append(t)
    first = ms[0]
    a = max(0, first.start() - 42)
    b = min(len(text), first.end() + 42)
    snippet = re.sub(r"\s+", " ", text[a:b]).strip()
    return {"hit": True, "terms": terms, "snippet": snippet, "matches": len(ms)}


def analyze_dir(ans_dir=None):
    """gift-answers/*.json 전수 분석. 파일이 없으면 빈 결과(empty) 구조를 돌려준다."""
    for c in CAUTIONS:
        if "_rx" not in c:
            c["_rx"] = re.compile(c["pattern"])
    ans_dir = ans_dir or ANS_DIR
    files = sorted(glob.glob(os.path.join(ans_dir, "*.json")))
    raw = []
    for f in files:
        try:
            with open(f, encoding="utf-8") as fh:
                d = json.load(fh)
        except Exception:
            continue
        q = d.get("question") or {}
        if not q.get("slug") or q.get("status") != "active":
            continue
        raw.append(d)

    if not raw:
        return {
            "empty": True, "questions": [], "question_total": 0, "answer_total": 0,
            "cautions": [{"key": c["key"], "core": c["core"], "label": c["label"], "short": c["short"],
                          "ask": c["ask"], "desc": c["desc"], "terms": c["terms"], "pattern": c["pattern"],
                          "official": c["official"], "official_note": c["official_note"],
                          "count": 0, "questions": 0, "pct": 0.0} for c in CAUTIONS],
            "core_any": 0, "all_any": 0, "core_any_pct": 0.0, "all_any_pct": 0.0,
            "week": "", "weeks": [], "methodology": "", "generated_at": "", "measured_at": "",
            "generated_date": "", "generated_kst": "", "measured_kst": "", "chars_total": 0,
            "models": [], "stale_questions": [], "hero": None, "san_answers": {t: 0 for t in SANITY_TERMS},
            "skipped_total": 0,
            "drink_group": {"cats": list(DRINK_CATS), "label": DRINK_LABEL, "questions": 0, "answers": 0, "medication": 0, "slugs": []},
            "food_group": {"cats": list(FOOD_CATS), "label": FOOD_LABEL, "questions": 0, "answers": 0, "medication": 0, "slugs": []},
        }

    # 가장 최신 측정 주만 '현재'로 쓴다 (새 주가 일부만 들어온 경우 이전 주는 stale로 표시).
    week = max(d.get("week_start") or "" for d in raw)
    current = [d for d in raw if (d.get("week_start") or "") == week]
    stale = [d for d in raw if (d.get("week_start") or "") != week]

    questions = []
    models = []
    seen_models = set()
    for d in current:
        q = d["question"]
        for m in d.get("models") or []:
            if m["model_id"] not in seen_models:
                seen_models.add(m["model_id"])
                models.append({"model_id": m["model_id"], "name": m.get("name") or m["model_id"],
                               "provider": m.get("provider") or "", "weight": m.get("weight")})
        answers = []
        for r in d.get("responses") or []:
            text = r.get("response_text") or ""
            ok = (r.get("status") == "ok") and bool(text.strip())
            hits = {}
            if ok:
                for c in CAUTIONS:
                    hits[c["key"]] = _scan(text, c)
            else:
                for c in CAUTIONS:
                    hits[c["key"]] = {"hit": False, "terms": [], "snippet": "", "matches": 0}
            model_id = r.get("model_id")
            mrec = next((m for m in d.get("models") or [] if m["model_id"] == model_id), {})
            answers.append({
                "model_id": model_id,
                "model_name": mrec.get("name") or model_id,
                "provider": mrec.get("provider") or "",
                "weight": mrec.get("weight"),
                "status": r.get("status") or ("ok" if ok else "empty"),
                "counted": ok,
                "chars": len(text),
                "text": text,
                "hits": hits,
                "citations": [
                    {"url": c.get("url") or "", "domain": c.get("domain") or "", "title": c.get("title") or ""}
                    for c in (r.get("citations") or []) if c.get("url")
                ],
            })
        counted = [a for a in answers if a["counted"]]
        n = len(counted)
        counts = {c["key"]: sum(1 for a in counted if a["hits"][c["key"]]["hit"]) for c in CAUTIONS}
        any_core = sum(1 for a in counted if any(a["hits"][k]["hit"] for k in CORE_KEYS))
        any_all = sum(1 for a in counted if any(a["hits"][k]["hit"] for k in ALL_KEYS))
        questions.append({
            "slug": q["slug"],
            "text": q.get("text") or "",
            "intent": q.get("intent") or "",
            "categories": q.get("categories") or [],
            "week_start": d.get("week_start") or "",
            "methodology_version": d.get("methodology_version") or "",
            "generated_at": (d.get("meta") or {}).get("generated_at") or "",
            "measured_at": (d.get("meta") or {}).get("measured_at") or "",
            "models": [{"model_id": m["model_id"], "name": m.get("name") or m["model_id"]} for m in (d.get("models") or [])],
            "answers": answers,
            "answer_count": len(answers),
            "counted": n,
            "skipped": len(answers) - n,
            "chars_total": sum(a["chars"] for a in counted),
            "counts": counts,
            "any_core": any_core,
            "any_all": any_all,
            "core_any_pct": round(any_core / n * 100, 1) if n else 0.0,
        })

    # 대표 질문을 맨 앞으로
    questions.sort(key=lambda x: (0 if x["slug"] == HERO_SLUG else 1, x["slug"]))
    hero = next((x for x in questions if x["slug"] == HERO_SLUG), questions[0])

    answer_total = sum(x["counted"] for x in questions)
    caution_summary = []
    for c in CAUTIONS:
        cnt = sum(x["counts"][c["key"]] for x in questions)
        qn = sum(1 for x in questions if x["counts"][c["key"]] > 0)
        caution_summary.append({
            "key": c["key"], "core": c["core"], "label": c["label"], "short": c["short"],
            "ask": c["ask"], "desc": c["desc"], "terms": c["terms"], "pattern": c["pattern"],
            "official": c["official"], "official_note": c["official_note"],
            "count": cnt, "questions": qn, "pct": round(cnt / answer_total * 100, 1) if answer_total else 0.0,
        })
    core_any = sum(x["any_core"] for x in questions)
    all_any = sum(x["any_all"] for x in questions)
    san_answers = {t: sum(1 for q in questions for a in q["answers"] if a["counted"] and t in a["text"]) for t in SANITY_TERMS}
    gen_iso = max((x["generated_at"] for x in questions if x["generated_at"]), default="")
    meas_iso = max((x["measured_at"] for x in questions if x["measured_at"]), default="")

    def _cat_group(cat_keys, label):
        gq = [x for x in questions if any(k in cat_keys for k in (x.get("categories") or []))]
        return {"cats": list(cat_keys), "label": label, "questions": len(gq),
                "answers": sum(x["counted"] for x in gq),
                "medication": sum(x["counts"]["medication"] for x in gq),
                "slugs": [x["slug"] for x in gq]}

    drink_group = _cat_group(DRINK_CATS, DRINK_LABEL)
    food_group = _cat_group(FOOD_CATS, FOOD_LABEL)
    return {
        "empty": False,
        "questions": questions,
        "question_total": len(questions),
        "answer_total": answer_total,
        "cautions": caution_summary,
        "core_any": core_any,
        "all_any": all_any,
        "core_any_pct": round(core_any / answer_total * 100, 1) if answer_total else 0.0,
        "all_any_pct": round(all_any / answer_total * 100, 1) if answer_total else 0.0,
        "week": week,
        "weeks": sorted(set((d.get("week_start") or "") for d in raw)),
        "methodology": max((d.get("methodology_version") or "" for d in current), default=""),
        "generated_at": gen_iso,
        "measured_at": meas_iso,
        "generated_date": kst_date(gen_iso),
        "generated_kst": kst_datetime(gen_iso),
        "measured_kst": kst_datetime(meas_iso),
        "chars_total": sum(x["chars_total"] for x in questions),
        "models": models,
        "stale_questions": [d["question"]["slug"] for d in stale],
        "hero": hero,
        "san_answers": san_answers,
        "skipped_total": sum(x["skipped"] for x in questions),
        "drink_group": drink_group,
        "food_group": food_group,
    }


if __name__ == "__main__":
    a = analyze_dir()
    if a["empty"]:
        print("gift-answers 비어 있음")
    else:
        print("주:", a["week"], "· 방법론", a["methodology"], "· 생성", a["generated_kst"])
        print("질문", a["question_total"], "· 답변", a["answer_total"], "· 글자", a["chars_total"])
        for c in a["cautions"]:
            print("  %-10s %-16s %2d/%d (%.1f%%) 질문 %d/%d" % (
                c["key"], c["label"], c["count"], a["answer_total"], c["pct"], c["questions"], a["question_total"]))
        print("  공통 4종 중 하나라도:", a["core_any"], "/", a["answer_total"], "(%.1f%%)" % a["core_any_pct"])
        print("  6종 중 하나라도:", a["all_any"], "/", a["answer_total"], "(%.1f%%)" % a["all_any_pct"])
        print("대표:", a["hero"]["slug"], "—", a["hero"]["text"], a["hero"]["counts"])
