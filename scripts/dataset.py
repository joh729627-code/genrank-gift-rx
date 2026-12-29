# -*- coding: utf-8 -*-
"""스냅샷 → 처방 데이터셋.

GenRank API v2 스냅샷(2026-12-20 주)만으로 브랜드·카테고리·질문 레코드와
(상황 × 예산 × 걱정) 조합별 처방전을 결정적으로 계산한다.
"""
import json
import os
import urllib.parse

import config as C
import gift_answers as GA

HERE = os.path.dirname(os.path.abspath(__file__))
APP = os.path.dirname(HERE)
SNAP = os.path.join(APP, "data", "snapshot")


def _load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def fmt_won(v):
    """만원 단위 숫자 → '5', '1.5' 문자열."""
    if v is None:
        return ""
    if abs(v - round(v)) < 1e-9:
        return str(int(round(v)))
    return ("%.1f" % v).rstrip("0").rstrip(".")


def pct(x):
    """0.1731 → 17.3"""
    return round(float(x) * 100, 1)


class Dataset:
    def __init__(self):
        self.cats_all = {c["key"]: c for c in _load(os.path.join(SNAP, "categories.json"))["categories"]}
        self.models_all = _load(os.path.join(SNAP, "models.json"))
        self.active_models = self.models_all["models"]
        self.active_model_ids = [m["model_id"] for m in self.active_models]
        self.model_names = {m["model_id"]: m["name"] for m in self.active_models}
        self.runs = _load(os.path.join(SNAP, "runs.json"))["runs"]
        self.generated_at = _load(os.path.join(SNAP, "categories.json"))["meta"].get("generated_at")

        self.personas = C.PERSONAS
        self.situations = C.SITUATIONS
        for s in self.situations:
            s.setdefault("lead", list(C.SITUATION_LEAD.get(s["slug"], C.DEFAULT_LEAD)))
        self.budgets = C.BUDGETS
        self.concerns = C.CONCERNS
        self.persona_by_id = {p["id"]: p for p in self.personas}
        self.situation_by_slug = {s["slug"]: s for s in self.situations}
        self.budget_by_id = {b["id"]: b for b in self.budgets}
        self.concern_by_id = {c["id"]: c for c in self.concerns}

        self.pool_keys = []
        for p in self.personas:
            for k in p["categories"]:
                if k not in self.pool_keys:
                    self.pool_keys.append(k)
        self.cats = {}       # pool category compact + full question list
        self.brands = {}     # id -> brand record
        self.brand_by_slug = {}
        self.questions = {}  # slug -> {slug, text, cat, intent, budget, gift}

        self._load_questions()
        self._load_brands()
        self.prescriptions = {}
        self._build_prescriptions()
        self.facts = self._build_facts()
        # v4: AI 답변 원문 주의누락 집계 (GenRank API questions/{slug}/results 스냅샷)
        self.answers = GA.analyze_dir()
        self.answer_week = self.answers.get("week") or ""
        self.answer_methodology = self.answers.get("methodology") or ""
        self.answer_generated_date = self.answers.get("generated_date") or C.SITE_UPDATED
        self.answer_question_by_slug = {q["slug"]: q for q in self.answers.get("questions", [])}

    # ── 의외의 선물 데이터 팩트 (스냅샷에서 빌드 타임에 계산) ──────────────
    def _gift_pool_keys(self):
        """선물 후보 leaf 카테고리 105곳 (snapshot/questions 파일 목록)."""
        qdir = os.path.join(SNAP, "questions")
        return sorted(f[:-5] for f in os.listdir(qdir) if f.endswith(".json"))

    def _build_facts(self):
        keys = [k for k in self._gift_pool_keys() if k in self.cats_all]
        qdir = os.path.join(SNAP, "questions")
        pool_brands = sum(self.cats_all[k].get("brands", 0) for k in keys)
        total_q = active_q = gift_q = price_q = value_q = 0
        gift_slugs = []
        for k in keys:
            for x in _load(os.path.join(qdir, k + ".json"))["questions"]:
                total_q += 1
                if x.get("status") != "active":
                    continue
                active_q += 1
                if "선물" in x["text"]:
                    gift_q += 1
                    gift_slugs.append({"slug": x["slug"], "text": x["text"], "cat": k})
                sp = C.parse_budget_question(x["text"])
                if sp and ("max" in sp or "tier" in sp):
                    price_q += 1
                if sp and sp.get("value"):
                    value_q += 1
        facts = []
        # 1) '선물' 질문은 생각보다 드물다
        uq = urllib.parse.quote
        gift_link_q = None
        for gs in gift_slugs:
            if "부모님" in gs["text"]:
                gift_link_q = gs
                break
        links1 = [{"label": "GenRank.com 한국 지수", "url": C.GENRANK_BASE}]
        if gift_link_q:
            links1.insert(0, {"label": "질문: “%s”" % gift_link_q["text"], "url": C.GENRANK_QUESTION_URL.format(slug=uq(gift_link_q["slug"]))})
        facts.append({
            "id": "gift-question",
            "stat": "%d/%d" % (gift_q, active_q),
            "kicker": "선물 관련 카테고리 %d곳(처방 사용 %d곳) · 브랜드 %s곳 · 질문 %d개(active %d)" % (len(keys), len(self.pool_keys), format(pool_brands, ","), total_q, active_q),
            "title": "AI에게 ‘선물’이라고 직접 묻는 active 질문은 %d개 중 %d개(%.1f%%)뿐" % (active_q, gift_q, gift_q / max(active_q, 1) * 100),
            "body": "선물 관련 %d개 카테고리의 active 질문 %d개를 전부 읽었습니다(이 중 %d곳을 처방에 사용). ‘선물’이 들어간 질문은 %d개이고, 가격·가성비를 묻는 질문은 %d개(%s %d + 가성비 %d). AI는 ‘선물’보다 카테고리와 예산으로 묻는 질문에 답합니다 — 그래서 이 서비스는 %d개 질문을 받는 사람·상황·예산 축으로 다시 씁니다." % (
                len(keys), active_q, len(self.pool_keys), gift_q, price_q + value_q, "금액 기준", price_q, value_q, active_q),
            "links": links1,
        })
        # 2) 대표 브랜드 167곳의 4주 언급률 격차
        ovs = sorted(self.brands.values(), key=lambda b: b["inc"])
        if ovs:
            low, high = ovs[0], ovs[-1]
            incs = sorted(b["inc"] for b in ovs)
            mid = incs[len(incs) // 2] if len(incs) % 2 else round((incs[len(incs) // 2 - 1] + incs[len(incs) // 2]) / 2, 1)
            ratio = high["inc"] / max(low["inc"], 0.1)
            facts.append({
                "id": "inc-gap",
                "stat": "%.1f배" % ratio,
                "kicker": "대표 브랜드 %d곳의 최근 4주 언급률" % len(ovs),
                "title": "같은 ‘대표 브랜드’인데 AI 언급률은 %s%% ↔ %s%%" % (low["inc"], high["inc"]),
                "body": "카테고리 상위 3곳 안에 오른 브랜드 %d곳의 4주 언급률 중간값은 %s%%입니다. 가장 많이 언급된 %s(%s)는 %s%%, 가장 적은 %s(%s)는 %s%%로 %.1f배 차이. ‘AI가 많이 말한 브랜드’도 얼마나 자주 말하는지는 크게 다릅니다." % (
                    len(ovs), mid, high["name"], self.cats[high["lead"][0]["cat"]]["name"], high["inc"], low["name"], self.cats[low["lead"][0]["cat"]]["name"], low["inc"], ratio),
                "links": [
                    {"label": "%s 브랜드 페이지" % low["name"], "url": C.GENRANK_BRAND_URL.format(slug=uq(low["slug"]))},
                    {"label": "%s 브랜드 페이지" % high["name"], "url": C.GENRANK_BRAND_URL.format(slug=uq(high["slug"]))},
                    {"label": "GenRank.com 한국 지수", "url": C.GENRANK_BASE},
                ],
            })
        # 3) 지난주 대비 순위 변화
        movers = []
        up = down = same = 0
        for b in self.brands.values():
            tr = b["trend"]
            if len(tr) >= 2:
                d = tr[-2]["r"] - tr[-1]["r"]
                if d > 0: up += 1
                elif d < 0: down += 1
                else: same += 1
                movers.append((d, b))
        if movers:
            movers.sort(key=lambda x: -x[0])
            d1, b1 = movers[0]
            d2, b2 = movers[1] if len(movers) > 1 else (0, None)
            c1 = self.cats[b1["lead"][0]["cat"]]
            facts.append({
                "id": "weekly-move",
                "stat": "%+d계단" % d1 if d1 > 0 else "변동 없음",
                "kicker": "지난주 %s → 이번 주 %s · 대표 브랜드 %d곳" % (C.PREVIOUS_WEEK[5:], C.MEASURED_WEEK[5:], len(movers)),
                "title": ("이번 주 가장 크게 오른 선물 브랜드는 %s(%s) %d→%d위" % (b1["name"], c1["name"], b1["trend"][-2]["r"], b1["trend"][-1]["r"])) if d1 > 0 else "이번 주 대표 브랜드 순위는 대체로 그대로",
                "body": "대표 브랜드 %d곳 중 지난주보다 순위가 오른 곳은 %d곳, 내린 곳은 %d곳, %d곳(%.1f%%)은 그대로였습니다.%s" % (
                    len(movers), up, down, same, same / max(len(movers), 1) * 100,
                    (" 가장 많이 오른 곳은 %s(%s), %d계단 올라 %d위입니다." % (b1["name"], c1["name"], d1, b1["trend"][-1]["r"])) if d1 > 0 else ""),
                "links": [
                    {"label": "%s 브랜드 페이지" % b1["name"], "url": C.GENRANK_BRAND_URL.format(slug=uq(b1["slug"]))},
                    {"label": "%s 카테고리 페이지" % c1["name"], "url": C.GENRANK_CAT_URL.format(key=c1["key"])},
                ],
            })
        # 4) AI 6곳이 모두 같은 브랜드를 말한 빈도 (overview 질문별 표면 언급에서 직접 집계)
        hist = {}
        ovdir = os.path.join(SNAP, "overviews")
        for fn in os.listdir(ovdir):
            if not fn.endswith(".json"):
                continue
            ov = _load(os.path.join(ovdir, fn))
            for qq in ov.get("questions", []):
                if qq.get("status") != "active":
                    continue
                n = sum(1 for m in qq.get("models", []) if m["model_id"] in self.active_model_ids and (m.get("mentions") or 0) > 0)
                if n > 0:
                    hist[n] = hist.get(n, 0) + 1
        tot_pairs = sum(hist.values())
        if tot_pairs:
            all6 = hist.get(6, 0)
            ge5 = sum(v for k, v in hist.items() if k >= 5)
            only1 = hist.get(1, 0)
            facts.append({
                "id": "six-of-six",
                "stat": "%.1f%%" % (all6 / tot_pairs * 100),
                "kicker": "대표 브랜드 %d곳 × active 질문 언급 조합 %d건" % (len(self.brands), tot_pairs),
                "title": "AI 6곳이 모두 같은 브랜드를 말한 조합은 %d건 중 %d건(%.1f%%)" % (tot_pairs, all6, all6 / tot_pairs * 100),
                "body": "6곳 중 5곳 이상이 언급한 조합은 %.1f%%, 1곳에서만 언급된 조합은 %.1f%%였습니다. ‘모두가 추천하는 브랜드’는 생각보다 드물어서, 이 서비스는 처방 3안 카드마다 ‘AI 6곳 중 몇 곳이 언급했는지’를 표시합니다." % (ge5 / tot_pairs * 100, only1 / tot_pairs * 100),
                "links": [{"label": "GenRank.com 한국 지수", "url": C.GENRANK_BASE}],
            })
        return facts

    # ── 질문 ──────────────────────────────────────────────────────────────
    def _load_questions(self):
        for key in self.pool_keys:
            q = _load(os.path.join(SNAP, "questions", key + ".json"))
            cat = self.cats_all[key]
            rec = {
                "key": key, "name": cat["name_ko"], "nameEn": cat.get("name_en", ""),
                "total": cat.get("brands", 0),
                "guide": C.CATEGORY_GUIDE.get(key, {"min": 1, "max": 10, "tip": "", "care": ""}),
                "risk": C.CATEGORY_RISK.get(key, ([], "")),
                "brandIds": [l["id"] for l in (cat.get("leaders") or [])[:3]],
                "allQuestions": q["questions"],
                "active": [x for x in q["questions"] if x.get("status") == "active"],
                "questions": [],
            }
            for x in rec["active"]:
                spec = C.parse_budget_question(x["text"])
                gift = any(kw in x["text"] for kw in C.GIFT_QUESTION_KEYWORDS)
                item = {"slug": x["slug"], "text": x["text"], "cat": key, "intent": x.get("intent"),
                        "budget": spec, "gift": gift}
                rec["questions"].append(item)
                self.questions[x["slug"]] = item
            self.cats[key] = rec

    # ── 브랜드 ────────────────────────────────────────────────────────────
    def _load_brands(self):
        for key in self.pool_keys:
            cat = self.cats_all[key]
            rec = self.cats[key]
            for i, l in enumerate((cat.get("leaders") or [])[:3]):
                bid = l["id"]
                if bid not in self.brands:
                    ov = _load(os.path.join(SNAP, "overviews", bid + ".json"))
                    self.brands[bid] = self._brand_record(bid, l, ov, key, i + 1, cat)
                    self.brand_by_slug[self.brands[bid]["slug"]] = bid
                else:
                    self.brands[bid]["lead"].append({"cat": key, "rank": i + 1, "score": l["score"]})
                    if key not in [a["cat"] for a in self.brands[bid]["lead"][:-1]]:
                        pass

    def _brand_record(self, bid, leader, ov, key, rank, cat):
        ent = ov["entity"]
        cats = ov.get("categories", [])
        cat_rec = next((c for c in cats if c["key"] == key), {})
        qs = []
        for q in ov.get("questions", []):
            if q.get("status") != "active":
                continue
            if q["slug"] not in self.questions:
                continue
            mods = []
            for m in q.get("models", []):
                if m["model_id"] in self.active_model_ids and (m.get("mentions") or 0) > 0:
                    mods.append({"id": m["model_id"], "name": self.model_names[m["model_id"]],
                                 "m": m["mentions"], "t": m["trials"]})
            qs.append({
                "slug": q["slug"], "text": q["text"], "inc": pct(q.get("inclusion_rate_4w") or 0),
                "mean": round(float(q.get("mean_rank") or 0), 2),
                "surf": len(mods), "models": mods,
            })
        qs.sort(key=lambda x: (-x["inc"], x["slug"]))
        trend = []
        for t in ov.get("trend", []):
            if t["category"]["key"] == key:
                trend = [{"w": p["week_start"], "r": p["rank"], "t": p["total"]} for p in t["points"]]
        co = [{"slug": c["slug"], "name": c["name"], "answers": c.get("answers", 0),
               "questions": c.get("questions", 0)} for c in ov.get("co_mentions", [])[:4]]
        src = [{"domain": s["domain"], "answers": s.get("answers", 0)} for s in ov.get("sources", [])[:4]]
        ss = ent.get("score_summary") or {}
        rec = {
            "id": bid, "slug": ent.get("slug"), "name": ent.get("name"), "type": ent.get("type"),
            "desc": (ent.get("description") or "").strip(),
            "inc": pct(ss.get("inclusion_rate_4w") or 0), "trials": ss.get("trials_4w") or 0,
            "mentions": ss.get("mentions_4w") or 0, "qcount": ss.get("questions") or 0,
            "rank": cat_rec.get("rank", rank), "total": cat_rec.get("total", cat.get("brands", 0)),
            "score": round(float(cat_rec.get("score", leader.get("score", 0)) or 0), 1),
            "catMentions": cat_rec.get("mentions_4w") or 0,
            "trend": trend, "qs": qs[:6], "co": co, "src": src,
            "lead": [{"cat": key, "rank": rank, "score": leader.get("score", 0)}],
        }
        rec["trendLabel"] = trend_label(trend)
        return rec

    # ── 처방 계산 ──────────────────────────────────────────────────────────
    def cat_fit(self, key, budget):
        """카테고리 가격대 가이드가 예산대와 겹치는지. 예산 미정이면 적정 상한(ANY_BUDGET_MAX) 이내인지."""
        g = self.cats[key]["guide"]
        if budget["lo"] is None:
            return g["max"] <= C.ANY_BUDGET_MAX
        lo, hi = budget["lo"], budget["hi"]
        g_hi = hi if hi is not None else g["max"]
        return max(0.0, min(g_hi, g["max"]) - max(lo, g["min"])) > 0

    def budget_q_matches(self, key, budget):
        """가격 상한/구간이 명시된 active 질문만 예산 근거로 본다 ('가성비' 질문은 별도 약한 신호)."""
        return [q for q in self.cats[key]["questions"]
                if q["budget"] and ("max" in q["budget"] or "tier" in q["budget"])
                and C.budget_matches(q["budget"], budget)]

    def budget_score(self, key, budget):
        rec = self.cats[key]
        g = rec["guide"]
        if budget["lo"] is None:
            # 예산 미정: 적정 상한 이내 카테고리를 우선하고, 넘는 카테고리(안마의자·명품 등)는 감점
            lim = C.ANY_BUDGET_MAX
            if g["max"] <= lim:
                return 1.2 + (0.3 if g["min"] <= 10 else 0.0)
            return -(2.0 + min(3.0, (g["max"] - lim) / float(lim)))
        s = 0.0
        matched = self.budget_q_matches(key, budget)
        if matched:
            s += 3.5 + 0.5 * min(len(matched) - 1, 2)
        lo, hi = budget["lo"], budget["hi"]
        if hi is not None:
            ov = max(0.0, min(hi, g["max"]) - max(lo, g["min"]))
            width = max(0.5, hi - lo)
            s += 2.0 * min(1.0, ov / width)
        else:  # 20만원 이상
            ov = max(0.0, g["max"] - max(lo, g["min"]))
            s += 2.0 * min(1.0, ov / max(1.0, g["max"] - g["min"]))
        any_value = any(q["budget"] and q["budget"].get("value") for q in rec["questions"])
        if any_value and hi is not None and hi <= 5:
            s += 0.6
        # 예산을 넘는 카테고리는 감점 (경계값 포함)
        if hi is not None and g["min"] >= hi:
            s -= 1.5 + min(3.0, (g["min"] - hi) / max(hi, 1.0))
        # 예산보다 한참 싼 카테고리도 감점 (예: 20만원 이상 예산에 1~4만원 립)
        if g["max"] < lo:
            s -= min(2.5, (lo - g["max"]) / max(lo, 1.0) * 2.0)
        return s

    def concern_score(self, key, concern):
        g = self.cats[key]["guide"]
        tags = set(self.cats[key]["risk"][0])
        ratio = g["max"] / max(g["min"], 0.1)
        cid = concern["id"]
        s = 0.0
        if cid == "taste":
            if "taste" in tags:
                s -= 3.2
            if "size" in tags:
                s -= 2.2
            if "taste" not in tags and "size" not in tags:
                s += 0.8
        elif cid == "burden":
            if "expensive" in tags:
                s -= 3.0
            if "personal" in tags:
                s -= 1.5
            if g["max"] <= 10:
                s += 0.8
        elif cid == "duplicate":
            if "durable" in tags:
                s -= 3.2
            else:
                s += 0.8
        elif cid == "price":
            if "wide" in tags or ratio >= 5:
                s -= 2.5
            if ratio <= 3:
                s += 0.8
        return s

    def cat_score(self, key, sit, budget, concern):
        rec = self.cats[key]
        focus = sit["focus"]
        if key in focus:
            s = 12.0 - focus.index(key) * 0.85
        else:
            s = 0.5
        if any(q["gift"] for q in rec["questions"]):
            s += 1.2
        sitmatch = [q for q in rec["questions"] if any(k in q["text"] for k in sit["kw"])]
        s += min(len(sitmatch), 2) * 0.7
        top = self.brands[rec["brandIds"][0]]
        s += min(top["inc"] / 100.0 * 8.0, 2.5)
        s += self.budget_score(key, budget)
        s += self.concern_score(key, concern)
        return s

    def _pick_avoid(self, sit, budget, concern, chosen):
        persona = self.persona_by_id[sit["persona"]]
        cid = concern["id"]
        scored = []
        for key in persona["categories"]:
            if key in chosen:
                continue
            rec = self.cats[key]
            g = rec["guide"]
            tags = set(rec["risk"][0])
            ratio = g["max"] / max(g["min"], 0.1)
            s = 0.0
            if cid == "taste":
                s += 3.0 if "taste" in tags else 0
                s += 2.0 if "size" in tags else 0
            elif cid == "burden":
                s += 3.0 if "expensive" in tags else 0
                s += 1.5 if "personal" in tags else 0
            elif cid == "duplicate":
                s += 3.0 if "durable" in tags else 0
            elif cid == "price":
                s += 3.0 if ("wide" in tags or ratio >= 5) else 0
            else:  # none
                if budget["hi"] is not None and g["min"] > budget["hi"]:
                    s += 5.0
                if "durable" in tags:
                    s += 2.5
                if "expensive" in tags:
                    s += 1.5
            if s > 0:
                scored.append((s, key))
        scored.sort(key=lambda x: (-x[0], persona["categories"].index(x[1])))
        out = []
        for s, key in scored[:3]:
            rec = self.cats[key]
            g = rec["guide"]
            reason = rec["risk"][1]
            if cid == "none" and budget["hi"] is not None and g["min"] > budget["hi"]:
                reason = "참고 가격대가 %s만원부터라 예산(%s)을 넘기 쉬워요" % (fmt_won(g["min"]), budget["short"])
            out.append(self._avoid_record(key, reason))
        return out

    def _avoid_record(self, key, reason):
        rec = self.cats[key]
        g = rec["guide"]
        top_id = rec["brandIds"][0] if rec["brandIds"] else None
        top = self.brands.get(top_id) if top_id else None
        return {
            "cat": key, "name": rec["name"], "reason": reason,
            "guide": "%s~%s만원" % (fmt_won(g["min"]), fmt_won(g["max"])),
            "total": rec["total"],
            "tags": list(rec["risk"][0]),
            "tagLabels": [C.RISK_TAG_KO.get(t, t) for t in rec["risk"][0]],
            "top": ({"name": top["name"], "slug": top["slug"], "inc": top["inc"], "rank": top["rank"]} if top else None),
        }

    def _why_sentence(self, key, brand, situation):
        rec = self.cats[key]
        b = self.brands[brand]
        q = self._best_question(b, situation)
        if q:
            return ("‘%s’ 같은 질문에 AI 6곳이 답할 때 가장 많이 언급된 %s 브랜드(주간 지수 %s위, 전체 %s개 중)이고, 최근 4주 언급률은 %s%%입니다."
                    % (q["text"], rec["name"], b["rank"], b["total"], b["inc"]))
        return ("%s 카테고리에서 AI 6곳 언급률 %s%%, 주간 지수 %s위(전체 %s개 브랜드)입니다."
                % (rec["name"], b["inc"], b["rank"], b["total"]))

    def _best_question(self, b, sit=None):
        if not b["qs"]:
            return None
        if sit is not None:
            def prio(q):
                is_sit = any(kw in q["text"] for kw in sit["kw"])
                qrec = self.questions.get(q["slug"], {})
                return (-(1 if q.get("surf") else 0), 0 if is_sit else (1 if qrec.get("gift") else 2), -q["inc"])
            return sorted(b["qs"], key=prio)[0]
        return b["qs"][0]

    def _evidence(self, key, bid, sit=None):
        rec = self.cats[key]
        b = self.brands[bid]
        ev = []
        q = self._best_question(b, sit)
        if q:
            ev.insert(0, {"k": "q", "slug": q["slug"], "text": "‘%s’ 답변: AI 6곳 중 %d곳이 언급 · 이 질문 언급률 %s%% · 평균 %s위"
                       % (q["text"], q["surf"], q["inc"], ("%.2f" % q["mean"]).rstrip("0").rstrip("."))})
        ev.append({"k": "inc", "text": "최근 4주 언급률 %s%% (%d번 언급 / %d번 시도)" % (b["inc"], b["mentions"], b["trials"])})
        tr = b["trendLabel"]
        ev.append({"k": "rank", "text": "%s 주간 지수 %s위 / 전체 %s개 브랜드 · %s" % (rec["name"], b["rank"], b["total"], tr)})
        if b["co"]:
            c1 = b["co"][0]
            c2 = b["co"][1] if len(b["co"]) > 1 else None
            t = "같은 답변에 함께 언급: %s(%d회)" % (c1["name"], c1["answers"])
            if c2:
                t += ", %s(%d회)" % (c2["name"], c2["answers"])
            ev.append({"k": "co", "text": t})
        return ev

    def _budget_fit(self, keys, budget):
        gmin = sum(self.cats[k]["guide"]["min"] for k in keys)
        gmax = sum(self.cats[k]["guide"]["max"] for k in keys)
        if budget["lo"] is None:
            cap = C.ANY_BUDGET_MAX
            note = ("예산 미정 · 참고 상한 %s만원 이내 우선" % fmt_won(cap)) if gmax <= cap else ("예산 미정 · 참고 가격대 %s만원까지라 확인 필요" % fmt_won(gmax))
            return {"level": "any", "text": "참고 가격대 %s~%s만원 · %s · 구매처에서 확인" % (fmt_won(gmin), fmt_won(gmax), note),
                    "gmin": gmin, "gmax": gmax}
        lo, hi = budget["lo"], budget["hi"]
        if hi is None:
            fit = gmax >= lo
            level = "fit" if fit else "under"
        else:
            if gmin >= hi:
                level = "over"
            elif gmax < lo:
                level = "under"
            else:
                level = "fit"
        texts = {
            "fit": "참고 가격대 %s~%s만원 · 예산(%s)과 겹칩니다" % (fmt_won(gmin), fmt_won(gmax), budget["short"]),
            "over": "참고 가격대 %s~%s만원 · 예산(%s)을 넘을 수 있어요 — 구매처에서 확인" % (fmt_won(gmin), fmt_won(gmax), budget["short"]),
            "under": "참고 가격대 %s~%s만원 · 예산(%s)보다 여유" % (fmt_won(gmin), fmt_won(gmax), budget["short"]),
        }
        return {"level": level, "text": texts[level], "gmin": gmin, "gmax": gmax}

    # ── v3: 추천 카드마다 고정 근거 3종 (맞는 이유 · 피해야 할 경우 · 실패 방지 체크) ──
    def _fit_why(self, key, sit, budget, bid):
        rec = self.cats[key]
        g = rec["guide"]
        b = self.brands[bid]
        persona = self.persona_by_id[sit["persona"]]
        in_focus = key in sit["focus"]
        in_persona = key in persona["categories"]
        rel = ("%s 후보 카테고리" % persona["name"]) if in_persona else ("%s 일반 후보에는 없는 카테고리(조건 기준 대안)" % persona["name"])
        sit_txt = ("‘%s’ 상황 우선 카테고리" % sit["cardName"]) if in_focus else ("‘%s’ 상황 우선 카테고리는 아님" % sit["cardName"])
        if budget["lo"] is None:
            bud = "예산 미정 — 참고 가격대 %s~%s만원(상한 %s만원 이내 기준)" % (fmt_won(g["min"]), fmt_won(g["max"]), fmt_won(C.ANY_BUDGET_MAX))
        else:
            lo, hi = budget["lo"], budget["hi"]
            if hi is not None and g["min"] >= hi:
                bud = "예산(%s) 대비 참고 가격대 %s~%s만원 — 예산 초과 가능" % (budget["short"], fmt_won(g["min"]), fmt_won(g["max"]))
            elif g["max"] < lo:
                bud = "예산(%s) 대비 참고 가격대 %s~%s만원 — 예산보다 저렴" % (budget["short"], fmt_won(g["min"]), fmt_won(g["max"]))
            else:
                bud = "예산(%s)과 참고 가격대 %s~%s만원이 겹침" % (budget["short"], fmt_won(g["min"]), fmt_won(g["max"]))
        return "%s · %s · %s · 최근 4주 언급률 %s%%" % (rel, sit_txt, bud, b["inc"])

    def _avoid_if(self, key):
        rec = self.cats[key]
        tags = rec["risk"][0]
        parts = [C.MINE_TAG_ADVICE[t] for t in tags if t in C.MINE_TAG_ADVICE]
        base = " / ".join(parts[:3]) if parts else "구성·옵션을 확인하지 않은 경우"
        reason = rec["risk"][1]
        return ("%s — %s" % (base, reason)) if reason else base

    def _fail_check(self, key, sit):
        rec = self.cats[key]
        lead = sit.get("lead", list(C.DEFAULT_LEAD))
        care = (rec["guide"].get("care") or "").strip()
        out = "주문: 받을 날 %d영업일 전까지(주문 마감일 계산기) · 포장/메시지 카드 문구 준비 · 교환·환불 가능 여부 확인" % lead[1]
        if care:
            out += " · " + care
        return out

    def _matched_questions(self, keys, sit, budget):
        seen = {}
        order = []

        def add(q, tag, prio):
            if q["slug"] in seen:
                if prio < seen[q["slug"]]["prio"]:
                    seen[q["slug"]]["tag"] = tag
                    seen[q["slug"]]["prio"] = prio
                return
            seen[q["slug"]] = {"slug": q["slug"], "text": q["text"], "cat": q["cat"], "catName": self.cats[q["cat"]]["name"],
                               "tag": tag, "prio": prio}
            order.append(q["slug"])

        def numeric_match(q):
            return bool(q["budget"]) and ("max" in q["budget"] or "tier" in q["budget"]) and C.budget_matches(q["budget"], budget)

        for k in keys:
            for q in self.cats[k]["questions"]:
                if numeric_match(q):
                    add(q, "예산 근거", 0)
        for k in keys:
            for q in self.cats[k]["questions"]:
                if q["budget"] and q["budget"].get("value") and C.budget_matches(q["budget"], budget) and not numeric_match(q):
                    add(q, "가성비 질문", 1)
        for k in keys:
            for q in self.cats[k]["questions"]:
                if any(kw in q["text"] for kw in sit["kw"]) and not numeric_match(q) and q["slug"] not in seen:
                    add(q, "상황 근거", 1)
        for k in keys:
            for q in self.cats[k]["questions"]:
                if q["gift"] and q["slug"] not in seen:
                    add(q, "선물 질문", 2)
        items = [seen[s] for s in order]
        items.sort(key=lambda x: (x["prio"],))
        return items[:6]

    def _checklist(self, sit, keys):
        out = []
        for item in C.SITUATION_CHECKLIST.get(sit["slug"], []):
            out.append({"id": item["id"], "text": item["text"]})
        seen = set()
        for k in keys:
            care = self.cats[k]["guide"].get("care")
            if care and care.strip() not in seen:
                seen.add(care.strip())
                out.append({"id": "care-" + k, "text": "%s: %s" % (self.cats[k]["name"], care.strip())})
        for item in C.GENERIC_CHECKLIST:
            out.append({"id": item["id"], "text": item["text"]})
        return out

    def _insight(self, items_brands):
        incs = [self.brands[b]["inc"] for b in items_brands]
        avg = round(sum(incs) / max(len(incs), 1), 1)
        best = max(items_brands, key=lambda b: self.brands[b]["inc"])
        rising = 0
        for b in items_brands:
            tr = self.brands[b]["trend"]
            if len(tr) >= 2 and tr[-1]["r"] <= tr[-2]["r"]:
                rising += 1
        return ("3안에 오른 브랜드 %d곳의 최근 4주 언급률은 평균 %s%%이고, 가장 높은 브랜드는 %s(%s%%)입니다. 이 중 %d곳은 지난주보다 순위가 오르거나 유지됐습니다."
                % (len(items_brands), avg, self.brands[best]["name"], self.brands[best]["inc"], rising))

    def _rx_code(self, sit, budget, concern):
        si = [s["slug"] for s in self.situations].index(sit["slug"])
        bi = [b["id"] for b in self.budgets].index(budget["id"])
        ci = [c["id"] for c in self.concerns].index(concern["id"])
        n = si * 36 + bi * 6 + ci + 1
        return "No.%03d" % n

    def _prescribe(self, slug, budget_id, concern_id):
        sit = self.situation_by_slug[slug]
        budget = self.budget_by_id[budget_id]
        concern = self.concern_by_id[concern_id]
        persona = self.persona_by_id[sit["persona"]]
        keys = persona["categories"]
        ranked = sorted(keys, key=lambda k: (-self.cat_score(k, sit, budget, concern), keys.index(k)))

        # 조건이 좁은지: 예산에 맞는 카테고리가 4개 미만
        fit_count = len([k for k in keys if self.cat_fit(k, budget) or self.budget_q_matches(k, budget)])
        widened = fit_count < 4

        def fits(k):
            return self.cat_fit(k, budget) or bool(self.budget_q_matches(k, budget))

        used = []

        def take(pred):
            for k in ranked:
                if k not in used and pred(k):
                    used.append(k)
                    return k
            for k in ranked:           # 조건에 맞는 후보가 없으면 순위대로 (후보 넓힘)
                if k not in used:
                    used.append(k)
                    return k
            return None

        def item(k):
            b1 = self.cats[k]["brandIds"][0]
            b2 = self.cats[k]["brandIds"][1] if len(self.cats[k]["brandIds"]) > 1 else None
            qb = self._best_question(self.brands[b1], sit)
            bqs = self.brands[b1]["qs"]
            surf = qb["surf"] if qb else (max([x["surf"] for x in bqs]) if bqs else None)
            return {"cat": k, "brand": b1, "alt": b2, "why": self._why_sentence(k, b1, sit),
                    "ev": self._evidence(k, b1, sit), "surf": surf, "qslug": (qb["slug"] if qb else None),
                    "fitWhy": self._fit_why(k, sit, budget, b1), "avoidIf": self._avoid_if(k),
                    "failCheck": self._fail_check(k, sit)}

        def legal_badge(cat_keys):
            """청탁금지법(김영란법) 참고 배지 — 은사·직장동료(공직자등) 선물에게만 표시한다."""
            if persona["id"] != "colleagues":
                return None
            if budget["hi"] is not None:
                hi = budget["hi"]
                if hi <= 5:
                    return {"level": "ok", "label": "청탁금지법 5만원 이하 ✓"}
                if hi <= 15:
                    return {"level": "caution", "label": "청탁금지법 5만원 초과 가능 · 농수산물 15만원 이내"}
                return {"level": "over", "label": "청탁금지법 5만원 초과 · 직무 관련 공직자·교원에 부적합"}
            gmax = sum(self.cats[k]["guide"]["max"] for k in cat_keys)
            gmin = sum(self.cats[k]["guide"]["min"] for k in cat_keys)
            if gmax <= 5:
                return {"level": "ok", "label": "청탁금지법 5만원 이하 ✓"}
            if gmin <= 5:
                return {"level": "caution", "label": "청탁금지법 5만원 초과 가능 — 가격 확인"}
            return {"level": "over", "label": "청탁금지법 5만원 초과 가능 · 직무 관련 공직자·교원에 부적합"}

        def set_rec(no, kind, label, sub, cat_keys):
            bf = self._budget_fit(cat_keys, budget)
            bq = []
            for k in cat_keys:
                for q in self.budget_q_matches(k, budget):
                    if q["slug"] not in [x["slug"] for x in bq]:
                        bq.append({"slug": q["slug"], "text": q["text"], "cat": k})
            return {"no": no, "kind": kind, "label": label, "sub": sub,
                    "items": [item(k) for k in cat_keys], "budget": bf, "budgetQs": bq[:2],
                    "legal": legal_badge(cat_keys)}

        single_mode = len(keys) <= 5 or (budget["hi"] is not None and budget["hi"] <= 3)
        if single_mode:
            c1 = take(fits)
            c2 = take(fits)
            c3 = take(lambda k: bool(self.budget_q_matches(k, budget)) or fits(k))
            sets = [
                set_rec(1, "classic", "정석 처방", "가장 먼저 떠오르는 한 가지", [c1]),
                set_rec(2, "single", "다른 처방", "같은 상황에서 겹치지 않는 두 번째 선택", [c2]),
            ]
            bq3 = self.budget_q_matches(c3, budget)
            if bq3:
                sets.append(set_rec(3, "budget", "예산 맞춤 처방", "‘%s’ 질문에 맞춘 카테고리" % bq3[0]["text"], [c3]))
            else:
                sets.append(set_rec(3, "wild", "한 수 더한 처방", "앞의 둘과 겹치지 않는 세 번째 선택", [c3]))
        else:
            c1 = take(fits)
            c2 = take(fits)
            if budget["hi"] is not None:
                c3 = take(lambda k: fits(k) and (self.cats[c2]["guide"]["min"] + self.cats[k]["guide"]["min"]) < budget["hi"])
            else:
                c3 = take(fits)
            bq_candidates = [k for k in ranked if k not in used and self.budget_q_matches(k, budget)]
            if bq_candidates:
                c4 = take(lambda k: k in bq_candidates)
            else:
                c4 = take(fits)
            sets = [
                set_rec(1, "classic", "정석 처방", "가장 먼저 떠오르는 한 가지", [c1]),
                set_rec(2, "combo", "조합 처방", "두 가지를 나란히 놓는 구성", [c2, c3]),
            ]
            bq4 = self.budget_q_matches(c4, budget)
            if bq4:
                sets.append(set_rec(3, "budget", "예산 맞춤 처방", "‘%s’ 질문에 맞춘 카테고리" % bq4[0]["text"], [c4]))
            else:
                sets.append(set_rec(3, "wild", "한 수 더한 처방", "앞의 셋과 겹치지 않는 다른 선택", [c4]))

        chosen = list(used)
        avoid = self._pick_avoid(sit, budget, concern, chosen)

        # 피해야 할 선물이 2개 미만이면 남은 후보에서 위험도 순으로 채운다
        if len(avoid) < 2:
            rest = [k for k in keys if k not in chosen and k not in [a["cat"] for a in avoid]]
            rest.sort(key=lambda k: -self._generic_risk(k))
            for k in rest:
                if len(avoid) >= 2:
                    break
                rec = self.cats[k]
                g = rec["guide"]
                rationale = rec["risk"][1] or "취향·사이즈·구성을 확인하지 않으면 겹치기 쉬운 품목이에요"
                avoid.append(self._avoid_record(k, rationale))

        risk = self._risk_verdict(keys, budget, concern, avoid, sets, widened, fit_count)
        items_brands = [it["brand"] for s in sets for it in s["items"]]
        msg_list = C.CARD_MESSAGES.get(slug, ["마음이 전해지길 바랍니다."])
        msg = msg_list[sum(ord(ch) for ch in (slug + budget_id + concern_id)) % len(msg_list)]
        checklist = self._checklist(sit, chosen)
        for i, it in enumerate(checklist):
            it["cid"] = "%s|%s|%s|%d" % (slug, budget_id, concern_id, i)

        diagnosis = concern["line"]
        return {
            "key": "%s|%s|%s" % (slug, budget_id, concern_id),
            "s": slug, "b": budget_id, "c": concern_id, "to": sit["persona"],
            "code": self._rx_code(sit, budget, concern),
            "diagnosis": diagnosis,
            "diagnosisSub": "%s · %s · %s · %s" % (persona["short"], sit["cardName"], budget["short"], concern["short"]),
            "avoidTitle": concern["avoidTitle"], "avoidHelp": concern["help"], "avoid": avoid,
            "sets": sets,
            "risk": risk,
            "legal": (C.LEGAL if persona["id"] == "colleagues" else None),
            "cardMessage": msg,
            "checklist": checklist,
            "widened": widened,
            "widenedNote": ("조건이 좁아 후보를 넓혔습니다 — 예산(%s)과 딱 맞는 카테고리가 적어 가이드상 예산 근처까지 포함했습니다. 최종 가격은 구매처에서 확인하세요." % budget["short"]) if widened else "",
            "insight": self._insight(items_brands),
            "questions": self._matched_questions(chosen, sit, budget),
        }

    def _risk_verdict(self, keys, budget, concern, avoid, sets, widened, fit_count):
        """실패 위험 판정 — 걱정 유형·예산 불확실성·금지 품목 위험 태그로 계산하는 결정적 참고 지수."""
        base = {"taste": 55, "burden": 48, "duplicate": 40, "price": 40, "none": 20}
        score = base.get(concern["id"], 30)
        if budget["lo"] is None:
            score += 15
        if widened:
            score += 10
        tags_avg = sum(len(a.get("tags", [])) for a in avoid) / max(len(avoid), 1)
        score += min(10, int(round(tags_avg * 2.5)))
        score = max(5, min(95, int(score)))
        if score >= 70:
            level, label = "high", "높음"
        elif score >= 45:
            level, label = "mid", "보통"
        else:
            level, label = "low", "낮음"
        items = [it for st in sets for it in st["items"]]
        incs = [self.brands[it["brand"]]["inc"] for it in items]
        avg_inc = round(sum(incs) / max(len(incs), 1), 1)
        surfs = [it.get("surf") for it in items if it.get("surf")]
        all5 = sum(1 for x in surfs if x >= 5)
        points = [
            {"k": "금지 목록", "v": "%d곳 — %s" % (len(avoid), " · ".join(a["name"] for a in avoid))},
            {"k": "허용 후보", "v": "%d곳 중 조건 적합 %d곳 · 대안 3안 평균 4주 언급률 %s%%" % (len(keys), fit_count, avg_inc)},
            {"k": "AI 6곳 언급", "v": "대안 %d건 중 %d건이 ‘6곳 중 5곳 이상 언급’ 질문 기준" % (len(surfs), all5)},
        ]
        return {"score": score, "level": level, "label": label, "advice": concern["help"], "points": points}

    def _generic_risk(self, key):
        tags = set(self.cats[key]["risk"][0])
        g = self.cats[key]["guide"]
        s = 0.0
        for t, w in (("durable", 2.0), ("expensive", 1.6), ("personal", 1.2), ("taste", 1.0), ("size", 0.8), ("wide", 1.0)):
            if t in tags:
                s += w
        s += min(1.5, g["max"] / 40.0)
        return s

    def _build_prescriptions(self):
        for s in self.situations:
            for b in self.budgets:
                for c in self.concerns:
                    rec = self._prescribe(s["slug"], b["id"], c["id"])
                    self.prescriptions[rec["key"]] = rec

    # ── 내보내기 ───────────────────────────────────────────────────────────
    def situation_uses_brand(self, slug, brand_id):
        """(상황, 예산 미정, 걱정 없음) 기본 처방에 이 브랜드가 쓰이는지 — 페이지 상호 링크용."""
        return any(it["brand"] == brand_id for st in self.prescriptions["%s|any|none" % slug]["sets"] for it in st["items"])

    def situation_uses_cat(self, slug, key):
        return any(it["cat"] == key for st in self.prescriptions["%s|any|none" % slug]["sets"] for it in st["items"])

    def brand_question_mentions(self, key, slug):
        """이 카테고리 상위 3개 브랜드 중 해당 질문을 언급한 브랜드."""
        out = []
        for bid in self.cats[key]["brandIds"]:
            b = self.brands[bid]
            for q in b["qs"]:
                if q["slug"] == slug:
                    out.append({"brand": bid, "inc": q["inc"], "mean": q["mean"], "surf": q["surf"], "models": q["models"]})
        out.sort(key=lambda x: -x["inc"])
        return out

    def export_client(self):
        """결과 화면(/result/) 자바스크립트가 쓰는 최소 데이터."""
        cats = {k: {"name": r["name"], "total": r["total"],
                    "guide": {"min": r["guide"]["min"], "max": r["guide"]["max"]},
                    "tags": list(r["risk"][0]), "reason": r["risk"][1],
                    "care": (r["guide"].get("care") or "").strip(), "tip": r["guide"].get("tip", ""),
                    "health": C.MINE_HEALTH.get(k, ""), "aliases": C.MINE_ALIASES.get(k, [])}
                for k, r in self.cats.items()}
        brands = {bid: {"slug": b["slug"], "name": b["name"]} for bid, b in self.brands.items()}
        qs = {slug: {"text": q["text"], "cat": q["cat"]} for slug, q in self.questions.items()}
        rx = {}
        for key, p in self.prescriptions.items():
            rx[key] = {
                "s": p["s"], "b": p["b"], "c": p["c"], "to": p["to"], "code": p["code"],
                "diagnosis": p["diagnosis"], "diagnosisSub": p["diagnosisSub"],
                "avoidTitle": p["avoidTitle"], "avoidHelp": p["avoidHelp"], "avoid": p["avoid"],
                "sets": p["sets"], "cardMessage": p["cardMessage"],
                "checklist": [{"id": c["id"], "cid": c["cid"], "text": c["text"]} for c in p["checklist"]],
                "widened": p["widened"], "widenedNote": p["widenedNote"], "insight": p["insight"],
                "risk": p["risk"], "legal": p["legal"],
                "questions": [{"slug": q["slug"], "text": q["text"], "cat": q["cat"], "tag": q["tag"]} for q in p["questions"]],
            }
        return {
            "meta": {
                "week": C.MEASURED_WEEK, "prevWeek": C.PREVIOUS_WEEK, "methodology": C.METHODOLOGY_VERSION,
                "generatedAt": self.generated_at, "source": "GenRank.com",
                "models": [{"name": m["name"], "provider": m["provider"]} for m in self.active_models],
                "genrankBase": C.GENRANK_BASE,
                "anyBudgetMax": C.ANY_BUDGET_MAX,
                "updated": C.SITE_UPDATED,
                "tagAdvice": C.MINE_TAG_ADVICE,
                "tagLabels": C.RISK_TAG_KO,
            },
            "legal": C.LEGAL,
            "facts": self.facts,
            "personas": [dict({k: p[k] for k in ("id", "name", "short", "line", "desc", "categories")}, legal=(p["id"] == "colleagues")) for p in self.personas],
            "situations": [dict({k: s[k] for k in ("slug", "persona", "menu", "cardName", "h1", "title", "summary", "intro", "timing", "note", "lead", "focus", "kw")}) for s in self.situations],
            "budgets": self.budgets,
            "concerns": [{k: c[k] for k in ("id", "label", "short", "line", "avoidTitle", "help")} for c in self.concerns],
            "cats": cats,
            "brands": brands,
            "questions": qs,
            "rx": rx,
        }


def trend_label(trend):
    if not trend:
        return "추세 데이터 없음"
    if len(trend) < 2:
        return "이번 주 %d위" % trend[-1]["r"]
    last, prev = trend[-1], trend[-2]
    delta = prev["r"] - last["r"]
    # 연속 같은 순위 주 수
    streak = 1
    for i in range(len(trend) - 2, -1, -1):
        if trend[i]["r"] == last["r"]:
            streak += 1
        else:
            break
    if delta > 0:
        d = "▲%d 상승" % delta
    elif delta < 0:
        d = "▼%d 하락" % abs(delta)
    else:
        d = "순위 유지"
    if streak >= 2:
        return "%d주 연속 %d위 · %s" % (streak, last["r"], d) if delta >= 0 else "지난주 %d위 → 이번 주 %d위 (%s)" % (prev["r"], last["r"], d)
    return "지난주 %d위 → 이번 주 %d위 (%s)" % (prev["r"], last["r"], d)
