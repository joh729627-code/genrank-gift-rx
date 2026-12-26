#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""GenRank API v2 — 선물 질문 AI 답변 원문 동기화 (v4 · 주 1회 갱신용).

사용 경로 (모두 GET, 인증 `Authorization: Bearer $GENRANK_API_KEY`):
    GET /questions/{slug}/results?language=ko   질문 1개 = 일일 쿼터 1건
    GET /runs?language=ko&weeks=1               최신 완료 측정 주 확인 (--check)

대상 질문은 스냅샷(`data/snapshot/questions/*.json`)의 active 질문 중 원문에 '선물'이
들어간 질문 전부(현재 14개)다. 질문이 바뀌면 자동으로 따라간다.

동작 규칙
- 이미 같은 측정 주(week_start)로 저장된 파일은 건너뛴다. `--force` 면 다시 받는다.
- 실패(429·503 등)하면 기존 파일을 덮어쓰지 않는다. 429 는 안내된 시간만큼 쉬고 재시도한다.
- 일일/월 쿼터가 바닥나면 남은 질문을 중단하고 지금까지 받은 것만 남긴다(재개 가능).
- 받은 응답은 `data/snapshot/gift-answers/{slug}.json` 에 원문 그대로 저장한다(가공 금지).
- 실행 결과는 `data/snapshot/gift-answers-log.json` 에 기록한다.

사용법
    python3 scripts/fetch_gift_answers.py --check     # 새 측정 주가 있는지만 확인
    python3 scripts/fetch_gift_answers.py             # 새 주만 받기(이미 같은 주면 건너뜀)
    python3 scripts/fetch_gift_answers.py --force     # 강제로 다시 받기
    python3 scripts/fetch_gift_answers.py --limit 3   # 이번에 3개 질문만
"""
import datetime
import glob
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
APP = os.path.dirname(HERE)
SNAP = os.path.join(APP, "data", "snapshot")
ANS_DIR = os.path.join(SNAP, "gift-answers")
LOG_PATH = os.path.join(SNAP, "gift-answers-log.json")
BASE = "https://www.genrank.com/api/v2"
UA = "genrank-gift-rx-answers/1.0"


def api_get(path, params=None, timeout=45):
    key = os.environ.get("GENRANK_API_KEY", "")
    if not key:
        sys.exit("GENRANK_API_KEY is not set. Export it first: export GENRANK_API_KEY=...")
    qs = ("?" + urllib.parse.urlencode(params, safe=",")) if params else ""
    req = urllib.request.Request(BASE + path + qs, headers={
        "Authorization": "Bearer " + key, "User-Agent": UA, "Accept": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.status, r.read(), {k.lower(): v for k, v in r.headers.items()}
    except urllib.error.HTTPError as e:
        return e.code, e.read(), {k.lower(): v for k, v in e.headers.items()}


def quota(h):
    return {"day_remaining": h.get("x-quota-remaining"), "month_remaining": h.get("x-quota-month-remaining"),
            "minute_remaining": h.get("x-ratelimit-remaining")}


def gift_question_slugs():
    """스냅샷 질문 중 active + 원문에 '선물' 이 들어간 질문 (등장 순서 유지)."""
    slugs, seen = [], set()
    for f in sorted(glob.glob(os.path.join(SNAP, "questions", "*.json"))):
        try:
            d = json.load(open(f, encoding="utf-8"))
        except Exception:
            continue
        for q in d.get("questions") or []:
            if q.get("status") == "active" and "선물" in (q.get("text") or "") and q["slug"] not in seen:
                seen.add(q["slug"])
                slugs.append(q["slug"])
    return slugs


def latest_completed_week():
    st, body, h = api_get("/runs", {"language": "ko", "weeks": 1})
    if st != 200:
        return None, "HTTP %s %s" % (st, body[:160].decode("utf-8", "replace"))
    data = json.loads(body)
    runs = [r for r in data.get("runs") or [] if r.get("status") == "completed"]
    if not runs:
        return None, "완료된 run 없음"
    runs.sort(key=lambda r: r.get("week_start") or "", reverse=True)
    return runs[0].get("week_start"), quota(h)


def saved_week(slug):
    p = os.path.join(ANS_DIR, slug + ".json")
    if not os.path.exists(p):
        return None
    try:
        return json.load(open(p, encoding="utf-8")).get("week_start")
    except Exception:
        return None


def main():
    args = sys.argv[1:]
    check = "--check" in args
    force = "--force" in args
    limit = None
    if "--limit" in args:
        try:
            limit = int(args[args.index("--limit") + 1])
        except Exception:
            limit = None
    os.makedirs(ANS_DIR, exist_ok=True)

    slugs = gift_question_slugs()
    latest, q0 = latest_completed_week()
    existing = {s: saved_week(s) for s in slugs}
    have = sorted(set(v for v in existing.values() if v))
    print("대상 질문 %d개 · API 최신 완료 주 %s · 저장된 주 %s" % (len(slugs), latest, have or "없음"), flush=True)
    if check:
        need = [s for s in slugs if existing.get(s) != latest]
        print("갱신 필요: %d개 %s" % (len(need), need[:20]))
        return 0 if not need else 2

    log = {"ran_at": datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9))).strftime("%Y-%m-%d %H:%M:%S KST"),
           "latest_completed_week": latest, "slugs": slugs, "fetched": [], "skipped": [], "failed": [], "quota": q0}
    todo = [s for s in slugs if force or existing.get(s) != latest]
    if limit is not None:
        todo = todo[:limit]
    if not todo:
        print("이미 최신 주(%s)로 저장되어 있습니다 — 받을 질문 없음." % latest)
        log["skipped"] = slugs
    for i, slug in enumerate(todo):
        st, body, h = api_get("/questions/%s/results" % slug, {"language": "ko"})
        if st == 200:
            try:
                d = json.loads(body)
            except Exception as e:
                log["failed"].append({"slug": slug, "error": "JSON 파싱 실패: %s" % e})
                continue
            out = os.path.join(ANS_DIR, slug + ".json")
            tmp = out + ".tmp"
            with open(tmp, "wb") as f:
                f.write(body)
            os.replace(tmp, out)
            log["fetched"].append({"slug": slug, "week_start": d.get("week_start"), "bytes": len(body)})
            log["quota"] = quota(h)
            print("  200 %s week=%s (%d bytes) %s" % (slug, d.get("week_start"), len(body), quota(h)), flush=True)
        elif st == 429:
            try:
                j = json.loads(body)
            except Exception:
                j = {}
            code = j.get("code") or j.get("error") or ""
            wait = int(j.get("retry_after_seconds") or h.get("retry-after") or 20)
            log["failed"].append({"slug": slug, "error": "429 %s" % code, "retry_after_seconds": wait})
            # 일일/월 쿼터 소진은 기다려도 이번 실행에서는 풀리지 않는다 → 중단
            if wait > 120 or "QUOTA" in str(code).upper() or h.get("x-quota-remaining") == "0":
                print("  429 %s — 쿼터 소진(%ss 후 재개). 남은 질문은 다음 실행에서." % (code, wait), flush=True)
                break
            print("  429 %s — %ss 대기 후 재시도" % (code, wait), flush=True)
            time.sleep(min(wait, 120))
            st2, body2, h2 = api_get("/questions/%s/results" % slug, {"language": "ko"})
            if st2 == 200:
                out = os.path.join(ANS_DIR, slug + ".json")
                tmp = out + ".tmp"
                open(tmp, "wb").write(body2)
                os.replace(tmp, out)
                d = json.loads(body2)
                log["fetched"].append({"slug": slug, "week_start": d.get("week_start"), "bytes": len(body2)})
                log["quota"] = quota(h2)
                print("  재시도 200 %s week=%s" % (slug, d.get("week_start")), flush=True)
            else:
                print("  재시도 실패 %s HTTP %s" % (slug, st2), flush=True)
        else:
            msg = body[:200].decode("utf-8", "replace")
            log["failed"].append({"slug": slug, "error": "HTTP %s %s" % (st, msg)})
            print("  ERR %s HTTP %s %s" % (slug, st, msg), flush=True)
        time.sleep(2.1)  # 개발 트랙 30/분 · 일요일 10/분 한도 보호
    # 건너뛴 것 기록
    fetched = set(x["slug"] for x in log["fetched"])
    log["skipped"] = [s for s in slugs if s not in fetched and s not in [x["slug"] for x in log["failed"]]]
    log["weeks_after"] = sorted(set(v for v in (saved_week(s) for s in slugs) if v))
    with open(LOG_PATH, "w", encoding="utf-8") as f:
        json.dump(log, f, ensure_ascii=False, indent=2)
    print("완료: 받음 %d · 건너뜀 %d · 실패 %d · 저장된 주 %s" % (len(log["fetched"]), len(log["skipped"]), len(log["failed"]), log["weeks_after"]))
    return 0 if not log["failed"] else 1


if __name__ == "__main__":
    sys.exit(main())
