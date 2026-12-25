#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""GenRank API v2 스냅샷 수집기 (빌드 타임 전용).

- 키는 환경변수 GENRANK_API_KEY 로만 읽는다. (셸에서 export 하거나 배포 환경변수로 설정)
- 이미 받아 둔 파일은 건너뛴다(재개 가능). 하루/분당 한도를 지키려고 호출 사이에 2.2초 쉰다.
- 사용 경로:
    GET /entities/{id}/overview?language=ko   회원 페르소나 56개 카테고리의 상위 3개 브랜드
    GET /categories?language=ko&limit=1000    (--refresh-base)
    GET /categories/{key}/questions?language=ko&limit=200  (--refresh-base)
    GET /models?language=ko, GET /runs?language=ko, GET /methodology?language=ko (--refresh-base)

사용법:
    GENRANK_API_KEY="$GENRANK_API_KEY" python3 scripts/fetch_snapshot.py            # 전체
    ... python3 scripts/fetch_snapshot.py --limit 120                              # 한 번에 120건만
    ... python3 scripts/fetch_snapshot.py --refresh-base                           # 질문·카테고리·모델·runs 갱신
"""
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
BASE = "https://www.genrank.com/api/v2"
UA = "genrank-gift-rx-snapshot/1.0"

sys.path.insert(0, HERE)
from config import PERSONAS  # noqa: E402


def api_get(path, params=None):
    key = os.environ.get("GENRANK_API_KEY", "")
    if not key:
        sys.exit("GENRANK_API_KEY is not set. Export it first: export GENRANK_API_KEY=...")
    qs = ("?" + urllib.parse.urlencode(params, safe=",")) if params else ""
    req = urllib.request.Request(BASE + path + qs, headers={
        "Authorization": "Bearer " + key, "User-Agent": UA, "Accept": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=45) as r:
            body = r.read()
            hdrs = {k.lower(): v for k, v in r.headers.items()}
            return r.status, body, hdrs
    except urllib.error.HTTPError as e:
        body = e.read()
        hdrs = {k.lower(): v for k, v in e.headers.items()}
        return e.code, body, hdrs


def quota_line(h):
    return "limit=%s remaining=%s reset=%s day_remaining=%s month_remaining=%s" % (
        h.get("x-ratelimit-limit"), h.get("x-ratelimit-remaining"), h.get("x-ratelimit-reset"),
        h.get("x-quota-remaining"), h.get("x-quota-month-remaining"))


def fetch_json(path, params, out_path, retries=4):
    """200 응답을 out_path 에 저장. 304/이미 있음은 건너뜀."""
    if os.path.exists(out_path):
        return "skip"
    for attempt in range(retries):
        st, body, h = api_get(path, params)
        if st == 200:
            with open(out_path, "wb") as f:
                f.write(body)
            print("  200 %s (%d bytes) %s" % (path, len(body), quota_line(h)), flush=True)
            return "ok"
        if st == 429:
            wait = int(h.get("retry-after") or 10) + 2
            print("  429 %s — %ds 대기 (%s)" % (path, wait, quota_line(h)), flush=True)
            time.sleep(min(wait, 90))
            continue
        print("  ERR %s %s %s" % (st, path, body[:200].decode("utf-8", "replace")), flush=True)
        if st in (400, 401, 403, 404, 410):
            return "err"
        time.sleep(4)
    return "fail"


def refresh_base(force=False):
    os.makedirs(SNAP, exist_ok=True)
    jobs = [
        ("/categories", {"language": "ko", "limit": "1000"}, "categories.json"),
        ("/models", {"language": "ko"}, "models.json"),
        ("/runs", {"language": "ko", "weeks": "6"}, "runs.json"),
        ("/methodology", {"language": "ko"}, "methodology.json"),
    ]
    for path, params, name in jobs:
        out = os.path.join(SNAP, name)
        if force and os.path.exists(out):
            os.remove(out)
        r = fetch_json(path, params, out)
        if r == "ok":
            time.sleep(2.2)
    # 56개 카테고리 질문 (한도 절약을 위해 필요할 때만 force)
    cat_file = os.path.join(SNAP, "categories.json")
    cats = {c["key"]: c for c in json.load(open(cat_file, encoding="utf-8"))["categories"]}
    keys = []
    for p in PERSONAS:
        for k in p["categories"]:
            if k not in keys:
                keys.append(k)
    qdir = os.path.join(SNAP, "questions")
    os.makedirs(qdir, exist_ok=True)
    for k in keys:
        out = os.path.join(qdir, k + ".json")
        if force and os.path.exists(out):
            os.remove(out)
        if os.path.exists(out):
            continue
        r = fetch_json("/categories/%s/questions" % k, {"language": "ko", "limit": "200"}, out)
        if r == "ok":
            time.sleep(2.2)
    return cats, keys


def main():
    args = sys.argv[1:]
    limit = None
    if "--limit" in args:
        limit = int(args[args.index("--limit") + 1])
    if "--refresh-base" in args:
        refresh_base(force="--force" in args)

    cats = {c["key"]: c for c in json.load(open(os.path.join(SNAP, "categories.json"), encoding="utf-8"))["categories"]}
    keys = []
    for p in PERSONAS:
        for k in p["categories"]:
            if k not in keys:
                keys.append(k)
    ov_dir = os.path.join(SNAP, "overviews")
    os.makedirs(ov_dir, exist_ok=True)

    todo = []
    for k in keys:
        for l in (cats[k].get("leaders") or [])[:3]:
            out = os.path.join(ov_dir, l["id"] + ".json")
            if not os.path.exists(out):
                todo.append((l["id"], k))
    print("categories=%d  missing overviews=%d  limit=%s" % (len(keys), len(todo), limit), flush=True)

    done = 0
    for eid, k in todo:
        if limit is not None and done >= limit:
            break
        out = os.path.join(ov_dir, eid + ".json")
        r = fetch_json("/entities/%s/overview" % eid, {"language": "ko"}, out)
        done += 1
        if r == "ok":
            time.sleep(2.2)
    left = len([1 for k in keys for l in (cats[k].get("leaders") or [])[:3]
                if not os.path.exists(os.path.join(ov_dir, l["id"] + ".json"))])
    print("finished this run=%d, remaining=%d" % (done, left), flush=True)


if __name__ == "__main__":
    main()
