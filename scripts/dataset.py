# -*- coding: utf-8 -*-
"""스냅샷 → 처방 데이터셋.

GenRank API v2 스냅샷(2026-12-20 주)만으로 브랜드·카테고리·질문 레코드와
(상황 × 예산 × 걱정) 조합별 처방전을 결정적으로 계산한다.
"""
import json
import os

import config as C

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
        """카테고리 가격대 가이드가 예산대와 겹치는지."""
        if budget["lo"] is None:
            return False
        g = self.cats[key]["guide"]
        lo, hi = budget["lo"], budget["hi"]
        g_hi = hi if hi is not None else g["max"]
        return max(0.0, min(g_hi, g["max"]) - max(lo, g["min"])) > 0

    def budget_q_matches(self, key, budget):
        """가격 상한/구간이 명시된 active 질문만 예산 근거로 본다 ('가성비' 질문은 별도 약한 신호)."""
        return [q for q in self.cats[key]["questions"]
                if q["budget"] and ("max" in q["budget"] or "tier" in q["budget"])
                and C.budget_matches(q["budget"], budget)]

    def budget_score(self, key, budget):
        if budget["lo"] is None:
            return 0.0
        rec = self.cats[key]
        g = rec["guide"]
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
            out.append({
                "cat": key, "name": rec["name"], "reason": reason,
                "guide": "%s~%s만원" % (fmt_won(g["min"]), fmt_won(g["max"])),
                "total": rec["total"],
            })
        return out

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
                return (0 if is_sit else (1 if qrec.get("gift") else 2), -q["inc"])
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
            return {"level": "any", "text": "참고 가격대 %s~%s만원 · 구매처에서 확인" % (fmt_won(gmin), fmt_won(gmax)),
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
        widened = budget["lo"] is not None and fit_count < 4

        def fits(k):
            if budget["lo"] is None:
                return True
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
            return {"cat": k, "brand": b1, "alt": b2, "why": self._why_sentence(k, b1, sit),
                    "ev": self._evidence(k, b1, sit)}

        def set_rec(no, kind, label, sub, cat_keys):
            bf = self._budget_fit(cat_keys, budget)
            bq = []
            for k in cat_keys:
                for q in self.budget_q_matches(k, budget):
                    if q["slug"] not in [x["slug"] for x in bq]:
                        bq.append({"slug": q["slug"], "text": q["text"], "cat": k})
            return {"no": no, "kind": kind, "label": label, "sub": sub,
                    "items": [item(k) for k in cat_keys], "budget": bf, "budgetQs": bq[:2]}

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
                avoid.append({
                    "cat": k, "name": rec["name"], "reason": rationale,
                    "guide": "%s~%s만원" % (fmt_won(g["min"]), fmt_won(g["max"])),
                    "total": rec["total"],
                })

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
            "cardMessage": msg,
            "checklist": checklist,
            "widened": widened,
            "widenedNote": ("조건이 좁아 후보를 넓혔습니다 — 예산(%s)과 딱 맞는 카테고리가 적어 가이드상 예산 근처까지 포함했습니다. 최종 가격은 구매처에서 확인하세요." % budget["short"]) if widened else "",
            "insight": self._insight(items_brands),
            "questions": self._matched_questions(chosen, sit, budget),
        }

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
                    "guide": {"min": r["guide"]["min"], "max": r["guide"]["max"]}}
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
                "questions": [{"slug": q["slug"], "text": q["text"], "cat": q["cat"], "tag": q["tag"]} for q in p["questions"]],
            }
        return {
            "meta": {
                "week": C.MEASURED_WEEK, "prevWeek": C.PREVIOUS_WEEK, "methodology": C.METHODOLOGY_VERSION,
                "generatedAt": self.generated_at, "source": "GenRank.com",
                "models": [{"name": m["name"], "provider": m["provider"]} for m in self.active_models],
                "genrankBase": C.GENRANK_BASE,
            },
            "personas": [{k: p[k] for k in ("id", "name", "short", "line", "desc")} for p in self.personas],
            "situations": [{k: s[k] for k in ("slug", "persona", "menu", "cardName", "h1", "title", "summary", "intro", "timing", "note")} for s in self.situations],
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
