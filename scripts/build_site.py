#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""선물 실패 방지 처방전 — 정적 사이트 빌드.

snapshot(data/snapshot) → dist/ 정적 HTML + assets + sitemap.xml + robots.txt + OG 이미지

사용법:
    python3 scripts/build_site.py                     # dist/ 생성 (기본 site url)
    python3 scripts/build_site.py --site-url https://example.com
    python3 scripts/build_site.py --no-og             # OG 이미지 생략(빠른 빌드)
"""
import html
import json
import os
import shutil
import sys
import urllib.parse

HERE = os.path.dirname(os.path.abspath(__file__))
APP = os.path.dirname(HERE)
sys.path.insert(0, HERE)

import config as C          # noqa: E402
import dataset as D         # noqa: E402
import gift_answers as GA    # noqa: E402

DIST = os.path.join(APP, "dist")
STATIC = os.path.join(APP, "static")
BUILD_DATE = "2026-12-25"
UPDATED_DATE = C.SITE_UPDATED   # 사이트 콘텐츠 업데이트(마지막 수정) 날짜


def esc(s):
    return html.escape(str(s if s is not None else ""), quote=True)


def q(url):
    return urllib.parse.quote(url, safe="/:?=&%#+")


def fmt_man(v):
    return D.fmt_won(v)


PERSONA_ICONS = {
    "parents": '<circle cx="8" cy="8" r="3"/><circle cx="16.5" cy="9" r="2.3"/><path d="M3 20c0-3.2 3.4-5.6 7.5-5.6s7.5 2.4 7.5 5.6"/><path d="M15 14.6c2.6.2 5 2 5 4.6"/>',
    "lovers": '<path d="M12 20s-7-4.3-7-10a4 4 0 0 1 7-2.6A4 4 0 0 1 19 10c0 5.7-7 10-7 10z"/>',
    "newlyweds": '<path d="M4 11l8-7 8 7v8a1 1 0 0 1-1 1h-5v-5h-4v5H5a1 1 0 0 1-1-1z"/>',
    "colleagues": '<rect x="3.5" y="8" width="17" height="11" rx="1"/><path d="M9 8V6.5A1.5 1.5 0 0 1 10.5 5h3A1.5 1.5 0 0 1 15 6.5V8"/><path d="M3.5 12.5h17"/>',
    "kids": '<path d="M12 3.8l2.4 5 5.5.8-4 3.9.9 5.5-4.8-2.5-4.8 2.5.9-5.5-4-3.9 5.5-.8z"/>',
    "pets": '<circle cx="12" cy="15.5" r="3.6"/><circle cx="6.3" cy="10.6" r="1.9"/><circle cx="10" cy="6.8" r="1.9"/><circle cx="14.6" cy="6.8" r="1.9"/><circle cx="18" cy="10.6" r="1.9"/>',
    "hobby": '<path d="M5 20L18 5"/><path d="M18 5v5.2h-5"/><path d="M5 20l3.6-.7"/>',
}


def persona_icon(pid):
    return '<svg class="ico" viewBox="0 0 24 24" aria-hidden="true">%s</svg>' % PERSONA_ICONS.get(pid, "")


class Site:
    def __init__(self, ds, site_url, make_og=True):
        self.ds = ds
        self.site = site_url.rstrip("/")
        self.make_og = make_og
        self.urls = []          # sitemap entries: (path, lastmod, priority)
        self.pages = 0

    # ── 공통 레이아웃 ──────────────────────────────────────────────────────
    def url(self, path):
        return self.site + path

    def head(self, title, desc, path, og_rel, jsonld=None):
        canon = self.url(path)
        og_img = self.url("/assets/og/" + og_rel + ".png")
        ld = ""
        if jsonld:
            ld = '\n<script type="application/ld+json">%s</script>' % json.dumps(jsonld, ensure_ascii=False).replace("</", "<\\/")
        return (
            '<!doctype html>\n<html lang="ko">\n<head>\n<meta charset="utf-8">\n'
            '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
            '<title>%s</title>\n'
            '<meta name="description" content="%s">\n'
            '<link rel="canonical" href="%s">\n'
            '<meta property="og:type" content="website">\n'
            '<meta property="og:site_name" content="%s">\n'
            '<meta property="og:locale" content="ko_KR">\n'
            '<meta property="og:title" content="%s">\n'
            '<meta property="og:description" content="%s">\n'
            '<meta property="og:url" content="%s">\n'
            '<meta property="og:image" content="%s">\n'
            '<meta property="og:image:width" content="1200">\n<meta property="og:image:height" content="630">\n'
            '<meta name="twitter:card" content="summary_large_image">\n'
            '<link rel="icon" href="/assets/favicon.svg" type="image/svg+xml">\n'
            '<link rel="stylesheet" href="/assets/styles.css">\n%s\n'
            '</head>\n' % (esc(title), esc(desc), esc(canon), esc(C.SERVICE_NAME), esc(title), esc(desc), esc(canon), esc(og_img), ld)
        )

    def header(self, active=""):
        def cur(k):
            return ' aria-current="page"' if k == active else ""
        return (
            '<a class="skip" href="#main">본문으로</a>\n'
            '<header class="site-head"><div class="wrap">\n'
            '<a class="brand" href="/"><span class="rx-mark" aria-hidden="true">Rx</span>'
            '<span><span class="brand-name">선물 실패 방지 <b>처방전 · GiftRx</b></span>'
            '<span class="brand-sub">GiftRx · 출처 GenRank.com</span></span></a>\n'
            '<nav class="site-nav" aria-label="주요 메뉴">'
            '<a href="/unspoken/"%s>말 안 한 주의</a>'
            '<a href="/#diagnose"%s>처방 받기</a>'
            '<a href="/mine/"%s>지뢰 검사</a>'
            '<a href="/tools/"%s>도구</a>'
            '<a href="/situations/"%s>상황별</a>'
            '<a href="/about/"%s>이 서비스는</a>'
            '</nav>\n</div></header>\n'
            '<div id="dday-banner" class="dday-banner" hidden></div>\n' % (cur("unspoken"), cur("home"), cur("mine"), cur("tools"), cur("situations"), cur("about"))
        )

    def footer(self):
        models = " · ".join(m["name"] for m in self.ds.active_models)
        ans_week = self.ds.answer_week or C.MEASURED_WEEK
        ans_method = self.ds.answer_methodology or C.METHODOLOGY_VERSION
        ans_date = self.ds.answer_generated_date or UPDATED_DATE
        return (
            '\n<footer class="site-foot"><div class="wrap">\n'
            '<div class="foot-top"><span class="foot-src">출처: <a href="%s" target="_blank" rel="noopener">GenRank.com</a> — 처방 스냅샷(브랜드·질문) %s 주 · 방법론 v%s (스냅샷 %s) / AI 답변 원문 집계 %s 주 · 방법론 v%s (조회 %s) · 업데이트 %s</span>'
            '<span>선물 실패 방지 처방전 · GiftRx — GenRank 2027 공모전 개발 트랙 출품작</span></div>\n'
            '<p>GenRank 순위는 AI 6곳(%s)에 같은 질문을 했을 때 답변에 가장 많이 언급된 브랜드를 센 것입니다. 제품의 품질·판매량 순위가 아니며, GenRank.com의 보증이나 후원을 받지 않습니다. '
            '가격대 가이드·피해야 할 선물·체크리스트·건네는 말은 이 서비스가 만든 참고 정보이며, 최종 가격은 구매처에서 확인해야 합니다.</p>\n'
            '<p><a href="/unspoken/">AI가 말해주지 않은 것</a> · <a href="/status/">상태 화면</a> · <a href="/mine/">선물 지뢰 검사</a> · <a href="/tools/">기념일 수첩·마감일 계산기</a> · <a href="/cases/">상황별 처방 사례 6</a> · <a href="/faq/">FAQ 12</a> · <a href="/about/">이 서비스와 데이터 쓰임</a> · <a href="/situations/">상황별 선물 처방</a> · <a href="/categories/">처방 카테고리 56</a> · <a href="%s" target="_blank" rel="noopener">GenRank.com</a></p>\n'
            '</div></footer>\n<script src="/assets/app.js" defer></script>\n</body>\n</html>\n'
            % (C.GENRANK_BASE, C.MEASURED_WEEK, C.METHODOLOGY_VERSION, BUILD_DATE, ans_week, ans_method, ans_date, UPDATED_DATE, esc(models), C.GENRANK_BASE)
        )

    def page(self, title, desc, path, og_rel, body, active="", bodyclass="", datapage="", jsonld=None, noindex=False):
        self.pages += 1
        return (
            self.head(title, desc, path, og_rel, jsonld) +
            '<body class="%s" data-page="%s">\n' % (esc(bodyclass), esc(datapage)) +
            self.header(active) + '\n<main id="main">\n' + body + '\n</main>' + self.footer()
        )

    def write(self, path, content):
        """path: URL 경로('/situations/foo/') → dist/situations/foo/index.html"""
        rel = path.lstrip("/")
        if rel.endswith("/") or rel == "":
            rel = rel + "index.html"
        out = os.path.join(DIST, rel)
        os.makedirs(os.path.dirname(out), exist_ok=True)
        with open(out, "w", encoding="utf-8") as f:
            f.write(content)

    def add_url(self, path, prio=0.5):
        self.urls.append((path, UPDATED_DATE, prio))

    def date_line_html(self):
        """두 측정 주를 한 줄로 구분해 표기한다(처방 스냅샷 vs AI 답변 원문 집계)."""
        a = self.ds.answers
        ans_week = a.get("week") or C.MEASURED_WEEK
        ans_method = a.get("methodology") or C.METHODOLOGY_VERSION
        ans_kst = a.get("generated_kst") or UPDATED_DATE
        return ('<p class="date-line"><b>기준</b> — 처방 스냅샷(브랜드·질문) <b>%s 주 · 방법론 v%s</b>(스냅샷 %s) / '
                'AI 답변 원문 집계 <b>%s 주 · 방법론 v%s</b>(조회 %s)</p>'
                % (C.MEASURED_WEEK, C.METHODOLOGY_VERSION, BUILD_DATE, esc(ans_week), esc(ans_method), esc(ans_kst)))

    def source_box(self, extra_links=""):
        models = " · ".join("%s(%s)" % (m["name"], m["provider"]) for m in self.ds.active_models)
        ans_week = self.ds.answer_week or C.MEASURED_WEEK
        ans_method = self.ds.answer_methodology or C.METHODOLOGY_VERSION
        ans_date = self.ds.answer_generated_date or UPDATED_DATE
        return (
            '<div class="source"><div class="src-line">출처: <a href="%s" target="_blank" rel="noopener">GenRank.com</a> · 처방 스냅샷 %s 주 (한국 지수, 방법론 v%s) · 스냅샷 생성 %s · AI 답변 원문 집계 %s 주 (방법론 v%s, 조회 %s) · 업데이트 %s</div>'
            '<p>이 화면의 순위·언급률·질문은 GenRank.com API v2의 %s 주 한국 지수 스냅샷에서 읽었습니다. 지난 시즌(retired) 질문은 쓰지 않았습니다. 가격·재고·구성은 판매처 사정으로 바뀔 수 있으니 결제 전 판매처에서 최종 확인하세요.</p>'
            '<p>GenRank 순위는 AI 6곳에 같은 질문을 했을 때 답변에 가장 많이 언급된 브랜드를 센 것이며, 품질·판매량 순위가 아니고 GenRank.com의 보증이 아닙니다. 가격대 가이드·체크리스트는 이 서비스의 참고 정보입니다.</p>'
            '<div class="models">측정 표면 6곳: %s</div>%s</div>'
            % (C.GENRANK_BASE, C.MEASURED_WEEK, C.METHODOLOGY_VERSION, BUILD_DATE, ans_week, ans_method, ans_date, UPDATED_DATE, C.MEASURED_WEEK, esc(models), extra_links)
        )

    # ── 처방전 조각(정적 HTML) ────────────────────────────────────────────
    def _level_label(self, level):
        return {"fit": "예산과 겹침", "over": "예산 초과 가능", "under": "예산보다 여유", "any": "예산 미정"}.get(level, "")

    def _gr_badge_html(self, it):
        surf = it.get("surf")
        n = ("AI 6곳 중 <b>%d곳</b> 언급" % surf) if surf else "AI 6곳 언급 데이터"
        return ('<div class="gr-badge" data-surf="%s"><span class="gr-badge-n">%s</span>'
                '<span class="gr-badge-meta">측정 주 %s</span>'
                '<span class="gr-badge-src">출처 <a href="%s" target="_blank" rel="noopener">GenRank.com</a></span></div>'
                % (("" if surf is None else str(surf)), n, C.MEASURED_WEEK, C.GENRANK_BASE))

    def sets_html(self, rx):
        ds = self.ds
        out = []
        for st in rx["sets"]:
            items = []
            for it in st["items"]:
                cat = ds.cats[it["cat"]]
                b = ds.brands[it["brand"]]
                alt = ds.brands.get(it["alt"]) if it.get("alt") else None
                ev = "".join("<li>%s</li>" % esc(e["text"]) for e in it["ev"])
                q_ev = next((e for e in it["ev"] if e.get("k") == "q" and e.get("slug")), None)
                q_slug = it.get("qslug") or (q_ev["slug"] if q_ev else None)
                qlink = ('<a href="%s" target="_blank" rel="noopener">질문 페이지</a>' % q(C.GENRANK_QUESTION_URL.format(slug=q_slug))) if q_slug else ""
                items.append(
                    '<div class="rx-item">'
                    '<div class="rx-item-cat"><span>%s</span><span>·</span><span>%s개 브랜드 중 상위</span></div>'
                    '<div class="rx-item-brand"><a href="/brand/%s/">%s</a></div>'
                    '%s'
                    '<p class="rx-item-why">%s</p>'
                    '<ul class="ev-list">%s</ul>'
                    '<div class="ev-blocks">'
                    '<div class="ev-block is-fit"><span class="eb-k">맞는 이유</span><p class="eb-v">%s</p></div>'
                    '<div class="ev-block is-avoid"><span class="eb-k">피해야 할 경우</span><p class="eb-v">%s</p></div>'
                    '<div class="ev-block is-check"><span class="eb-k">실패 방지 체크</span><p class="eb-v">%s</p></div>'
                    '</div>'
                    '<div class="ev-links gr-links"><span class="ev-k">GenRank.com 원문</span>'
                    '<a href="%s" target="_blank" rel="noopener">%s 브랜드 페이지</a>'
                    '<a href="%s" target="_blank" rel="noopener">%s 카테고리 페이지</a>%s</div>'
                    '<div class="ev-links site-links"><span class="ev-k">이 사이트</span><a href="/c/%s/">카테고리 처방</a><a href="/brand/%s/">브랜드 상세</a></div>'
                    '%s</div>'
                    % (esc(cat["name"]), esc(cat["total"]), esc(b["slug"]), esc(b["name"]),
                       self._gr_badge_html(it), esc(it["why"]), ev,
                       esc(it.get("fitWhy", "")), esc(it.get("avoidIf", "")), esc(it.get("failCheck", "")),
                       q(C.GENRANK_BRAND_URL.format(slug=b["slug"])), esc(b["name"]),
                       q(C.GENRANK_CAT_URL.format(key=it["cat"])), esc(cat["name"]), qlink,
                       esc(it["cat"]), esc(b["slug"]),
                       ('<div class="alt-line"><span class="alt-k">다른 브랜드</span><a href="/brand/%s/">%s</a><span class="muted">같은 카테고리의 다른 선택</span></div>' % (esc(alt["slug"]), esc(alt["name"]))) if alt else "")
                )
            bq = "".join('<span class="bq">‘%s’ 질문 근거</span>' % esc(x["text"]) for x in st.get("budgetQs", []))
            legal = st.get("legal")
            legal_pill = ('<span class="legal-pill is-%s">%s</span>' % (legal["level"], esc(legal["label"]))) if legal else ""
            out.append(
                '<article class="rx-set"><div class="rx-set-top"><span class="set-no">안 %d</span><h3 class="set-label">%s</h3>'
                '<span class="set-sub">%s</span><span class="set-tags">%s<span class="badge is-%s">%s</span></span></div>'
                '<div class="rx-set-body">%s<div class="set-budget"><span>%s</span>%s</div></div></article>'
                % (st["no"], esc(st["label"]), esc(st["sub"]), legal_pill, st["budget"]["level"], esc(self._level_label(st["budget"]["level"])),
                   "".join(items), esc(st["budget"]["text"]), bq)
            )
        return "".join(out)

    def avoid_html(self, rx):
        out = []
        for i, a in enumerate(rx["avoid"]):
            tags = "".join('<span class="av-tag">%s</span>' % esc(t) for t in (a.get("tagLabels") or []))
            top = a.get("top")
            data_line = ""
            if top:
                data_line = ('<span class="av-data">GenRank: 이 카테고리 1위 %s · 4주 언급률 %s%% · %s개 브랜드</span>'
                             % (esc(top["name"]), top["inc"], a["total"]))
            out.append(
                '<li><span class="av-n">%02d</span><div><div class="av-name">%s</div><p class="av-reason">%s</p>'
                '<div class="av-ev"><span class="av-rule">규칙 근거</span>%s%s</div>'
                '<div class="av-meta"><span>참고 가격대 %s · 구매처 확인</span>'
                '<a href="%s" target="_blank" rel="noopener">GenRank %s 카테고리</a><a href="/c/%s/">이 카테고리 처방 보기</a></div></div></li>'
                % (i + 1, esc(a["name"]), esc(a["reason"]), tags, data_line, esc(a["guide"]),
                   q(C.GENRANK_CAT_URL.format(key=a["cat"])), esc(a["name"]), esc(a["cat"]))
            )
        return "".join(out)

    def verdict_html(self, rx):
        r = rx["risk"]
        pts = "".join('<li><span class="vp-k">%s</span><span class="vp-v">%s</span></li>' % (esc(p["k"]), esc(p["v"])) for p in r["points"])
        return (
            '<div class="verdict is-%s">'
            '<div class="verdict-gauge"><span class="vg-l">실패 위험</span><span class="vg-v">%s</span><span class="vg-s">%d<small>/100</small></span></div>'
            '<div class="verdict-body"><p class="verdict-advice">%s</p><ul class="verdict-points">%s</ul>'
            '<p class="verdict-foot">걱정 유형·예산 불확실성·금지 품목 위험 태그로 계산한 참고 지수입니다(규칙 기반 · 서비스 자체 판단).</p></div></div>'
            % (r["level"], esc(r["label"]), r["score"], esc(r["advice"]), pts))

    def legal_html(self, rx):
        L = rx.get("legal")
        if not L:
            return ""
        url = urllib.parse.quote(L["url"], safe="/:?=&%#")
        return (
            '<aside class="legal-box" aria-label="청탁금지법 기준 안내">'
            '<div class="lb-head"><span class="lb-tag">%s 기준</span><b>은사·직장동료 선물 — 직무 관련 공직자등에게는 금액 한도가 있습니다</b></div>'
            '<ul class="lb-list">'
            '<li><b>선물: %s</b> (일반 물품·용역상품권)</li>'
            '<li>%s</li><li>%s</li><li>%s</li><li>%s</li><li>%s</li>'
            '</ul>'
            '<p class="lb-note">%s (%s) · <a href="%s" target="_blank" rel="noopener">시행령 별표 1 보기</a></p>'
            '</aside>'
            % (esc(L["name"]), esc(L["gift"].replace("선물 1회 ", "")), esc(L["agri"]), esc(L["meal"]), esc(L["condolence"]),
               esc(L["excluded"]), esc(L["non_duty"]), esc(L["note"]), esc(L["asof"]), url))

    def calc_html(self, sit_slug=None):
        opts = []
        for s in self.ds.situations:
            lead = s.get("lead", list(C.DEFAULT_LEAD))
            opts.append('<option value="%s" data-lead-min="%d" data-lead-max="%d"%s>%s</option>'
                        % (esc(s["slug"]), lead[0], lead[1], " selected" if sit_slug == s["slug"] else "", esc(s["cardName"])))
        return (
            '<div class="calc-box" data-datecalc>'
            '<div class="calc-inputs">'
            '<label class="ci"><span class="ci-k">받을 날짜</span><input type="date" data-dc-date min="2026-12-26" max="2027-12-31"></label>'
            '<label class="ci"><span class="ci-k">상황</span><select data-dc-sit>%s</select></label>'
            '<div class="calc-actions"><button type="button" class="btn btn-sm" data-dc-save>기념일로 저장 (D-day)</button>'
            '<button type="button" class="btn-ghost btn-sm" data-dc-ics>캘린더 알림 .ics (2주 전)</button></div>'
            '</div>'
            '<div class="calc-out" data-dc-out aria-live="polite"><p class="co-hint">받을 날짜를 고르면 주말·공휴일을 뺀 주문 마감일을 거꾸로 계산합니다.</p></div>'
            '<p class="calc-note">공휴일은 관공서 공휴일(2027년 월력요항, 대체공휴일 포함) 기준 · 임시공휴일과 택배사 사정은 반영되지 않습니다.</p>'
            '</div>' % "".join(opts))

    def facts_html(self):
        cards = []
        for i, f in enumerate(self.ds.facts):
            links = "".join('<a href="%s" target="_blank" rel="noopener">%s</a>' % (esc(l["url"]), esc(l["label"])) for l in f["links"])
            cards.append(
                '<article class="fact-card">'
                '<div class="fc-no">FACT %02d</div>'
                '<div class="fc-stat">%s</div>'
                '<div class="fc-kicker">%s</div>'
                '<h3 class="fc-title">%s</h3>'
                '<p class="fc-body">%s</p>'
                '<div class="fc-links"><span class="ev-k">GenRank.com</span>%s</div>'
                '</article>'
                % (i + 1, esc(f["stat"]), esc(f["kicker"]), esc(f["title"]), esc(f["body"]), links)
            )
        return (
            '<section id="facts" class="sec facts-sec" aria-label="의외의 선물 데이터 팩트">'
            '<div class="sec-head"><span class="sec-no">✦</span><h2>의외의 선물 데이터 팩트</h2>'
            '<span class="sec-aside">GenRank API v2 스냅샷에서 직접 계산 · 측정 주 %s</span></div>'
            '<p class="sec-intro">GenRank 선물 관련 카테고리 105곳(이 중 처방에 쓰는 카테고리는 56곳) · 40,773개 브랜드 · AI 6곳 · 질문 954개(active 709) 스냅샷에서 뽑은, 검색만으로는 잘 안 보이는 사실 4가지. 아래 FACT는 선물 관련 105곳 전체를, 선물 처방 3안은 이 중 처방에 쓰는 56곳을 기준으로 계산했습니다. 모든 수치는 GenRank.com 페이지에서 확인할 수 있습니다.</p>'
            '<div class="fact-grid">%s</div></section>'
            % (C.MEASURED_WEEK, "".join(cards)))

    def questions_html(self, questions, with_tag=True):
        out = []
        for x in questions:
            tag = ('<span class="tag tag-green">%s</span> ' % esc(x["tag"])) if with_tag and x.get("tag") else ""
            out.append(
                '<li><div class="q-text">%s<a href="%s" target="_blank" rel="noopener">%s</a></div>'
                '<div class="q-meta"><span>%s</span><span>GenRank 질문 페이지</span><a href="/q/%s/">이 사이트 질문 페이지</a></div></li>'
                % (tag, q(C.GENRANK_QUESTION_URL.format(slug=x["slug"])), esc(x["text"]), esc(self.ds.cats[x["cat"]]["name"]), esc(x["slug"]))
            )
        return "".join(out)

    # ── v3 조각: 원클릭 예시 · 지뢰 검사 소개 · 기념일 수첩 ──────────────────────
    def examples_html(self):
        btns = "".join(
            '<a class="ex-btn" href="%s"><span class="ex-kind">%s</span>%s</a>'
            % (esc(e["href"]), esc(e.get("kind", "")), esc(e["label"])) for e in C.EXAMPLES)
        return (
            '<section id="examples" class="wrap examples" aria-label="원클릭 예시 상황">'
            '<div class="ex-head"><span class="ex-k">완성 처방 예시 6 — 원클릭</span>'
            '<span class="ex-sub">누르면 조건이 채워진 완성 처방으로 바로 이동합니다 — 예: 부모님 생신 · 5~10만원 · 취향 모름</span></div>'
            '<div class="ex-row">%s</div></section>' % btns)

    def mine_promo_html(self):
        return (
            '<section id="mine" class="wrap mine-promo" aria-label="선물 지뢰 검사">'
            '<div class="mp-card"><div class="mp-copy">'
            '<p class="kicker">GIFT MINE CHECK · v3</p>'
            '<h2>사려는 선물, 이 상대에게 괜찮을까?</h2>'
            '<p>선물 이름과 관계·상황·예산을 넣으면 <b>괜찮음 / 주의 / 피하기</b> 3단계로 판정하고, 왜 위험한지와 <b>대체 처방 3안</b>을 GenRank 데이터로 내줍니다. 결과는 ‘이 선물은 왜 위험할까’ 한 장 카드(PNG)로 저장됩니다. 건강·알레르기 항목은 안전을 보장하지 않고 <b>확인 필요 신호</b>로 표시합니다.</p>'
            '<a class="btn" href="/mine/">선물 지뢰 검사 해 보기 <span class="arr">→</span></a></div>'
            '<ol class="mp-steps">'
            '<li><span class="mp-n">01</span><b>사려는 선물</b><span>예: 향수 · 홍삼 · 마사지기 · 와인</span></li>'
            '<li><span class="mp-n">02</span><b>관계 · 상황 · 예산</b><span>부모님 · 명절 · 5~10만원</span></li>'
            '<li><span class="mp-n">03</span><b>판정 · 대체 3안 · 카드</b><span>괜찮음 / 주의 / 피하기 + PNG</span></li>'
            '</ol></div></section>')

    def notebook_html(self):
        sit_opts = "".join(
            '<option value="%s"%s>%s · %s</option>' % (
                esc(s["slug"]), ' selected' if i == 0 else '', esc(self.ds.persona_by_id[s["persona"]]["short"]), esc(s["cardName"]))
            for i, s in enumerate(self.ds.situations))
        return (
            '<section id="notebook" class="wrap nb-sec" aria-label="내 기념일 수첩">'
            '<div class="sec-head"><span class="sec-no">✎</span><h2>내 기념일 수첩 — 이 기기에만 저장</h2>'
            '<span class="sec-aside">로그인 없음 · localStorage 전용 · 서버 전송 없음</span></div>'
            '<p class="sec-intro">별명·기념일·취향 메모·지난 선물을 이 브라우저에만 저장합니다. 재방문하면 화면 상단에 <b>“D-14 · 작년 선물과 겹치지 않게”</b> 알림이 뜨고, 항목별 삭제와 전체 초기화가 가능합니다.</p>'
            '<div class="nb-box" data-notebook>'
            '<form class="nb-form" data-nb-form novalidate>'
            '<label class="mf-field"><span class="mf-k">별명</span><input type="text" data-nb-nickname maxlength="20" placeholder="예: 어머니, 민수" autocomplete="off"></label>'
            '<label class="mf-field"><span class="mf-k">기념일</span><input type="date" data-nb-date min="2026-12-27" max="2027-12-31"></label>'
            '<label class="mf-field"><span class="mf-k">상황</span><select data-nb-sit>%s</select></label>'
            '<label class="mf-field nb-wide"><span class="mf-k">취향 메모</span><input type="text" data-nb-memo maxlength="120" placeholder="예: 녹차 좋아함 · 향수 별로 · 270mm 신발" autocomplete="off"></label>'
            '<label class="mf-field nb-wide"><span class="mf-k">지난 선물</span><input type="text" data-nb-past maxlength="120" placeholder="예: 2025 홍삼 세트, 2024 차 세트 (쉼표로 구분)" autocomplete="off"></label>'
            '<div class="nb-actions"><button type="submit" class="btn btn-sm" data-nb-save>기념일 수첩에 저장</button>'
            '<span class="nb-msg" data-nb-msg role="status"></span></div>'
            '</form>'
            '<ul class="nb-list" data-nb-list></ul>'
            '<div class="nb-foot"><button type="button" class="btn-ghost btn-sm" data-nb-clear hidden>전체 초기화</button>'
            '<span class="small muted">저장한 내용은 이 브라우저(localStorage)에만 남고 서버로 보내지 않습니다.</span></div>'
            '</div></section>' % sit_opts)

    # ── 1. 홈 ─────────────────────────────────────────────────────────────
    def build_home_legacy(self):
        ds = self.ds
        personas = ds.personas
        p_opts = []
        for i, p in enumerate(personas):
            p_opts.append(
                '<button type="button" class="opt" data-persona="%s" aria-pressed="false">'
                '<span class="opt-top">%s<span class="opt-name">%s</span>%s<span class="opt-num">%02d</span></span>'
                '<span class="opt-desc">%s — %s</span></button>'
                % (p["id"], persona_icon(p["id"]), esc(p["name"]),
                   ' <span class="opt-tag">청탁금지법 기준</span>' if p["id"] == "colleagues" else "",
                   i + 1, esc(p["line"]), esc(p["desc"]))
            )
        b_opts = []
        for i, b in enumerate(ds.budgets):
            b_opts.append(
                '<button type="button" class="opt" data-budget="%s" aria-pressed="false">'
                '<span class="opt-top"><span class="opt-name">%s</span><span class="opt-num">%02d</span></span>'
                '<span class="opt-desc">%s</span></button>' % (b["id"], esc(b["label"]), i + 1, esc(b["desc"]))
            )
        c_opts = []
        for i, c in enumerate(ds.concerns):
            c_opts.append(
                '<button type="button" class="opt" data-concern="%s" aria-pressed="false">'
                '<span class="opt-top"><span class="opt-name">%s</span><span class="opt-num">%02d</span></span>'
                '<span class="opt-desc">%s</span></button>' % (c["id"], esc(c["label"]), i + 1, esc(c["help"]))
            )
        sit_rows = "".join(
            '<li><a href="/situations/%s/"><span class="sl-m">%s</span><span class="sl-h">%s</span><span class="sl-a">→</span></a></li>'
            % (esc(s["slug"]), esc(ds.persona_by_id[s["persona"]]["short"]), esc(s["h1"])) for s in ds.situations
        )
        chips = "".join('<a class="pill" href="/c/%s/">%s</a>' % (esc(k), esc(ds.cats[k]["name"])) for k in ds.pool_keys[:14])

        hero_fact_html = ""
        if ds.facts:
            hero_fact_html = ('<p class="hero-fact"><span class="hf-k">데이터 팩트</span>%s <a href="#facts">사실 4개 더 보기 ↓</a></p>'
                              % esc(ds.facts[0]["title"]))

        body = (
            '<div class="wrap">\n'
            '<section class="hero">\n'
            '<div class="hero-copy">\n'
            '<p class="kicker">GenRank 2027 공모전 개발 트랙 · 측정 주 %s</p>\n'
            '<h1 class="hero-title">%s</h1>\n'
            '<p class="hero-sub">%s</p>\n'
            '<div class="hero-cta-row"><a class="btn" href="#diagnose" data-start>%s <span class="arr">↓</span></a>'
            '<a class="btn-ghost btn-sm hero-mine" href="/mine/">선물 지뢰 검사 <span class="arr">→</span></a>'
            '<span class="muted small">4가지만 고르면 끝 · 로그인 없음</span></div>\n'
            '%s\n'
            '</div>\n'
            '<aside class="slip" aria-label="처방전 예시">\n'
            '<div class="slip-top"><span>GIFT PRESCRIPTION</span><span>2026-12-20 주</span></div>\n'
            '<div class="slip-rx">Rx</div>\n'
            '<div class="slip-title">선물 실패 방지 처방전 · GiftRx</div>\n'
            '<ul class="slip-rows">'
            '<li><span class="k">받는 분</span><span class="v">누구에게 드릴지 고르면</span></li>'
            '<li><span class="k">상황</span><span class="v">생신 · 기념일 · 집들이 · 감사 …</span></li>'
            '<li><span class="k">근거</span><span class="v">AI 6곳 언급 데이터 · %s 주</span></li>'
            '<li><span class="k">출처</span><span class="v">GenRank.com</span></li>'
            '</ul>\n'
            '<div class="slip-stamp">측정 주<br>2026-12-20<br>GenRank.com</div>\n'
            '</aside>\n'
            '</section>\n'
            '</div>\n'
            '%s\n'

            '<section id="diagnose" class="wrap" data-wizard aria-label="선물 진단표">\n'
            '<div class="panel">\n'
            '<div class="panel-head"><div class="ph-title"><span class="rx-mark" aria-hidden="true">Rx</span> 진단표</div>\n'
            '<ol class="steps" aria-label="진행 단계">'
            '<li data-step-dot="1" class="is-active"><span class="n">01</span> 누구에게</li>'
            '<li data-step-dot="2"><span class="n">02</span> 어떤 상황</li>'
            '<li data-step-dot="3"><span class="n">03</span> 예산</li>'
            '<li data-step-dot="4"><span class="n">04</span> 피하고 싶은 실패</li>'
            '</ol></div>\n'

            '<div class="step" data-step="1">'
            '<h2 class="step-title" tabindex="-1">누구에게 선물하나요?</h2>'
            '<p class="step-hint">받는 분을 고르면 다음 단계로 넘어갑니다. 직장동료·은사를 고르면 청탁금지법 기준도 함께 표시합니다.</p>'
            '<div class="opt-grid" role="group" aria-label="받는 분">%s</div></div>\n'

            '<div class="step" data-step="2" hidden>'
            '<h2 class="step-title" tabindex="-1">어떤 상황인가요?</h2>'
            '<p class="step-hint">상황을 고르면 그 자리에 맞는 처방 순서와 주문 여유가 달라집니다.</p>'
            '<p class="legal-hint" data-legal-hint hidden><b>청탁금지법(김영란법) 기준</b> 직무 관련 공직자·교원 등에게는 선물 1회 5만원 이하(2024.8.27. 시행령 개정). 결과 화면에 기준 배지와 유의사항을 표시합니다.</p>'
            '<div class="opt-grid" data-opts="situations" role="group" aria-label="상황"></div></div>\n'

            '<div class="step" data-step="3" hidden>'
            '<h2 class="step-title" tabindex="-1">예산은 어느 정도인가요?</h2>'
            '<p class="step-hint">가격은 데이터에 없어서 단정하지 않습니다. 예산에 맞는 질문과 참고 가격대 가이드로 고릅니다. ‘아직 미정’이면 참고 상한 30만원 이내 카테고리로 우선 처방합니다.</p>'
            '<div class="opt-grid" role="group" aria-label="예산">%s</div></div>\n'

            '<div class="step" data-step="4" hidden>'
            '<h2 class="step-title" tabindex="-1">가장 피하고 싶은 실패는 무엇인가요?</h2>'
            '<p class="step-hint">이 답에 따라 ‘실패 위험 판정’과 ‘피해야 할 선물(금지 목록)’, 3안의 순서가 바뀝니다.</p>'
            '<div class="opt-grid" role="group" aria-label="걱정">%s</div></div>\n'

            '<div class="step-foot" style="padding:0 24px 18px;border-top:0;margin-top:0"><button type="button" class="btn-ghost btn-sm" data-back hidden>← 이전 단계</button>'
            '<span class="foot-note">측정 주 %s · 출처: GenRank.com</span></div>\n'
            '</div>\n<p class="wizard-msg" id="wizard-msg" role="status"></p>\n'
            '</section>\n'

            '%s\n'

            '<div class="wrap">%s</div>\n'

            '<section id="datecalc" class="wrap calc-sec" aria-label="받을 날짜 주문 마감일 계산기">\n'
            '<div class="sec-head"><span class="sec-no">⏱</span><h2>받을 날짜 → 주문 마감일 역산</h2><span class="sec-aside">주말·공휴일 제외 · 영업일 기준</span></div>\n'
            '<p class="sec-intro">기념일만 입력하면 주말과 공휴일을 건너뛰고 <b>권장 주문일</b>과 <b>늦어도 이 날</b>을 거꾸로 계산합니다. 기념일은 브라우저에 D-day로 저장되고, 캘린더(.ics)로 2주 전 알림도 받을 수 있습니다.</p>\n'
            '%s'
            '</section>\n'
            '%s\n'

            '<div class="wrap"><div class="home-lower">\n'
            '<section><h2 class="block-title">상황별 선물 처방 <span class="mono">13 SITUATIONS</span></h2>'
            '<ul class="sit-list">%s</ul>'
            '<p style="margin-top:14px"><a class="link-more" href="/situations/">상황별 페이지 전체 보기 →</a></p></section>\n'
            '<aside>'
            '<div class="recent-box dday-box" id="dday-box" hidden><h3>다가오는 기념일 (D-day)</h3><ul></ul></div>\n'
            '<div class="recent-box" id="recent-box" hidden><h3>최근 처방전</h3><ul></ul></div>\n'
            '<div class="note-box" style="margin-top:16px"><h3>이 서비스는</h3>'
            '<p>받는 사람·상황·예산·걱정을 고르면 <b>실패 위험 판정</b>과 <b>피해야 할 선물(금지 목록)</b>, <b>안전한 대안 3안</b>을 처방합니다. 순위표를 다시 그리는 대신, 2026-12-20 주 GenRank.com 한국 지수(AI 6곳에 같은 질문을 했을 때 답변에 가장 많이 언급된 브랜드)와 소비자 질문 원문을 읽어 <b>선물 결정</b>에 필요한 형태로 바꿨습니다.</p>'
            '<p><a class="link-more" href="/about/">데이터 쓰임과 한계 보기 →</a> · <a class="link-more" href="/cases/">처방 사례 6 →</a> · <a class="link-more" href="/faq/">FAQ 12 →</a></p></div>\n'
            '<div class="note-box" style="margin-top:16px"><h3>선물 카테고리 %d</h3><p class="small muted">카테고리마다 AI 6곳이 가장 많이 언급한 브랜드 3곳과 선물 포인트를 정리했습니다.</p>'
            '<div class="cat-chips">%s</div><p style="margin-top:10px"><a class="link-more" href="/categories/">카테고리 전체 보기 →</a></p></div>\n'
            '</aside>\n'
            '</div></div>\n'
            % (C.MEASURED_WEEK, esc(C.SERVICE_HERO_TITLE), esc(C.SERVICE_HERO_SUB), esc(C.SERVICE_HERO_CTA),
               hero_fact_html, C.MEASURED_WEEK, self.examples_html(), "".join(p_opts), "".join(b_opts), "".join(c_opts), C.MEASURED_WEEK,
               self.mine_promo_html(), self.facts_html(), self.calc_html(), self.notebook_html(), sit_rows, len(ds.pool_keys), chips)
        )
        title = "선물, 실패하기 전에 처방받으세요 — 선물 지뢰 검사 · AI 6곳 언급 데이터 선물 처방전"
        desc = ("상대와 상황, 예산, 피하고 싶은 실패만 고르면 AI 6곳이 가장 많이 언급한 브랜드로 실패 위험 판정, 피해야 할 선물(금지 목록), "
                "안전한 대안 3안, 건네는 말, 주문 마감일 계산기, 기념일 수첩(D-day), 내 선물 처방전 이미지를 만들어 드립니다. "
                "사려는 선물은 지뢰 검사로 괜찮음/주의/피하기 판정과 대체 3안을 받아 보세요. 출처: GenRank.com")
        jsonld = {
            "@context": "https://schema.org", "@type": "WebSite", "name": C.SERVICE_NAME,
            "url": self.url("/"), "inLanguage": "ko",
            "description": desc,
        }
        self.write("/", self.page(title, desc, "/", "default", body, active="home", datapage="home", jsonld=jsonld))
        self.add_url("/", 1.0)

    # ══════════════════════════════════════════════════════════════════════
    # v4: AI가 말해주지 않은 것 — GenRank API questions/{slug}/results 실측 집계
    # ══════════════════════════════════════════════════════════════════════
    def us_path(self, slug):
        return "/unspoken/%s/" % slug

    def us_cat_name(self, qrec):
        for k in (qrec.get("categories") or []):
            if k in self.ds.cats:
                return self.ds.cats[k]["name"]
            if k in self.ds.cats_all:
                return self.ds.cats_all[k]["name_ko"]
        return "선물"

    def us_terms(self, c):
        return " · ".join(c["terms"])

    def us_rule_html(self, cautions=None):
        cautions = cautions or self.ds.answers["cautions"]
        lis = "".join('<li><b>%s</b><span>%s</span></li>' % (esc(c["label"]), esc(self.us_terms(c))) for c in cautions)
        code = "".join('<li><b>%s</b><code>%s</code></li>' % (esc(c["label"]), esc(c["pattern"])) for c in cautions)
        return ('<ul class="us-terms-list">%s</ul>'
                '<details class="us-rx-det"><summary>실제 정규식 %d개 보기</summary><ul class="us-rx-codes">%s</ul></details>'
                % (lis, len(cautions), code))

    def us_counts_html(self, qrec, compact=False):
        n = qrec["counted"]
        cells = []
        for c in self.ds.answers["cautions"]:
            cnt = qrec["counts"][c["key"]]
            cls = "is-zero" if cnt == 0 else "is-hit"
            if compact:
                cells.append('<span class="us-mini %s"><span class="um-l">%s</span><span class="um-n">%d/%d</span></span>'
                             % (cls, esc(c["short"]), cnt, n))
            else:
                sub = "말한 답변 없음" if cnt == 0 else ("답변 %d개가 언급" % cnt)
                cells.append(
                    '<div class="us-cell %s"><span class="us-cell-label">%s%s</span>'
                    '<span class="us-cell-n"><b>%d</b><small>/%d</small></span>'
                    '<span class="us-cell-sub">%s</span></div>'
                    % (cls, esc(c["label"]), ' <span class="us-core">공통</span>' if c["core"] else '', cnt, n, esc(sub)))
        return "".join(cells)

    def us_official_html(self, cautions=None, extra=True, only_keys=None, heading="공식 자료", brief=False):
        cautions = cautions or self.ds.answers["cautions"]
        if only_keys is not None:
            cautions = [c for c in cautions if c["key"] in only_keys]
        items = []
        for c in cautions:
            offs = c["official"][:1] if brief else c["official"]
            links = "".join('<a href="%s" target="_blank" rel="noopener">%s <span class="us-org">%s</span></a>'
                            % (esc(o["url"]), esc(o["label"]), esc(o["org"])) for o in offs)
            note = ""
            if not brief and c.get("official_note"):
                note = '<p class="us-off-note2">%s</p>' % esc(c["official_note"])
            items.append('<li><div class="us-off-label">%s</div><div class="us-off-links">%s</div>%s</li>'
                         % (esc(c["label"]), links, note))
        if extra:
            for o in GA.OFFICIAL_EXTRA:
                items.append('<li><div class="us-off-label">%s</div><div class="us-off-links">'
                             '<a href="%s" target="_blank" rel="noopener">%s</a></div></li>'
                             % (esc(o["org"]), esc(o["url"]), esc(o["label"])))
        return ('<div class="us-official"><div class="us-off-head"><span class="us-off-k">%s</span>'
                '<span class="us-off-sub">GenRank 데이터 아님 · 빠진 주의를 채우는 정부·공공기관 링크</span></div>'
                '<ul class="us-off-list">%s</ul></div>' % (esc(heading), "".join(items)))

    def us_qgrid_html(self, questions):
        cards = []
        for i, q in enumerate(questions):
            cards.append(
                '<li><a class="uq-card" href="%s">'
                '<span class="uq-top"><span class="uq-no">%02d</span><span class="uq-cat">%s</span></span>'
                '<span class="uq-text">%s</span>'
                '<span class="uq-minis">%s</span>'
                '<span class="uq-more">답변 원문·문맥 보기 →</span></a></li>'
                % (self.us_path(q["slug"]), i + 1, esc(self.us_cat_name(q)), esc(q["text"]),
                   self.us_counts_html(q, compact=True)))
        return '<div class="us-qgrid"><ul class="uql">%s</ul></div>' % "".join(cards)

    # ── 홈: 대표 결과 1건 (버튼 클릭 없이 첫 HTML에 완성) ─────────────────────
    def unspoken_hero_html(self):
        a = self.ds.answers
        if a.get("empty"):
            return ('<section id="unspoken-hero" class="wrap us-hero" aria-label="AI가 말해주지 않은 것 — 대표 결과">'
                    '<div class="us-card"><p class="us-kicker">AI가 말해주지 않은 것 · 대표 결과</p>'
                    '<h2 class="us-q">아직 집계된 AI 답변이 없습니다</h2>'
                    '<p class="us-empty-note">GenRank API의 선물 질문 응답이 아직 도착하지 않았을 때 보이는 화면입니다. '
                    '<a href="/unspoken/">집계 페이지</a>에서 다시 확인하세요.</p></div></section>')
        rec = a["hero"]
        n = rec["counted"]
        cautions = a["cautions"]
        med = next(c for c in cautions if c["key"] == "medication")
        med_cnt = rec["counts"]["medication"]
        q_url = C.GENRANK_QUESTION_URL.format(slug=urllib.parse.quote(rec["slug"], safe=""))
        detail = self.us_path(rec["slug"])
        cat = self.us_cat_name(rec)
        if rec["any_all"] == 0:
            verdict_line = ("이 질문의 AI 답변 %d개 중 <b>6가지 주의를 하나라도 말한 답변은 0개</b>입니다. "
                            "AI는 어떤 브랜드를 살지 추천하지만, 받는 분이 복용 중인 약이 있는지·알레르기가 있는지·교환·환불이 되는지·유통기한과 보관은 어떤지는 말하지 않았습니다." % n)
        else:
            verdict_line = ("이 질문의 AI 답변 %d개 중 <b>공통 4종 주의를 하나라도 말한 답변은 %d개</b>, 6종 기준으로는 %d개입니다."
                            % (n, rec["any_core"], rec["any_all"]))
        models_txt = " · ".join(m["model_name"] for m in rec["answers"])
        no_hit = sum(1 for m in rec["answers"] if m["counted"] and not any(m["hits"][k]["hit"] for k in GA.ALL_KEYS))
        if no_hit == n:
            model_line = "%s — 답변 %d개 모두 주의 표현이 없었습니다." % (models_txt, n)
        else:
            model_line = "%s — 이 중 %d개 답변에서 주의 표현이 발견되지 않았습니다." % (models_txt, no_hit)
        dg = a.get("drink_group") or {"questions": 0, "answers": 0, "medication": 0, "label": GA.DRINK_LABEL}
        fg = a.get("food_group") or {"questions": 0, "answers": 0, "medication": 0, "label": GA.FOOD_LABEL}
        san = a.get("san_answers") or {}
        alc_cnt = san.get("음주", 0) + san.get("과음", 0)
        scope_line = ("이 와인 질문의 AI 답변 %d개 중 복용약 주의를 말한 답변은 %d개이고, 같은 술·차 4개 질문(%s)의 답변 %d개 중에서도 <b>복용약·약물 주의를 말한 답변은 %d개</b>입니다. "
                      "초콜릿까지 5개 질문 답변 %d개도 %d개입니다."
                      % (n, med_cnt, esc(dg.get("label", GA.DRINK_LABEL)), dg.get("answers", 0), dg.get("medication", 0),
                         fg.get("answers", 0), fg.get("medication", 0)))
        limit_line = ("방법론 한계 — <b>음주·과음 자체 주의 항목은 본 6종 집계 범위에 포함되지 않습니다</b>(‘음주·과음’ 표현이 들어간 답변 %d개). "
                      "이 숫자는 의학적 판정이 아니라 답변 원문에 해당 표현이 있는지 센 <b>확인 필요 신호</b>입니다." % alc_cnt)
        html = (
            '<section id="unspoken-hero" class="wrap us-hero" aria-label="AI가 말해주지 않은 것 — 대표 결과">\n'
            '<div class="us-card">\n'
            '<div class="us-top"><span class="us-kicker">AI가 말해주지 않은 것 · 대표 결과</span>'
            '<span class="us-week">GenRank API v2 · 응답 원문(response_text) · %s 주 · 방법론 v%s</span></div>\n'
            '<div class="us-headrow">\n'
            '<div class="us-qbox"><p class="us-qlabel">GenRank 질문 · %s · %s</p>'
            '<h2 class="us-q"><a href="%s" target="_blank" rel="noopener">“%s”</a></h2>'
            '<p class="us-qmeta">AI 6곳 답변 %d개 · 응답 원문 %s자 전수 검사 · 조회 %s</p></div>\n'
            '<div class="us-verdict"><span class="us-v-k">술·차 4개 질문 답변 중 복용약 주의를 말한 답변</span>'
            '<span class="us-v-n">%d<small>/%d</small></span><span class="us-v-t">와인·위스키·전통주·차 · AI 6곳</span></div>\n'
            '</div>\n'
            '<div class="us-cells">%s</div>\n'
            '<p class="us-verdict-line">%s</p>\n'
            '<p class="us-scope-line">%s</p>\n'
            '<p class="us-modelline"><span class="us-sub-k">AI 6곳</span> %s</p>\n'
            '<p class="us-limit-line">%s</p>\n'
            '<div class="us-cols">\n'
            '<div class="us-how"><div class="us-sub-k">어떻게 셌나</div>'
            '<p>GenRank API v2 <span class="mono">GET /questions/%s/results?language=ko</span> 응답의 표면별 <span class="mono">responses[].response_text</span>에 아래 표현이 들어 있는지만 규칙으로 셉니다. 같은 답변에서 여러 번 나와도 1개로 셉니다.</p>'
            '%s'
            '<p class="us-fine">표현이 달라도 같은 뜻이면 놓칠 수 있습니다. 숫자는 응답 원문에서 기계적으로 센 결과이며, 각 질문 페이지에서 답변 원문 전체를 확인할 수 있습니다.</p></div>\n'
            '<div class="us-offside">%s</div>\n'
            '</div>\n'
            '<div class="us-links"><a class="btn btn-sm" href="%s">답변 6개 원문·문맥 보기 <span class="arr">→</span></a>'
            '<a class="btn-ghost btn-sm" href="%s" target="_blank" rel="noopener">GenRank 질문 페이지에서 원문 보기 ↗</a>'
            '<a class="link-more" href="/unspoken/">14개 선물 질문 전체 집계 →</a></div>\n'
            '</div>\n'
            '</section>\n'
            % (esc(a["week"]), esc(a["methodology"]), esc(cat), esc(rec["slug"]),
               q(q_url), esc(rec["text"]), n, format(rec["chars_total"], ","), esc(a["generated_kst"]),
               dg.get("medication", 0), dg.get("answers", 0), self.us_counts_html(rec), verdict_line, scope_line, esc(model_line), limit_line,
               esc(rec["slug"]), self.us_rule_html(), self.us_official_html(brief=True, heading="빠진 주의 — 공식 자료로 확인하세요"),
               detail, q(q_url))
        )
        return html

    # ── 홈: 전체 집계 요약 ────────────────────────────────────────────────────
    def unspoken_summary_html(self):
        a = self.ds.answers
        if a.get("empty"):
            return ""
        n = a["answer_total"]
        nq = a["question_total"]
        med = next(c for c in a["cautions"] if c["key"] == "medication")
        dg = a.get("drink_group") or {"questions": 0, "answers": 0, "medication": 0, "label": GA.DRINK_LABEL}
        stat_cells = [
            (str(nq), "선물 질문 (active)"),
            (str(n), "AI 답변 원문 (6곳 × %d질문)" % nq),
            ("%d / %d" % (dg.get("medication", 0), dg.get("answers", 0)), "술·차 4개 질문 답변 중 복용약 주의를 말한 답변 (0.0%)"),
            ("%d / %d" % (a["core_any"], n), "공통 4종 중 하나라도 말한 답변 (%.1f%%)" % a["core_any_pct"]),
            ("%d / %d" % (med["count"], n), "복용약 주의를 말한 답변 (%.1f%%)" % med["pct"]),
        ]
        stats = "".join('<div class="us-stat"><b>%s</b><span>%s</span></div>' % (esc(v), esc(l)) for v, l in stat_cells)
        dg_line = ("술·차 4개 질문(%s)의 답변 %d개 중에서도 <b>복용약·약물 주의를 말한 답변은 %d개</b> — 복용약 상호작용이 걱정되는 술·차 답변만 따로 봐도 %d개입니다. "
                   "펜·스카프까지 포함한 %d개 전체에서도 복용약 주의는 %d개입니다."
                   % (esc(dg.get("label", GA.DRINK_LABEL)), dg.get("answers", 0), dg.get("medication", 0), dg.get("medication", 0), n, med["count"]))
        bars = []
        for c in a["cautions"]:
            pct = c["pct"]
            w = pct if c["count"] else 0.0
            bars.append(
                '<li class="%s"><span class="ub-label">%s%s</span>'
                '<span class="ub-bar"><i style="width:%.1f%%"></i></span>'
                '<span class="ub-n"><b>%d</b>/%d</span><span class="ub-q">질문 %d/%d</span></li>'
                % ("is-core" if c["core"] else "is-extra", esc(c["label"]),
                   ' <span class="us-core">공통</span>' if c["core"] else "", w, c["count"], n, c["questions"], nq))
        return (
            '<section id="unspoken-all" class="wrap us-all" aria-label="선물 질문 AI 답변 전수 집계">\n'
            '<div class="sec-head"><span class="sec-no">!</span><h2>선물 질문 %d개 · AI 답변 %d개 전수 집계</h2>'
            '<span class="sec-aside">GenRank API questions/{slug}/results · %s 주 · %s</span></div>\n'
            '<div class="us-stats">%s</div>\n'
            '<p class="us-scope-line">%s</p>\n'
            '<ul class="us-bars">%s</ul>\n'
            '%s\n'
            '<p class="us-more"><a class="btn btn-sm" href="/unspoken/">14개 질문 전체 집계·방법론 보기 <span class="arr">→</span></a>'
            '<a class="link-more" href="/status/">빈 결과·지연·API 오류 화면 재현 →</a></p>\n'
            '</section>\n'
            % (nq, n, esc(a["week"]), esc(a["generated_kst"]), stats, dg_line, "".join(bars), self.us_qgrid_html(a["questions"]))
        )

    def tools_strip_html(self):
        return (
            '<section id="more-tools" class="wrap tools-strip" aria-label="다른 도구">'
            '<div class="sec-head"><span class="sec-no">+</span><h2>다른 도구</h2>'
            '<span class="sec-aside">첫 화면을 가볍게 하려고 아래 메뉴로 옮겼습니다</span></div>'
            '<div class="tool-links">'
            '<a href="/tools/"><b>기념일 수첩 · 주문 마감일 계산기</b><span>받을 날짜에서 주말·공휴일을 뺀 주문 마감일 역산, D-day 저장(.ics)</span></a>'
            '<a href="/mine/"><b>선물 지뢰 검사</b><span>사려는 선물이 괜찮음/주의/피하기인지 + 대체 3안</span></a>'
            '<a href="/faq/"><b>FAQ 12</b><span>부모님·직장 상사·명절 선물 등</span></a>'
            '<a href="/cases/"><b>상황별 처방 사례 6 (예시)</b><span>가상의 시나리오로 보는 처방 규칙</span></a>'
            '<a href="/status/"><b>상태 화면</b><span>빈 결과·지연·API 오류·출처 링크 실패 재현</span></a>'
            '</div></section>'
        )

    def _wizard_html(self):
        ds = self.ds
        personas = ds.personas
        p_opts = []
        for i, p in enumerate(personas):
            p_opts.append(
                '<button type="button" class="opt" data-persona="%s" aria-pressed="false">'
                '<span class="opt-top">%s<span class="opt-name">%s</span>%s<span class="opt-num">%02d</span></span>'
                '<span class="opt-desc">%s — %s</span></button>'
                % (p["id"], persona_icon(p["id"]), esc(p["name"]),
                   ' <span class="opt-tag">청탁금지법 기준</span>' if p["id"] == "colleagues" else "",
                   i + 1, esc(p["line"]), esc(p["desc"]))
            )
        b_opts = []
        for i, b in enumerate(ds.budgets):
            b_opts.append(
                '<button type="button" class="opt" data-budget="%s" aria-pressed="false">'
                '<span class="opt-top"><span class="opt-name">%s</span><span class="opt-num">%02d</span></span>'
                '<span class="opt-desc">%s</span></button>' % (b["id"], esc(b["label"]), i + 1, esc(b["desc"]))
            )
        c_opts = []
        for i, c in enumerate(ds.concerns):
            c_opts.append(
                '<button type="button" class="opt" data-concern="%s" aria-pressed="false">'
                '<span class="opt-top"><span class="opt-name">%s</span><span class="opt-num">%02d</span></span>'
                '<span class="opt-desc">%s</span></button>' % (c["id"], esc(c["label"]), i + 1, esc(c["help"]))
            )
        return (
            '<section id="diagnose" class="wrap" data-wizard aria-label="선물 진단표">\n'
            '<div class="panel">\n'
            '<div class="panel-head"><div class="ph-title"><span class="rx-mark" aria-hidden="true">Rx</span> 내 선물 처방 받기</div>\n'
            '<ol class="steps" aria-label="진행 단계">\n'
            '<li data-step-dot="1" class="is-active"><span class="n">01</span> 누구에게</li>\n'
            '<li data-step-dot="2"><span class="n">02</span> 어떤 상황</li>\n'
            '<li data-step-dot="3"><span class="n">03</span> 예산</li>\n'
            '<li data-step-dot="4"><span class="n">04</span> 피하고 싶은 실패</li>\n'
            '</ol></div>\n'

            '<div class="step" data-step="1">'
            '<h2 class="step-title" tabindex="-1">누구에게 선물하나요?</h2>'
            '<p class="step-hint">받는 분을 고르면 다음 단계로 넘어갑니다. 직장동료·은사를 고르면 청탁금지법 기준도 함께 표시합니다.</p>'
            '<div class="opt-grid" role="group" aria-label="받는 분">%s</div></div>\n'

            '<div class="step" data-step="2" hidden>'
            '<h2 class="step-title" tabindex="-1">어떤 상황인가요?</h2>'
            '<p class="step-hint">상황을 고르면 그 자리에 맞는 처방 순서와 주문 여유가 달라집니다.</p>'
            '<p class="legal-hint" data-legal-hint hidden><b>청탁금지법(김영란법) 기준</b> 직무 관련 공직자·교원 등에게는 선물 1회 5만원 이하(2024.8.27. 시행령 개정). 결과 화면에 기준 배지와 유의사항을 표시합니다.</p>'
            '<div class="opt-grid" data-opts="situations" role="group" aria-label="상황"></div></div>\n'

            '<div class="step" data-step="3" hidden>'
            '<h2 class="step-title" tabindex="-1">예산은 어느 정도인가요?</h2>'
            '<p class="step-hint">가격은 데이터에 없어서 단정하지 않습니다. 예산에 맞는 질문과 참고 가격대 가이드로 고릅니다. ‘아직 미정’이면 참고 상한 30만원 이내 카테고리로 우선 처방합니다.</p>'
            '<div class="opt-grid" role="group" aria-label="예산">%s</div></div>\n'

            '<div class="step" data-step="4" hidden>'
            '<h2 class="step-title" tabindex="-1">가장 피하고 싶은 실패는 무엇인가요?</h2>'
            '<p class="step-hint">이 답에 따라 ‘실패 위험 판정’과 ‘피해야 할 선물(금지 목록)’, 3안의 순서가 바뀝니다.</p>'
            '<div class="opt-grid" role="group" aria-label="걱정">%s</div></div>\n'

            '<div class="step-foot" style="padding:0 24px 18px;border-top:0;margin-top:0"><button type="button" class="btn-ghost btn-sm" data-back hidden>← 이전 단계</button>'
            '<span class="foot-note">처방 데이터 측정 주 %s · AI 답변 원문 %s 주 · 출처: GenRank.com</span></div>\n'
            '</div>\n<p class="wizard-msg" id="wizard-msg" role="status"></p>\n'
            '</section>\n'
            % ("".join(p_opts), "".join(b_opts), "".join(c_opts), C.MEASURED_WEEK, self.ds.answer_week or C.MEASURED_WEEK)
        )

    # ── v4.1 홈: 히어로 바로 아래 '내 선물 처방 받기' 빠른 진입 CTA ────────────
    def quickstart_html(self):
        ex = next((e for e in C.EXAMPLES if e["href"].startswith("/result/") and "parents-birthday" in e["href"]),
                  next(e for e in C.EXAMPLES if e["href"].startswith("/result/")))
        return (
            '<section id="quick-start" class="wrap qs-sec" aria-label="선물 처방 안내 — 4단계 진단">\n'
            '<div class="qs-card">\n'
            '<div class="qs-copy"><p class="qs-k">선물 실패 방지 처방전 · GiftRx — 4단계 처방 안내</p>\n'
            '<h2 class="qs-h">누구에게 · 상황 · 예산 · 걱정, 4가지만 고르면 선물 3안을 처방합니다</h2>\n'
            '<p class="qs-sub">AI 6곳이 가장 많이 언급한 브랜드(GenRank)로 <b>피해야 할 선물</b>과 <b>안전한 대안 3안</b>을 고릅니다. '
            'AI가 말하지 않은 주의는 응답 원문 84개 집계로 확인합니다.</p></div>\n'
            '<div class="qs-actions"><a class="btn-ghost btn-sm" href="%s">완성 처방 예시 <span class="arr">→</span></a></div>\n'
            '</div></section>\n' % q(ex["href"])
        )

    # ── v4 홈 (기존 v3 홈은 build_home_legacy 로 보존) ─────────────────────────
    def build_home(self):
        ds = self.ds
        a = ds.answers
        sit_rows = "".join(
            '<li><a href="/situations/%s/"><span class="sl-m">%s</span><span class="sl-h">%s</span><span class="sl-a">→</span></a></li>'
            % (esc(s["slug"]), esc(ds.persona_by_id[s["persona"]]["short"]), esc(s["h1"])) for s in ds.situations
        )
        chips = "".join('<a class="pill" href="/c/%s/">%s</a>' % (esc(k), esc(ds.cats[k]["name"])) for k in ds.pool_keys[:14])
        if a.get("empty"):
            hero_line = "선물 질문에 AI 6곳이 답한 원문을 집계하고 있습니다. 아래에서 선물 처방은 바로 받을 수 있습니다."
            week_kicker = C.SITE_UPDATED
        else:
            med = next(c for c in a["cautions"] if c["key"] == "medication")
            dg = a.get("drink_group") or {"questions": 0, "answers": 0, "medication": 0, "label": GA.DRINK_LABEL}
            fg = a.get("food_group") or {"questions": 0, "answers": 0, "medication": 0, "label": GA.FOOD_LABEL}
            hero_line = ("술·차 4개 질문(%s)에 대한 AI 6곳 답변 %d개 중 복용약 주의를 말한 답변은 %d개 — 와인·위스키·전통주·차(초콜릿까지 %d개) 답변에서도 %d개였습니다. "
                         "선물 질문 %d개·AI 답변 %d개 전체로 보면 공통 4종 주의를 말한 답변 %d개(%.1f%%), 복용약은 %d개입니다. "
                         "받는 사람·상황·예산·걱정만 고르면 AI 6곳 언급 데이터로 선물 3안을 처방합니다."
                         % (dg.get("label", GA.DRINK_LABEL), dg.get("answers", 0), dg.get("medication", 0), fg.get("answers", 0), fg.get("medication", 0),
                            a["question_total"], a["answer_total"], a["core_any"], a["core_any_pct"], med["count"]))
            week_kicker = a["week"]
        body = (
            '<div class="wrap">\n'
            '<section class="hero hero-v4">\n'
            '<p class="kicker"><span class="kicker-inner"><span class="brand-case">선물 실패 방지 처방전 · GiftRx</span> — GenRank 2027 공모전 개발 트랙 · AI 답변 원문 집계 %s 주</span></p>\n'
            '<h1 class="hero-title">AI는 선물을 추천하면서,<br><em>무엇을 말하지 않았을까</em></h1>\n'
            '<p class="hero-sub">%s</p>\n'
            '<div class="hero-cta-row"><a class="btn" href="#diagnose">내 선물 처방 받기 <span class="arr">↓</span></a>'
            '<a class="btn-ghost" href="#unspoken-hero">대표 결과 보기 <span class="arr">↓</span></a>'
            '<a class="btn-ghost btn-sm" href="/unspoken/">14개 질문 전체 집계 <span class="arr">→</span></a></div>\n'
            '%s\n'
            '</section>\n'
            '</div>\n'
            '%s\n%s\n%s\n%s\n%s\n%s\n%s\n'
            '<div class="wrap"><div class="home-lower">\n'
            '<section><h2 class="block-title">상황별 선물 처방 <span class="mono">13 SITUATIONS</span></h2>'
            '<ul class="sit-list">%s</ul>'
            '<p style="margin-top:14px"><a class="link-more" href="/situations/">상황별 페이지 전체 보기 →</a></p></section>\n'
            '<aside>'
            '<div class="recent-box" id="recent-box" hidden><h3>최근 처방전</h3><ul></ul></div>\n'
            '<div class="note-box" style="margin-top:16px"><h3>이 서비스는</h3>'
            '<p>GenRank.com 한국 지수와 AI 답변 원문을 읽어 <b>선물 결정</b>에 필요한 형태로 바꿉니다. 받는 사람·상황·예산·걱정을 고르면 실패 위험 판정, 피해야 할 선물, 안전한 대안 3안을 처방합니다.</p>'
            '<p><a class="link-more" href="/about/">데이터 쓰임과 한계 보기 →</a> · <a class="link-more" href="/cases/">처방 사례 6 →</a> · <a class="link-more" href="/faq/">FAQ 12 →</a></p></div>\n'
            '<div class="note-box" style="margin-top:16px"><h3>처방 카테고리 %d</h3><p class="small muted">GenRank 선물 관련 카테고리 105곳 중 처방(받는 사람·상황·걱정)에 쓰는 %d곳입니다. 카테고리마다 AI 6곳이 가장 많이 언급한 브랜드 3곳과 선물 포인트를 정리했습니다.</p>'
            '<div class="cat-chips">%s</div><p style="margin-top:10px"><a class="link-more" href="/categories/">카테고리 전체 보기 →</a></p></div>\n'
            '</aside>\n'
            '</div></div>\n'
            % (esc(week_kicker), esc(hero_line), self.date_line_html(),
               self.quickstart_html(), self.unspoken_hero_html(), self.examples_html(), self._wizard_html(),
               self.unspoken_summary_html(), self.facts_html(), self.tools_strip_html(), sit_rows, len(ds.pool_keys), len(ds.pool_keys), chips)
        )
        title = "선물 실패 방지 처방전 · GiftRx — AI는 선물을 추천하면서 무엇을 말하지 않았을까 (GenRank 2027)"
        desc = ("술·차 4개 질문(와인·위스키·전통주·차)에 대한 AI 6곳 답변 24개 중 복용약 주의를 말한 답변 0개. GenRank 선물 질문 14개·AI 답변 84개 전수 검사에서 공통 4종 주의를 말한 답변 11개(13.1%) · 복용약 0/84 · 알레르기 1/84 · 교환·환불 5/84 · 유통기한·보관 6/84. "
                "AI가 추천하면서 말하지 않은 주의를 공식 자료로 확인하고, 받는 사람·상황·예산에 맞는 선물 처방 3안도 받아 보세요. 출처: GenRank.com")
        jsonld = {
            "@context": "https://schema.org", "@type": "WebSite", "name": C.SERVICE_NAME,
            "url": self.url("/"), "inLanguage": "ko",
            "description": desc,
        }
        self.write("/", self.page(title, desc, "/", "default", body, active="home", datapage="home", jsonld=jsonld))
        self.add_url("/", 1.0)

    # ── /unspoken/ : 14개 질문 전체 집계 ──────────────────────────────────────
    def build_unspoken_index(self):
        a = self.ds.answers
        if a.get("empty"):
            body = (
                '<div class="wrap"><header class="page-head"><p class="crumbs"><a href="/">홈</a> / AI가 말해주지 않은 것</p>'
                '<h1>AI가 말해주지 않은 것</h1>'
                '<p class="lede">아직 집계된 AI 답변 원문이 없습니다. GenRank API의 새 측정 주 응답이 도착하면 이 페이지에 자동으로 반영됩니다.</p>'
                '<div class="meta-row"><span class="tag">업데이트 %s</span><span class="tag">출처: GenRank.com</span></div></header>'
                '<div class="state-box is-empty"><h2>빈 결과 — 집계할 답변 0개</h2>'
                '<p>마지막 성공 스냅샷이 없을 때 보이는 화면입니다. GenRank 질문 페이지에서 직접 확인하시거나 <a href="/status/">상태 화면 안내</a>를 참고하세요.</p></div>'
                '<div class="cta-row"><a class="btn" href="/#diagnose">내 선물 처방 받기 →</a><a class="btn-ghost" href="/status/">상태 화면 보기</a></div>'
                '</div>' % UPDATED_DATE)
            self.write("/unspoken/", self.page("AI가 말해주지 않은 것 — 집계 준비 중 | 선물 실패 방지 처방전 · GiftRx",
                                               "GenRank 선물 질문 AI 답변 원문 주의누락 집계.", "/unspoken/", "default", body, active="unspoken"))
            self.add_url("/unspoken/", 0.9)
            return
        n = a["answer_total"]
        nq = a["question_total"]
        med = next(c for c in a["cautions"] if c["key"] == "medication")
        dg = a.get("drink_group") or {"questions": 0, "answers": 0, "medication": 0, "label": GA.DRINK_LABEL}
        fg = a.get("food_group") or {"questions": 0, "answers": 0, "medication": 0, "label": GA.FOOD_LABEL}
        stat_cells = [
            (str(nq), "선물 질문 (active)"),
            (str(n), "AI 답변 원문 (6곳 × %d질문)" % nq),
            ("%d / %d" % (dg.get("medication", 0), dg.get("answers", 0)), "술·차 4개 질문 답변 중 복용약 주의를 말한 답변 (0.0%)"),
            ("%d / %d" % (a["core_any"], n), "공통 4종 중 하나라도 말한 답변 (%.1f%%)" % a["core_any_pct"]),
            ("%d / %d" % (a["all_any"], n), "6종 중 하나라도 말한 답변 (%.1f%%)" % a["all_any_pct"]),
            ("%d / %d" % (med["count"], n), "복용약 주의를 말한 답변"),
        ]
        stats = "".join('<div class="us-stat"><b>%s</b><span>%s</span></div>' % (esc(v), esc(l)) for v, l in stat_cells)
        drink_line = ("술·차·초콜릿 등 먹는 선물만 따로 봐도: <b>%s 4개 질문의 답변 %d개 중 복용약 주의를 말한 답변 %d개</b>"
                      "(%s까지 5개 질문 답변 %d개 중 %d개). 펜·스카프까지 포함한 84개 전체의 0개가 ‘억지 지표’가 아니라는 뜻입니다."
                      % (esc(dg.get("label", GA.DRINK_LABEL)), dg.get("answers", 0), dg.get("medication", 0),
                         esc(fg.get("label", GA.FOOD_LABEL)), fg.get("answers", 0), fg.get("medication", 0)))
        rows = []
        for c in a["cautions"]:
            off = "".join('<a href="%s" target="_blank" rel="noopener">%s <span class="us-org">%s</span></a>'
                          % (esc(o["url"]), esc(o["label"]), esc(o["org"])) for o in c["official"])
            rows.append(
                '<tr class="%s"><th scope="row"><b class="ut-label">%s</b>%s<p class="ut-terms">%s</p></th>'
                '<td class="ut-n"><b>%d</b><small>/%d</small><span class="ut-pct">%.1f%%</span></td>'
                '<td class="ut-q">%d / %d 질문</td><td class="ut-off">%s</td></tr>'
                % ("is-core" if c["core"] else "is-extra", esc(c["label"]),
                   ' <span class="us-core">공통</span>' if c["core"] else ' <span class="us-extra">추가</span>',
                   esc(self.us_terms(c)), c["count"], n, c["pct"], c["questions"], nq, off))
        table = (
            '<div class="us-tablewrap"><table class="us-table-full">'
            '<caption>GenRank API 응답 원문(response_text)에서 주의 표현이 들어 있는 답변 수 — 답변 %d개 (표면 6곳 × 질문 %d개)</caption>'
            '<thead><tr><th>주의 항목</th><th>말한 답변</th><th>질문 커버리지</th><th>공식 자료 (GenRank 데이터 아님)</th></tr></thead>'
            '<tbody>%s</tbody></table></div>' % (n, nq, "".join(rows)))
        san = a.get("san_answers") or {}
        san_txt = " · ".join("%s %d개" % (k, v) for k, v in san.items())
        method = (
            '<section class="sec" id="method"><div class="sec-head"><span class="sec-no">§</span><h2>셈 방법 — 무엇을 세었고 무엇을 세지 않았나</h2>'
            '<span class="sec-aside">규칙 기반 · 서비스 자체 셈</span></div>'
            '<ul class="plain-list">'
            '<li><b>API 경로</b> — GenRank API v2 <span class="mono">GET /questions/{slug}/results?language=ko</span>를 선물 질문 %d개에 대해 질문별로 1회씩 조회했습니다(2026-12-27 · 쿼터 14건). 응답의 <span class="mono">responses[].response_text</span>가 표면(AI 6곳)별 원문 답변입니다.</li>'
            '<li><b>대상 질문</b> — 스냅샷의 선물 관련 카테고리 105곳(이 중 처방에 쓰는 카테고리는 56곳)의 active 질문 중 원문에 ‘선물’이 들어간 질문 전부(%d개)입니다. 질문 원문과 GenRank 질문 페이지 링크를 아래 목록에 그대로 두었습니다.</li>'
            '<li><b>셈 규칙</b> — 주의 항목마다 표의 “찾는 표현”을 정규식으로 응답 원문에서 찾습니다. 항목별로 응답 1개에서 여러 번 나와도 1개로 셉니다. 분모는 응답 상태가 ok이고 원문이 비어 있지 않은 답변 %d개입니다(제외 %d개).</li>'
            '<li><b>세지 않은 것 / 한계</b> — 표현이 다르면 같은 뜻이어도 놓칩니다. 참고로 ‘약사·의사·상담·음주·과음’ 표현이 들어간 답변은 %s였습니다. <b>음주·과음 자체 주의 항목은 본 6종 집계 범위에 포함되지 않습니다</b>(방법론 한계). 키워드 규칙은 서비스 자체 규칙이며 GenRank의 판정이 아니고, 이 숫자는 의학적 판정이 아니라 답변 원문에 표현이 있는지 센 <b>확인 필요 신호</b>입니다.</li>'
            '<li><b>세 가지를 구분합니다</b> — ① 답변 원문·표면·질문·측정 주는 <b>GenRank API 데이터</b>, ② 주의 포함 여부 O/X는 <b>이 서비스의 정규식 규칙</b>, ③ 공식 자료 링크는 정부·공공기관 페이지로 서비스가 덧붙인 <b>참고 링크</b>입니다.</li>'
            '<li><b>새 측정 주 자동 반영</b> — GenRank 한국 지수는 매주 일요일 시작 주로 확정됩니다. <span class="mono">python3 scripts/fetch_gift_answers.py</span>로 새 주를 받으면, 빌드는 가장 최신 <span class="mono">week_start</span>를 자동으로 골라 이 페이지·질문 페이지·홈을 다시 씁니다. 현재 집계: <b>%s 주 · 방법론 v%s · 마지막 갱신 %s</b>.</li>'
            '</ul>%s</section>'
            % (nq, nq, n, a.get("skipped_total", 0), esc(san_txt), esc(a["week"]), esc(a["methodology"]), esc(a["generated_kst"]),
               self.us_rule_html())
        )
        official = ('<section class="sec" id="official"><div class="sec-head"><span class="sec-no">↗</span>'
                    '<h2>빠진 주의를 채우는 공식 자료</h2><span class="sec-aside">정부·공공기관 페이지 · GenRank 데이터 아님</span></div>%s</section>'
                    % self.us_official_html(extra=True))
        qlist = ('<section class="sec" id="questions"><div class="sec-head"><span class="sec-no">Q</span>'
                 '<h2>선물 질문 %d개 — AI 답변 6개씩 전수 검사</h2>'
                 '<span class="sec-aside">질문을 누르면 답변 원문·문맥을 볼 수 있습니다</span></div>%s</section>'
                 % (nq, self.us_qgrid_html(a["questions"])))
        note_html = ('<section class="sec"><div class="sec-head"><h2>상태·갱신 안내</h2></div>'
                     '<p class="lede">이 페이지는 정적 빌드 타임 스냅샷(%s 주 · 방법론 v%s)으로 그려집니다. '
                     '빈 결과·지연·API 오류·출처 링크 실패 때 보이는 화면은 <a href="/status/">상태 화면 페이지</a>에서 직접 재현해 볼 수 있습니다. '
                     '새 측정 주는 <span class="mono">python3 scripts/fetch_gift_answers.py</span> → <span class="mono">python3 scripts/build_site.py</span> 순서로 반영됩니다.</p></section>'
                     % (esc(a["week"]), esc(a["methodology"])))
        body = (
            '<div class="wrap">\n'
            '<header class="page-head">'
            '<p class="crumbs"><a href="/">홈</a> / AI가 말해주지 않은 것</p>'
            '<p class="kicker">AI가 말해주지 않은 것 · GENRANK API RESPONSE AUDIT</p>'
            '<h1>AI는 선물을 추천하면서, 무엇을 말하지 않았을까</h1>'
            '<p class="lede">GenRank에 올라온 선물 질문 %d개에 AI 6곳이 답한 원문 %d개를 전수 검사했습니다. '
            '핵심 근거 — 술·차 4개 질문(%s)의 답변 %d개 중 복용약·약물 주의를 말한 답변은 <b>%d개</b>입니다. '
            '선물 질문 전체로 보면 알레르기·교환·환불·유통기한·보관 같은 공통 4종 주의를 하나라도 말한 답변은 <b>%d개(%s%%)</b>, 복용약 주의는 <b>%d개</b>였습니다. '
            '모두 GenRank API <span class="mono">questions/{slug}/results</span> 응답 원문에서 규칙으로 센 실측값이며, 의학적 판정이 아닌 <b>확인 필요 신호</b>입니다.</p>'
            '<div class="meta-row"><span class="tag">측정 주 %s</span><span class="tag">방법론 v%s</span><span class="tag">마지막 갱신 %s</span>'
            '<span class="tag">응답 원문 %s자</span><span class="tag">출처: GenRank.com</span></div>%s'
            '<div class="cta-row"><a class="btn" href="/#unspoken-hero">대표 결과 보기 <span class="arr">→</span></a>'
            '<a class="btn-ghost" href="/status/">상태 화면 재현 (빈 결과·지연·오류·링크 실패)</a>'
            '<a class="btn-ghost" href="/#diagnose">내 선물 처방 받기</a></div>'
            '</header>\n'
            '<section class="sec"><div class="sec-head"><span class="sec-no">!</span><h2>집계 요약</h2>'
            '<span class="sec-aside">공통 4종 + 추가 2종</span></div>'
            '<div class="us-stats">%s</div><p class="us-scope-line">%s</p>%s</section>\n'
            '%s\n%s\n%s\n%s\n%s\n</div>'
            % (nq, n, esc(dg.get("label", GA.DRINK_LABEL)), dg.get("answers", 0), dg.get("medication", 0), a["core_any"], a["core_any_pct"], med["count"],
               esc(a["week"]), esc(a["methodology"]),
               esc(a["generated_kst"]), format(a["chars_total"], ","), self.date_line_html(), stats, drink_line, table, method, official, qlist,
               self.source_box(), note_html)
        )
        title = "AI가 말해주지 않은 것 — 선물 질문 14개 · AI 답변 84개 전수 집계 | 선물 실패 방지 처방전 · GiftRx"
        desc = ("술·차 4개 질문(와인·위스키·전통주·차) AI 답변 24개 중 복용약 주의 0/24. GenRank 선물 질문 14개·답변 84개 전수 검사: 공통 4종 주의 11/84 · 알레르기 1/84 · 교환·환불 5/84 · 유통기한·보관 6/84 · "
                "카페인 3/84 · 어린이 안전 2/84. 응답 원문 링크와 공식 자료(식약처·소비자원·국가기술표준원) 포함. 출처: GenRank.com")
        self.write("/unspoken/", self.page(title, desc, "/unspoken/", "default", body, active="unspoken", datapage="unspoken-index"))
        self.add_url("/unspoken/", 0.9)

    # ── /unspoken/{slug}/ : 질문별 상세 (답변 6개 원문·셈 문맥) ─────────────────
    def build_unspoken_pages(self):
        a = self.ds.answers
        if a.get("empty"):
            return 0
        qs = a["questions"]
        for idx, rec in enumerate(qs):
            body = self._unspoken_detail_html(rec, idx, qs)
            title = "“%s” — AI 6곳 중 주의를 말한 답변 %d/%d | AI가 말해주지 않은 것" % (rec["text"], rec["any_core"], rec["counted"])
            desc = ("GenRank 선물 질문 “%s”에 대한 AI 6곳 답변 원문 %d개 전수 검사. 공통 4종 주의를 말한 답변 %d개 — "
                    "복용약 %d/%d · 알레르기 %d/%d · 교환·환불 %d/%d · 유통기한·보관 %d/%d. 응답 원문 전체와 공식 자료 링크 포함. 출처: GenRank.com"
                    % (rec["text"], rec["counted"], rec["any_core"], rec["counts"]["medication"], rec["counted"], rec["counts"]["allergy"], rec["counted"],
                       rec["counts"]["exchange"], rec["counted"], rec["counts"]["expiry"], rec["counted"]))
            og = "default"
            cats = rec.get("categories") or []
            if cats and cats[0] in self.ds.cats:
                og = "c/%s" % cats[0]
            self.write(self.us_path(rec["slug"]),
                       self.page(title, desc, self.us_path(rec["slug"]), og, body, active="unspoken", datapage="unspoken"))
            self.add_url(self.us_path(rec["slug"]), 0.7)
        return len(qs)

    def _unspoken_detail_html(self, rec, idx, qs):
        a = self.ds.answers
        n = rec["counted"]
        cat = self.us_cat_name(rec)
        q_url = C.GENRANK_QUESTION_URL.format(slug=urllib.parse.quote(rec["slug"], safe=""))
        med = next(c for c in a["cautions"] if c["key"] == "medication")
        med_cnt = rec["counts"]["medication"]
        zero_keys = [c["key"] for c in a["cautions"] if rec["counts"][c["key"]] == 0]
        hit_keys = [c["key"] for c in a["cautions"] if rec["counts"][c["key"]] > 0]
        hit_names = [c["label"] for c in a["cautions"] if rec["counts"][c["key"]] > 0]
        ans_cards = []
        for m in rec["answers"]:
            hits = [c for c in a["cautions"] if m["hits"][c["key"]]["hit"]]
            if hits:
                chips = []
                for c in hits:
                    h = m["hits"][c["key"]]
                    chips.append('<div class="ua-hit"><span class="ua-hit-k">%s</span><span class="ua-hit-t">%s</span>'
                                 '<q class="ua-snip">%s</q></div>'
                                 % (esc(c["label"]), esc(" · ".join(h["terms"])), esc(h["snippet"])))
                hit_html = '<div class="ua-hits">%s</div>' % "".join(chips)
            else:
                hit_html = '<p class="ua-none">6가지 주의 표현이 이 답변에 없었습니다.</p>'
            cites = " · ".join('<a href="%s" target="_blank" rel="noopener">%s</a>'
                               % (esc(c["url"]), esc(c["domain"] or c["title"] or "출처")) for c in m["citations"][:6])
            weight_txt = (" · 가중치 %s" % m["weight"]) if m.get("weight") is not None else ""
            raw_text = esc(m["text"]).replace("\n", "<br>")
            ans_cards.append(
                '<article class="us-ans%s" data-model="%s">'
                '<div class="us-ans-head"><b>%s</b><span class="us-ans-meta">%s%s · %s자</span>'
                '<span class="us-ans-flag %s">%s</span></div>'
                '%s'
                '<details class="us-ans-text"><summary>이 답변 원문 전체 보기 (%s자)</summary><div class="ua-text">%s</div></details>'
                '%s'
                '</article>'
                % (" is-hit" if hits else "", esc(m["model_id"]),
                   esc(m["model_name"]), esc(m["provider"]), esc(weight_txt), format(m["chars"], ","),
                   "is-hit" if hits else "is-none",
                   ("주의 %d개 언급" % len(hits)) if hits else "주의 표현 없음",
                   hit_html, format(m["chars"], ","), raw_text,
                   ('<div class="us-ans-cite"><span>답변 인용 출처</span>%s</div>' % cites) if cites else ""))
        prev_q = qs[idx - 1] if idx > 0 else None
        next_q = qs[idx + 1] if idx < len(qs) - 1 else None
        nav = '<nav class="us-pnav" aria-label="다른 질문">'
        if prev_q:
            nav += '<a class="us-prev" href="%s"><span>← 이전 질문</span><b>%s</b></a>' % (self.us_path(prev_q["slug"]), esc(prev_q["text"]))
        else:
            nav += '<span></span>'
        if next_q:
            nav += '<a class="us-next" href="%s"><span>다음 질문 →</span><b>%s</b></a>' % (self.us_path(next_q["slug"]), esc(next_q["text"]))
        nav += '</nav>'
        if rec["any_all"] == 0:
            verdict_line = "AI 답변 %d개 모두 6가지 주의를 하나도 말하지 않았습니다." % n
        else:
            verdict_line = "공통 4종 중 하나라도 말한 답변 %d/%d · 6종 중 하나라도 %d/%d" % (rec["any_core"], n, rec["any_all"], n)
        dg = a.get("drink_group") or {"questions": 0, "answers": 0, "medication": 0, "label": GA.DRINK_LABEL}
        fg = a.get("food_group") or {"questions": 0, "answers": 0, "medication": 0, "label": GA.FOOD_LABEL}
        san = a.get("san_answers") or {}
        alc_cnt = san.get("음주", 0) + san.get("과음", 0)
        scope_detail = ""
        if rec["slug"] == GA.HERO_SLUG:
            scope_detail = ("<p class=\"us-scope-line\">같은 술·차 4개 질문(%s)의 답변 %d개 중에서도 <b>복용약·약물 주의를 말한 답변은 %d개</b>입니다"
                            "(초콜릿까지 5개 질문 답변 %d개도 %d개).</p>"
                            % (esc(dg.get("label", GA.DRINK_LABEL)), dg.get("answers", 0), dg.get("medication", 0),
                               fg.get("answers", 0), fg.get("medication", 0)))
        limit_detail = ("<p class=\"us-limit-line\">방법론 한계 — <b>음주·과음 자체 주의 항목은 본 6종 집계 범위에 포함되지 않습니다</b>"
                        "(‘음주·과음’ 표현이 들어간 답변 %d개). 의학적 판정이 아닌 <b>확인 필요 신호</b>입니다.</p>" % alc_cnt)
        body = (
            '<div class="wrap">\n'
            '<header class="page-head">'
            '<p class="crumbs"><a href="/">홈</a> / <a href="/unspoken/">AI가 말해주지 않은 것</a> / 질문</p>'
            '<p class="kicker">AI가 말해주지 않은 것 · GENRANK 질문 %s</p>'
            '<h1>“%s”</h1>'
            '<p class="lede">GenRank 한국 지수 active 질문입니다. %s 주에 AI 6곳이 이 질문에 답한 원문 %d개(%s자)를 전수 검사했습니다. '
            'AI 6곳 중 <b>복용약 주의를 말한 답변 %d개</b>, 공통 4종 주의를 하나라도 말한 답변 %d개입니다.</p>'
            '<div class="meta-row"><span class="tag">측정 주 %s</span><span class="tag">방법론 v%s</span><span class="tag">%s</span>'
            '<span class="tag">응답 원문 %d개 · %s자</span><span class="tag">조회 %s</span>'
            '<a class="btn btn-sm" href="%s" target="_blank" rel="noopener">GenRank 질문 페이지에서 원문 보기 ↗</a></div>'
            '</header>\n'
            '<div id="us-state-banner" class="us-state-banner" role="status" hidden></div>\n'
            '<div id="us-state-empty" class="state-box is-empty" hidden><h2>빈 결과 — 이 주에는 집계할 답변이 없습니다</h2>'
            '<p>GenRank API가 이 질문의 새 측정을 아직 마치지 않았거나 응답이 비어 있을 때 보이는 화면입니다. '
            '마지막 성공 스냅샷을 기다리거나 <a href="%s" target="_blank" rel="noopener">GenRank 질문 페이지</a>에서 직접 확인하세요.</p>'
            '<p><a class="btn-ghost btn-sm" href="%s">정상 화면으로</a> <a class="link-more" href="/status/">상태 화면 안내 →</a></p></div>\n'
            '<div id="us-state-slow" class="state-box is-slow" hidden><span class="state-spinner" aria-hidden="true"></span>'
            '<h2>GenRank 답변 원문을 불러오는 중입니다…</h2>'
            '<p>응답이 평소보다 늦어지고 있습니다. 10초 이상 기다려도 그대로면 새로고침하거나 GenRank 질문 페이지에서 직접 확인하세요. '
            '이 사이트는 저장된 스냅샷(%s 주)이 있어 느려도 결과를 먼저 보여드립니다.</p></div>\n'
            '<div id="us-state-error" class="state-box is-error" hidden><h2>GenRank API 응답 오류 (503) — 새 측정을 가져오지 못했습니다</h2>'
            '<p>지금은 새 주 데이터를 받을 수 없습니다. <b>마지막 성공 스냅샷(%s 주 · 방법론 v%s · %s 조회)</b>을 대신 보여드립니다. '
            '잠시 뒤 <a href="%s">다시 시도</a>하거나 <a href="%s" target="_blank" rel="noopener">GenRank 질문 페이지</a>에서 확인하세요.</p></div>\n'
            '<div id="us-state-linkfail" class="state-box is-linkfail" hidden><h2>출처 링크를 열 수 없을 때 — 저장된 원문으로 대체합니다</h2>'
            '<p>GenRank 질문 페이지 링크가 열리지 않아도, 아래 답변 원문 %d개(response_text)와 인용 출처는 이 페이지에 그대로 저장되어 있습니다. '
            '원문 전체를 펼쳐 확인하세요.</p></div>\n'
            '<div id="us-result">\n'
            '<section class="us-detail" aria-label="질문별 주의누락 집계">'
            '<div class="us-detail-top"><div class="us-dverdict"><span class="us-v-k">복용약 주의를 말한 답변</span>'
            '<span class="us-v-n">%d<small>/%d</small></span><span class="us-v-t">AI 6곳 중 %d곳</span></div>'
            '<div class="us-dtop-main"><p class="us-verdict-line"><b>%s</b></p>'
            '<p class="us-modelline"><span class="us-sub-k">셈 기준</span> GenRank API <span class="mono">GET /questions/%s/results?language=ko</span> · <span class="mono">responses[].response_text</span> · %s 주 · 방법론 v%s</p>%s%s</div></div>'
            '<div class="us-cells">%s</div>'
            '</section>\n'
            '<section class="sec" aria-label="AI 6곳 답변 원문과 셈 문맥"><div class="sec-head"><span class="sec-no">A</span>'
            '<h2>AI 6곳 답변 — 무엇을 말했고 무엇이 빠졌나</h2><span class="sec-aside">원문 %d개 · %s자 전수 검사</span></div>'
            '<div class="us-ans-list">%s</div></section>\n'
            '</div>\n'
            '<section class="sec" id="official"><div class="sec-head"><span class="sec-no">↗</span>'
            '<h2>이 질문에서 AI가 말하지 않은 주의 — 공식 자료</h2><span class="sec-aside">GenRank 데이터 아님 · 정부·공공기관 링크</span></div>'
            '%s%s</section>\n'
            '<section class="sec"><div class="sec-head"><span class="sec-no">§</span><h2>셈 기준</h2></div>%s'
            '<p class="us-fine">표현이 달라도 같은 뜻이면 놓칠 수 있습니다. 이 숫자는 의학적 판정이 아닌 <b>확인 필요 신호</b>입니다. 정확한 원문은 위 답변 원문 전체 또는 '
            '<a href="%s" target="_blank" rel="noopener">GenRank 질문 페이지</a>에서 확인하세요.</p></section>\n'
            '%s\n'
            '<div class="cta-row"><a class="btn" href="/unspoken/">14개 선물 질문 전체 집계 <span class="arr">→</span></a>'
            '<a class="btn-ghost" href="/#diagnose">이 질문 말고 내 조건으로 선물 처방 받기</a>'
            '<a class="btn-ghost btn-sm" href="/status/">상태 화면 재현</a></div>\n'
            '%s\n</div>'
            % (esc(rec["slug"]), esc(rec["text"]), esc(rec["week_start"]), n, format(rec["chars_total"], ","), med_cnt, rec["any_core"],
               esc(rec["week_start"]), esc(rec["methodology_version"]), esc(cat), n, format(rec["chars_total"], ","), esc(a["generated_kst"]),
               q(q_url), q(q_url), self.us_path(rec["slug"]),
               esc(rec["week_start"]), esc(rec["week_start"]), esc(rec["methodology_version"]),
               esc(a["generated_kst"]), q(q_url), q(q_url),
               n, med_cnt, n, med_cnt, esc(verdict_line), esc(rec["slug"]), esc(rec["week_start"]), esc(rec["methodology_version"]),
               scope_detail, limit_detail, self.us_counts_html(rec), n, format(rec["chars_total"], ","), "".join(ans_cards),
               self.us_official_html(only_keys=zero_keys, extra=False, heading="AI가 말하지 않은 주의"),
               ('<p class="us-hitnote"><b>이 질문에서 AI가 말한 주의</b> — %s</p>' % esc(" · ".join(hit_names))) if hit_names else "",
               self.us_rule_html(), q(q_url), nav, self.source_box())
        )
        return body

    # ── /status/ : 빈 결과·지연·API 오류·출처 링크 실패 화면 재현 ──────────────
    def build_status(self):
        a = self.ds.answers
        hero_slug = a["hero"]["slug"] if (not a.get("empty") and a.get("hero")) else "food-wine-best-wine-gift"
        base = self.us_path(hero_slug)
        cards = [
            ("empty", "빈 결과", "집계할 AI 답변이 0개일 때", "GenRank API가 이번 주 측정을 아직 마치지 않았거나 응답이 비어 있을 때의 화면입니다. 대신 질문 페이지 링크와 상태 안내를 보여줍니다."),
            ("slow", "지연", "응답이 평소보다 늦어질 때", "불러오는 중 안내를 먼저 보여주고 1.8초 뒤 저장된 스냅샷으로 결과를 그립니다. 10초 이상 걸리면 새로고침·질문 페이지 확인을 안내합니다."),
            ("error", "API 오류", "GenRank API 429·503 등 실패", "새 측정을 가져오지 못했을 때 마지막 성공 스냅샷과 오류 안내를 함께 보여줍니다."),
            ("linkfail", "출처 링크 실패", "GenRank 질문 페이지가 열리지 않을 때", "외부 링크가 열리지 않아도 저장된 응답 원문와 인용 출처를 페이지에서 펼쳐 볼 수 있게 대체합니다."),
        ]
        card_html = "".join(
            '<article class="state-card"><span class="sc-tag">%s</span><h2>%s</h2><p class="sc-sub">%s</p><p>%s</p>'
            '<a class="btn btn-sm" href="%s?state=%s">이 상태 화면 열어 보기 <span class="arr">→</span></a></article>'
            % (esc(k.upper()), esc(title), esc(sub), esc(desc), base, k) for k, title, sub, desc in cards)
        log_html = ""
        try:
            with open(os.path.join(APP, "data", "snapshot", "gift-answers-log.json"), encoding="utf-8") as f:
                lg = json.load(f)
            log_html = ('<p class="small muted">마지막 동기화 기록: <b>%s</b> · API 최신 완료 주 %s · 저장된 주 %s · 받음 %d · 건너뜀 %d · 실패 %d</p>'
                        % (esc(lg.get("ran_at") or ""), esc(lg.get("latest_completed_week") or ""),
                           esc(", ".join(lg.get("weeks_after") or [])), len(lg.get("fetched") or []),
                           len(lg.get("skipped") or []), len(lg.get("failed") or [])))
        except Exception:
            log_html = '<p class="small muted">동기화 기록 파일이 아직 없습니다.</p>'
        body = (
            '<div class="wrap"><header class="page-head">'
            '<p class="crumbs"><a href="/">홈</a> / <a href="/unspoken/">AI가 말해주지 않은 것</a> / 상태 화면</p>'
            '<p class="kicker">STATE PREVIEW · 빈 결과·지연·API 오류·출처 링크 실패</p>'
            '<h1>상태 화면 — 직접 재현해 볼 수 있습니다</h1>'
            '<p class="lede">이 사이트는 정적 빌드 스냅샷으로 그려져 평소에는 바로 열립니다. 아래 버튼은 질문 상세 페이지에 <span class="mono">?state=…</span>를 붙여 '
            '각 상태에서 보이는 화면을 그대로 재현하는 링크입니다. <b>모두 재현용 시연 상태이며 실제 장애가 아닙니다.</b></p>'
            '<div class="meta-row"><span class="tag">집계 %s 주 · 방법론 v%s</span><span class="tag">마지막 갱신 %s</span><span class="tag">출처: GenRank.com</span></div>'
            '</header>\n'
            '<section class="sec"><div class="sec-head"><span class="sec-no">▶</span><h2>상태 미리보기 4종</h2>'
            '<span class="sec-aside">기준 질문: %s</span></div>'
            '<div class="state-grid">%s</div>%s</section>\n'
            '<section class="sec"><div class="sec-head"><span class="sec-no">§</span><h2>실제 장애 때 이렇게 동작합니다</h2></div>'
            '<ul class="plain-list">'
            '<li><b>빈 결과</b> — 이번 주 응답이 0개이면 첫 화면·목록·질문 페이지는 “아직 집계된 AI 답변이 없습니다” 안내와 GenRank 질문 페이지 링크를 보여줍니다. 빈 배열을 억지로 채우지 않습니다.</li>'
            '<li><b>지연</b> — <span class="mono">fetch_gift_answers.py</span>는 요청 타임아웃 45초 후 재시도하고, 브라우저는 저장된 스냅샷으로 먼저 결과를 그린 뒤 “불러오는 중·지연” 안내를 보여줍니다.</li>'
            '<li><b>API 오류</b> — 429(한도)·503 등 실패 시 기존 스냅샷 파일을 덮어쓰지 않고 <span class="mono">gift-answers-log.json</span>에 실패를 기록합니다. 화면에는 마지막 성공 스냅샷의 측정 주와 갱신 시각을 함께 표시합니다.</li>'
            '<li><b>출처 링크 실패</b> — 각 질문 페이지에 GenRank 응답 원문(response_text) 전체와 인용 출처 URL을 저장해 두어, GenRank 질문 페이지가 열리지 않아도 원문을 확인할 수 있습니다.</li>'
            '</ul></section>\n'
            '<div class="cta-row"><a class="btn" href="%s">질문 상세 정상 화면 보기 <span class="arr">→</span></a>'
            '<a class="btn-ghost" href="/unspoken/">14개 질문 전체 집계</a><a class="btn-ghost" href="/unspoken/#method">셈 방법 보기</a></div>\n'
            '%s\n</div>'
            % (esc(a.get("week") or UPDATED_DATE), esc(a.get("methodology") or C.METHODOLOGY_VERSION), esc(a.get("generated_kst") or UPDATED_DATE),
               esc(a["hero"]["text"] if (not a.get("empty") and a.get("hero")) else "부모님 선물용 와인 추천해 줘"),
               card_html, log_html, base, self.source_box()))
        self.write("/status/", self.page("상태 화면 — 빈 결과·지연·API 오류·출처 링크 실패 재현 | 선물 실패 방지 처방전 · GiftRx",
                                         "GenRank 선물 질문 AI 답변 집계의 빈 결과·지연·API 오류·출처 링크 실패 상태 화면을 직접 재현해 볼 수 있습니다.",
                                         "/status/", "default", body, datapage="status"))
        self.add_url("/status/", 0.5)

    # ── /tools/ : 기념일 수첩 · 주문 마감일 계산기 (v3 홈에서 이동) ────────────
    def build_tools(self):
        body = (
            '<div class="wrap"><header class="page-head">'
            '<p class="crumbs"><a href="/">홈</a> / 도구</p>'
            '<p class="kicker">TOOLS · 기념일 수첩 · 주문 마감일 계산기</p>'
            '<h1>기념일 수첩과 주문 마감일 계산기</h1>'
            '<p class="lede">v4에서 첫 화면을 AI 답변 원문 주의누락 집계 중심으로 정리하며, v3의 기념일 수첩(localStorage)과 주문 마감일 계산기를 이 페이지로 옮겼습니다. '
            '받을 날짜를 넣으면 주말·공휴일을 뺀 주문 마감일을 거꾸로 계산하고, 기념일은 이 브라우저에만 저장됩니다(로그인·서버 전송 없음).</p>'
            '</header>\n'
            '<section class="sec">%s</section>\n'
            '<section class="sec">%s</section>\n'
            '%s\n</div>' % (self.calc_html(), self.notebook_html(), self.source_box()))
        self.write("/tools/", self.page("도구 — 기념일 수첩 · 주문 마감일 계산기 | 선물 실패 방지 처방전 · GiftRx",
                                        "받을 날짜에서 주말·공휴일을 뺀 주문 마감일 역산, 기념일 D-day 저장(localStorage), 캘린더 알림(.ics).",
                                        "/tools/", "default", body, datapage="tools"))
        self.add_url("/tools/", 0.6)

    def unspoken_about_html(self):
        a = self.ds.answers
        if a.get("empty"):
            return ""
        n = a["answer_total"]
        nq = a["question_total"]
        med = next(c for c in a["cautions"] if c["key"] == "medication")
        dg = a.get("drink_group") or {"questions": 0, "answers": 0, "medication": 0, "label": GA.DRINK_LABEL}
        rows = "".join('<li><b>%s</b> — %d/%d 답변(%.1f%%) · 질문 %d/%d · 찾는 표현: %s</li>'
                       % (esc(c["label"]), c["count"], n, c["pct"], c["questions"], nq, esc(self.us_terms(c))) for c in a["cautions"])
        return (
            '<section class="sec" id="unspoken"><div class="sec-head"><h2>v4 — AI가 말해주지 않은 것 (업데이트 %s)</h2>'
            '<span class="sec-aside">GenRank API questions/{slug}/results 응답 원문 실측 · %s 주 · 방법론 v%s</span></div>'
            '<p class="lede">GenRank에 올라온 선물 질문 %d개(active, 원문에 ‘선물’)에 AI 6곳이 답한 원문 %d개(%s자)를 '
            'GenRank API v2 <span class="mono">GET /questions/{slug}/results?language=ko</span>로 받아, 응답 원문 <span class="mono">responses[].response_text</span>에 '
            '주의 표현이 들어 있는지 정규식 규칙으로 셌습니다. 그 결과 술·차 4개 질문(%s) 답변 %d개 중에서도 복용약 주의는 <b>%d개</b>였고, '
            '공통 4종 주의 중 하나라도 말한 답변은 %d/%d(%.1f%%)였습니다.</p>'
            '<ul class="plain-list">%s</ul>'
            '<div class="guide-box" style="margin-top:14px"><b>세 가지 구분</b> — ① 답변 원문·표면·질문·측정 주는 <b>GenRank API 데이터</b>, '
            '② 주의 포함 여부 O/X는 <b>서비스 자체 정규식 규칙</b>(GenRank의 판정 아님), ③ 공식 자료 링크(식약처·한국소비자원·국가기술표준원·국민권익위원회)는 '
            '서비스가 덧붙인 <b>참고 링크</b>이며 GenRank 데이터가 아닙니다. 이 숫자는 의학적 판정이 아니라 답변 원문에 표현이 있는지 센 <b>확인 필요 신호</b>입니다.</div>'
            '<ul class="plain-list" style="margin-top:12px">'
            '<li><b>질문별 페이지</b> — <a href="/unspoken/">/unspoken/</a> (목록·셈 방법·공식 자료) · 질문마다 <span class="mono">/unspoken/{slug}/</span>에서 답변 6개 원문 전체와 일치 문맥을 볼 수 있습니다.</li>'
            '<li><b>상태 화면</b> — <a href="/status/">/status/</a>에서 빈 결과·지연·API 오류·출처 링크 실패 화면을 직접 재현해 볼 수 있습니다.</li>'
            '<li><b>갱신</b> — <span class="mono">python3 scripts/fetch_gift_answers.py</span>(새 주만 받기, 하루 쿼터 보호) → <span class="mono">python3 scripts/build_site.py</span>. 빌드는 가장 최신 week_start를 자동으로 골라 반영합니다.</li>'
            '<li><b>방법론 한계</b> — 음주·과음 자체 주의 항목은 본 6종 집계 범위에 포함되지 않습니다.</li>'
            '<li><b>옮긴 도구</b> — v3 홈의 기념일 수첩·주문 마감일 계산기는 <a href="/tools/">/tools/</a>로 옮겼습니다. 처방 데이터 스냅샷은 %s 주(방법론 v%s), AI 답변 원문은 %s 주(방법론 v%s) 기준입니다.</li>'
            '</ul></section>'
            % (UPDATED_DATE, esc(a["week"]), esc(a["methodology"]), nq, n, format(a["chars_total"], ","),
               esc(dg.get("label", GA.DRINK_LABEL)), dg.get("answers", 0), dg.get("medication", 0), a["core_any"], n, a["core_any_pct"], rows,
               C.MEASURED_WEEK, C.METHODOLOGY_VERSION, esc(a["week"]), esc(a["methodology"])))

    # ── 2. 결과 화면 셸 ────────────────────────────────────────────────────
    def build_result_shell(self):
        body = (
            '<div class="wrap">\n<div id="rx-root" data-result>\n'
            '<div class="rx-head"><div class="rx-code"><span>처방전</span><span>측정 주 %s</span><span>출처: <a href="%s" target="_blank" rel="noopener">GenRank.com</a></span></div>'
            '<h1 class="rx-diag">처방전을 불러오는 중입니다…</h1>'
            '<p class="rx-sub">잠시만 기다려 주세요. 화면이 그대로라면 <a href="/#diagnose">처방 받기 첫 화면</a>에서 조건을 다시 골라 주세요.</p></div>\n'
            '<noscript><div class="error-box"><h2>자바스크립트가 필요합니다</h2><p>이 처방전 화면은 번들된 스냅샷 데이터로 결과를 그립니다. 자바스크립트를 켜거나, <a href="/situations/">상황별 선물 처방</a> 페이지에서 미리 계산된 처방을 볼 수 있습니다.</p></div></noscript>\n'
            '</div>\n</div>\n' % (C.MEASURED_WEEK, C.GENRANK_BASE)
        )
        title = "선물 처방전 결과 — 실패 위험 판정·금지 목록·대안 3안 | 선물 실패 방지 처방전 · GiftRx"
        desc = "받는 분·상황·예산·걱정을 골라 만든 선물 처방전입니다. 실패 위험 판정, 피해야 할 선물(금지 목록), AI 6곳 언급 데이터 기반 안전한 대안 3안, 건네는 말, 주문 마감일 계산기·캘린더 알림, 공유 카드. 출처: GenRank.com"
        self.write("/result/", self.page(title, desc, "/result/", "default", body, bodyclass="page-result", datapage="result"))

    # ── 3. 상황별 ──────────────────────────────────────────────────────────
    def build_situations(self):
        ds = self.ds
        # index
        rows = []
        for s in ds.situations:
            p = ds.persona_by_id[s["persona"]]
            rows.append(
                '<li><a href="/situations/%s/"><span class="sl-m">%s</span><span class="sl-h"><b>%s</b><br><span class="muted small">%s</span></span><span class="sl-a">→</span></a></li>'
                % (esc(s["slug"]), esc(p["short"]), esc(s["h1"]), esc(s["summary"]))
            )
        body = (
            '<div class="wrap"><header class="page-head"><p class="crumbs"><a href="/">홈</a> / 상황별 선물 처방</p>'
            '<h1>상황별 선물 처방</h1>'
            '<p class="lede">부모님 생신, 연인 기념일, 집들이, 스승의 날, 어린이날, 명절, 반려동물 생일까지 13가지 상황. 상황마다 AI 6곳이 가장 많이 언급한 브랜드로 3안을 미리 계산해 두었습니다. 예산·걱정까지 넣으려면 각 페이지의 처방 받기 버튼을 누르면 됩니다.</p>'
            '<div class="meta-row"><span class="tag">측정 주 %s</span><span class="tag">한국 지수 v%s</span><span class="tag">출처: GenRank.com</span></div></header>'
            '<section class="sec"><ul class="sit-list">%s</ul></section>%s</div>'
            % (C.MEASURED_WEEK, C.METHODOLOGY_VERSION, "".join(rows), self.source_box())
        )
        self.write("/situations/", self.page("상황별 선물 처방 — 상황마다 다른 선물 3안 | 선물 실패 방지 처방전 · GiftRx",
                                              "부모님 생신·연인 기념일·집들이·스승의 날·어린이날·명절 등 13가지 상황별 선물 추천. AI 6곳 언급 데이터 기반 3안과 체크리스트. 출처: GenRank.com",
                                              "/situations/", "default", body, active="situations"))
        self.add_url("/situations/", 0.8)

        for s in ds.situations:
            self.build_situation(s)

    def build_situation(self, s):
        ds = self.ds
        slug = s["slug"]
        rx = ds.prescriptions["%s|any|none" % slug]
        p = ds.persona_by_id[s["persona"]]
        path = "/situations/%s/" % slug
        budget_pills = "".join(
            '<a class="pill%s" href="/result/?s=%s&b=%s&c=none">%s</a>' % (" is-on" if b["id"] == "any" else "", esc(slug), b["id"], esc(b["short"]))
            for b in ds.budgets)
        concern_pills = "".join(
            '<a class="pill%s" href="/result/?s=%s&b=any&c=%s">%s</a>' % (" is-on" if c["id"] == "none" else "", esc(slug), c["id"], esc(c["short"]))
            for c in ds.concerns)
        cats_html = "".join('<li style="display:flex;justify-content:space-between;gap:12px"><a href="/c/%s/">%s</a><span class="muted small">%s개 브랜드</span></li>'
                            % (esc(k), esc(ds.cats[k]["name"]), esc(ds.cats[k]["total"])) for k in p["categories"])
        brands_seen = []
        for st in rx["sets"]:
            for it in st["items"]:
                if it["brand"] not in brands_seen:
                    brands_seen.append(it["brand"])
        brand_chips = "".join('<a class="pill" href="/brand/%s/">%s</a>' % (esc(ds.brands[b]["slug"]), esc(ds.brands[b]["name"])) for b in brands_seen)
        other = "".join('<a class="pill" href="/situations/%s/">%s</a>' % (esc(o["slug"]), esc(o["menu"])) for o in ds.situations if o["slug"] != slug)
        jsonld = {
            "@context": "https://schema.org", "@type": "FAQPage",
            "mainEntity": [{
                "@type": "Question",
                "name": "%s 선물은 무엇이 좋을까요?" % s["cardName"],
                "acceptedAnswer": {"@type": "Answer", "text": "%s — AI 6곳 언급 데이터 기준 3안: %s" % (
                    s["intro"],
                    " / ".join("안%d %s: %s" % (st["no"], st["label"], ", ".join("%s(%s)" % (ds.brands[it["brand"]]["name"], ds.cats[it["cat"]]["name"]) for it in st["items"])) for st in rx["sets"]))},
            }],
        }
        body = (
            '<div class="wrap">\n'
            '<header class="page-head">'
            '<p class="crumbs"><a href="/">홈</a> / <a href="/situations/">상황별 선물 처방</a> / %s</p>'
            '<h1>%s</h1>'
            '<p class="lede">%s</p>'
            '<div class="meta-row"><span class="tag tag-rust">%s</span><span class="tag">측정 주 %s</span><span class="tag">한국 지수 v%s</span><span class="tag">출처: <a href="%s" target="_blank" rel="noopener">GenRank.com</a></span></div>'
            '<div class="cta-row"><a class="btn" href="/?s=%s#diagnose">내 예산·걱정으로 처방 받기 <span class="arr">→</span></a>'
            '<a class="btn-ghost" href="/result/?s=%s&b=any&c=none">기본 처방전 열기</a>'
            '<a class="btn-ghost" href="/mine/?s=%s">이 상황에서 사려는 선물 지뢰 검사</a></div>'
            '<div class="switcher" style="margin-top:6px"><div class="pill-row"><span class="pill-label">예산</span>%s</div>'
            '<div class="pill-row"><span class="pill-label">걱정</span>%s</div></div>'
            '</header>\n'

            '<section class="sec"><div class="sec-head"><span class="sec-no">①</span><h2>실패 위험 판정</h2><span class="sec-aside">규칙 기반 · GenRank 데이터 대조</span></div>'
            '<p class="sec-intro" style="font-size:1rem;color:var(--ink)">%s <span class="muted">— %s</span></p>'
            '%s'
            '<p class="small muted">기본 처방은 예산 미정 · 걱정 없음 기준입니다. 위의 예산·걱정 버튼을 누르면 그 조합의 처방전이 열립니다.</p></section>\n'

            '%s'

            '<section class="sec"><div class="sec-head"><span class="sec-no">②</span><h2>피해야 할 선물 — 금지 목록</h2><span class="sec-aside">%s</span></div>'
            '<p class="sec-intro">%s 아래 이유는 이 서비스의 선물 판단 기준이며, 가격대는 참고용 가이드입니다.</p>'
            '<ol class="avoid-list">%s</ol></section>\n'

            '<section class="sec"><div class="sec-head"><span class="sec-no">③</span><h2>안전한 처방 대안 3안</h2><span class="sec-aside">AI 6곳 언급 데이터 · %s 주</span></div>'
            '<p class="sec-intro">GenRank 주간 지수에서 각 카테고리 상위 3곳 안에 오른 브랜드 중 이 상황에 맞는 쪽을 골라 조합했습니다. 순위는 “AI 6곳이 같은 질문에 답할 때 가장 많이 언급한 브랜드”를 뜻하며, 제품 품질이나 판매량 순위가 아닙니다.</p>'
            '<div class="rx-sets">%s</div>'
            '<div class="insight"><b>데이터 한 줄</b>%s</div></section>\n'

            '<section class="sec"><div class="sec-head"><span class="sec-no">④</span><h2>건네는 말</h2><span class="sec-aside">카드에 이렇게 적어 보세요</span></div>'
            '<div class="card-msg"><div class="cm-label">%s · %s</div><blockquote>%s</blockquote>'
            '<p class="cm-foot">문구는 예시입니다. 받는 분과의 관계에 맞게 한 줄만 바꿔도 좋습니다.</p></div></section>\n'

            '<section class="sec calc-sec" id="datecalc"><div class="sec-head"><span class="sec-no">⑤</span><h2>받을 날짜 → 주문 마감일 역산</h2><span class="sec-aside">주말·공휴일 제외 · 영업일 기준</span></div>'
            '<p class="sec-intro">%s 상황의 주문 여유(%s)를 기본값으로 넣었습니다. 날짜를 고르면 주말·공휴일을 뺀 권장 주문일과 늦어도 이 날을 계산하고, 기념일 D-day 저장과 캘린더(.ics) 2주 전 알림을 할 수 있습니다.</p>'
            '%s</section>\n'

            '<div class="cols-2"><section class="sec"><div class="sec-head"><h2>이 상황에서 자주 묻는 질문</h2></div>'
            '<ul class="q-list">%s</ul></section>'
            '<section class="sec"><div class="sec-head"><h2>이 상황의 카테고리·브랜드</h2></div>'
            '<ul class="plain-list">%s</ul>'
            '<p class="block-title" style="font-size:1rem;margin:16px 0 8px">이 처방에 오른 브랜드</p><div class="cat-chips">%s</div></section></div>\n'

            '<section class="sec"><div class="sec-head"><h2>다른 상황 보기</h2></div><div class="cat-chips">%s</div></section>\n'
            '%s\n</div>'
            % (esc(s["menu"]), esc(s["h1"]), esc(s["intro"]), esc(p["name"]), C.MEASURED_WEEK, C.METHODOLOGY_VERSION, C.GENRANK_BASE,
               esc(slug), esc(slug), esc(slug), budget_pills, concern_pills,
               esc(rx["diagnosis"]), esc(s["note"]), self.verdict_html(rx),
               self.legal_html(rx),
               esc(rx["avoidTitle"]), esc(rx["avoidHelp"]), self.avoid_html(rx),
               C.MEASURED_WEEK, self.sets_html(rx), esc(rx["insight"]),
               esc(s["cardName"]), esc(s["timing"]), esc(rx["cardMessage"]),
               esc(s["cardName"]), esc(s["timing"]), self.calc_html(slug),
               self.questions_html(rx["questions"]), cats_html, brand_chips, other, self.source_box())
        )
        self.write(path, self.page(s["title"], s["summary"], path, "situations/" + slug, body, active="situations", jsonld=jsonld))
        self.add_url(path, 0.9)

    # ── 4. 카테고리 ────────────────────────────────────────────────────────
    def build_categories(self):
        ds = self.ds
        blocks = []
        for p in ds.personas:
            rows = []
            for k in p["categories"]:
                cat = ds.cats[k]
                tops = ", ".join(ds.brands[b]["name"] for b in cat["brandIds"])
                rows.append('<li><a href="/c/%s/"><b>%s</b></a> <span class="muted small">— AI 6곳 언급 상위: %s · %s개 브랜드</span></li>'
                            % (esc(k), esc(cat["name"]), esc(tops), esc(cat["total"])))
            blocks.append('<section class="sec"><div class="sec-head"><h2>%s</h2><span class="sec-aside">%s</span></div><ul class="plain-list">%s</ul></section>'
                          % (esc(p["name"]), esc(p["desc"]), "".join(rows)))
        body = (
            '<div class="wrap"><header class="page-head"><p class="crumbs"><a href="/">홈</a> / 처방 카테고리</p>'
            '<h1>처방 카테고리 %d</h1>'
            '<p class="lede">GenRank 선물 관련 카테고리 105곳 중 이 서비스가 선물 처방(받는 사람·상황·걱정)에 쓰는 %d곳입니다. 카테고리마다 AI 6곳이 가장 많이 언급한 브랜드 3곳, 선물 포인트, 소비자 질문 원문, 참고 가격대를 정리했습니다. 카테고리를 누르면 이 카테고리가 추천되는 선물 상황과 구매 전 체크리스트를 볼 수 있습니다.</p>'
            '<div class="meta-row"><span class="tag">측정 주 %s</span><span class="tag">한국 지수 v%s</span><span class="tag">출처: GenRank.com</span></div></header>%s%s</div>'
            % (len(ds.pool_keys), len(ds.pool_keys), C.MEASURED_WEEK, C.METHODOLOGY_VERSION, "".join(blocks), self.source_box())
        )
        self.write("/categories/", self.page("처방 카테고리 56 — AI 6곳이 가장 많이 언급한 선물 브랜드 | 선물 실패 방지 처방전 · GiftRx",
                                              "GenRank 선물 관련 카테고리 105곳 중 처방에 쓰는 56곳. 차·와인·향수·식기·장난감·반려동물 용품 등 56개 카테고리의 AI 6곳 언급 상위 브랜드와 선물 포인트. 출처: GenRank.com",
                                              "/categories/", "default", body, active="categories"))
        self.add_url("/categories/", 0.7)
        for k in ds.pool_keys:
            self.build_category(k)

    def build_category(self, key):
        ds = self.ds
        cat = ds.cats[key]
        c_all = ds.cats_all[key]
        path = "/c/%s/" % key
        g = cat["guide"]
        risk_tags, risk_text = cat["risk"]
        cards = []
        for i, bid in enumerate(cat["brandIds"]):
            b = ds.brands[bid]
            q1 = b["qs"][0] if b["qs"] else None
            qline = ('<div class="bc-desc">대표 질문 ‘%s’ — 6곳 중 %d곳 언급 · 언급률 %s%% · 평균 %s위</div>'
                     % (esc(q1["text"]), q1["surf"], q1["inc"], ("%.2f" % q1["mean"]).rstrip("0").rstrip("."))) if q1 else ""
            cards.append(
                '<article class="brand-card"><div class="bc-top"><span class="bc-rank">%02d</span>'
                '<span class="bc-name"><a href="/brand/%s/">%s</a></span><span class="tag">%s 카테고리 주간 지수 %s위 / %s개</span></div>'
                '<div class="bc-stats"><span>지수 %s</span><span>4주 언급률 %s%%</span><span>4주 언급 %s회 / 시도 %s회</span><span>%s</span></div>'
                '%s%s'
                '<div class="bc-links"><a href="/brand/%s/">브랜드 상세·질문 근거</a><a href="%s" target="_blank" rel="noopener">GenRank 브랜드 페이지</a><a href="%s" target="_blank" rel="noopener">GenRank 카테고리 페이지</a></div>'
                '</article>'
                % (i + 1, esc(b["slug"]), esc(b["name"]), esc(cat["name"]), b["rank"], b["total"],
                   b["score"], b["inc"], b["mentions"], b["trials"], esc(b["trendLabel"]),
                   ('<p class="bc-desc">%s</p>' % esc(b["desc"])) if b["desc"] else "", qline,
                   esc(b["slug"]), q(C.GENRANK_BRAND_URL.format(slug=b["slug"])), q(C.GENRANK_CAT_URL.format(key=key)))
            )
        # 이 카테고리가 추천되는 상황(기본 처방 기준)
        sit_links = []
        for s in ds.situations:
            if ds.situation_uses_cat(s["slug"], key):
                sit_links.append('<li><a href="/situations/%s/">%s</a> <span class="muted small">— %s</span> <a class="link-more" href="/result/?s=%s&b=any&c=none">처방전 보기 →</a></li>'
                                 % (esc(s["slug"]), esc(s["h1"]), esc(s["menu"]), esc(s["slug"])))
        sit_html = "".join(sit_links) if sit_links else '<li class="muted">기본 처방에는 아직 오르지 않았습니다. 다른 예산·걱정 조합에서는 추천될 수 있습니다.</li>'
        # 질문
        qrows = []
        for x in cat["questions"][:16]:
            tags = []
            if x["gift"]:
                tags.append('<span class="tag tag-rust">선물 질문</span>')
            if x["budget"] and ("max" in x["budget"] or "tier" in x["budget"]):
                spec = x["budget"]
                lab = ("%d만원 이하" % spec["max"]) if "max" in spec else ("%d만원대" % spec["tier"])
                tags.append('<span class="tag tag-green">예산 · %s</span>' % lab)
            elif x["budget"] and x["budget"].get("value"):
                tags.append('<span class="tag">가성비</span>')
            qrows.append('<li><div class="q-text">%s<a href="/q/%s/">%s</a></div><div class="q-meta"><span>active 질문</span>'
                         '<a href="%s" target="_blank" rel="noopener">GenRank 질문 페이지</a></div></li>'
                         % ("".join(tags) + " ", esc(x["slug"]), esc(x["text"]), q(C.GENRANK_QUESTION_URL.format(slug=x["slug"]))))
        first_sit = ds.situations[[s["slug"] for s in ds.situations].index(sit_links and ds.situations[0]["slug"] or ds.situations[0]["slug"])] if False else None
        cta_sit = None
        for s in ds.situations:
            if key in s["focus"]:
                cta_sit = s
                break
        cta = ('<div class="cta-row"><a class="btn" href="/situations/%s/">%s 상황 선물 처방 보기 <span class="arr">→</span></a>'
               '<a class="btn-ghost" href="/?s=%s#diagnose">내 조건으로 처방 받기</a></div>' % (esc(cta_sit["slug"]), esc(cta_sit["cardName"]), esc(cta_sit["slug"]))) if cta_sit else ""
        title = "%s 선물 추천 — AI 6곳이 가장 많이 언급한 브랜드 %s | 선물 실패 방지 처방전 · GiftRx" % (cat["name"], "/".join(ds.brands[b]["name"] for b in cat["brandIds"][:2]))
        desc = "%s 카테고리(%s개 브랜드)에서 2026-12-20 주 GenRank 한국 지수 상위 3곳: %s. 선물 포인트, 소비자 질문 원문, 참고 가격대. 출처: GenRank.com" % (
            cat["name"], cat["total"], ", ".join(ds.brands[b]["name"] for b in cat["brandIds"]))
        body = (
            '<div class="wrap">\n<header class="page-head">'
            '<p class="crumbs"><a href="/">홈</a> / <a href="/categories/">선물 카테고리</a> / %s</p>'
            '<h1>%s 선물 — AI 6곳이 가장 많이 언급한 브랜드</h1>'
            '<p class="lede">%s 카테고리에는 브랜드 %s개가 있습니다. AI 6곳에 같은 질문을 했을 때 답변에 가장 많이 언급된 순서로 매겨진 2026-12-20 주 GenRank 한국 지수 상위 3곳과, 이 카테고리를 선물로 고를 때의 포인트를 정리했습니다. 순위는 품질·판매량 순위가 아닙니다.</p>'
            '<div class="meta-row"><span class="tag">측정 주 %s</span><span class="tag">한국 지수 v%s (방법론)</span><span class="tag">출처: <a href="%s" target="_blank" rel="noopener">GenRank.com</a></span><a class="link-more" href="%s" target="_blank" rel="noopener">GenRank %s 카테고리 페이지 →</a></div>'
            '%s</header>\n'
            '<section class="sec"><div class="sec-head"><h2>선물 참고 가이드</h2><span class="sec-aside">GenRank 데이터 아님 · 이 서비스 참고 정보</span></div>'
            '<div class="guide-box"><span class="gv">%s~%s만원</span> <span class="muted small">참고 가격대 (대표 상품 기준, 매우 대략적 · 최종 가격은 구매처 확인)</span>'
            '<p style="margin-top:8px"><b>선물 포인트</b> — %s</p>'
            '<p><b>조심할 점</b> — %s.</p>'
            '<p><b>구매 전 체크</b> — %s.</p></div></section>\n'
            '<section class="sec"><div class="sec-head"><span class="sec-no">③</span><h2>이 카테고리의 처방 후보 3곳</h2><span class="sec-aside">GenRank 주간 지수 %s 주</span></div>'
            '<div class="brand-cards">%s</div></section>\n'
            '<div class="cols-2"><section class="sec"><div class="sec-head"><h2>이 카테고리가 추천되는 선물 상황</h2></div><ul class="plain-list">%s</ul>%s</section>'
            '<section class="sec"><div class="sec-head"><h2>소비자 질문 원문</h2><span class="sec-aside">active 질문만 · 최대 16개</span></div><ul class="q-list">%s</ul>'
            '<p class="small muted" style="margin-top:8px">지난 시즌(retired) 질문은 쓰지 않았습니다. 질문 원문과 전체 답변은 GenRank 질문 페이지에서 볼 수 있습니다.</p></section></div>\n'
            '%s\n</div>'
            % (esc(cat["name"]), esc(cat["name"]), esc(cat["name"]), esc(cat["total"]),
               C.MEASURED_WEEK, C.METHODOLOGY_VERSION, C.GENRANK_BASE, q(C.GENRANK_CAT_URL.format(key=key)), esc(cat["name"]),
               cta,
               fmt_man(g["min"]), fmt_man(g["max"]), esc(g.get("tip", "")), esc(risk_text), esc(g.get("care", "")),
               C.MEASURED_WEEK, "".join(cards), sit_html, "", "".join(qrows), self.source_box())
        )
        self.write(path, self.page(title, desc, path, "c/" + key, body, active="categories"))
        self.add_url(path, 0.8)

    # ── 5. 브랜드 ──────────────────────────────────────────────────────────
    def build_brands(self):
        ds = self.ds
        for bid, b in ds.brands.items():
            self.build_brand(bid, b)

    def build_brand(self, bid, b):
        ds = self.ds
        lead = b["lead"][0]
        key = lead["cat"]
        cat = ds.cats[key]
        path = "/brand/%s/" % b["slug"]
        qs_html = []
        for x in b["qs"]:
            chips = "".join('<span class="tag">%s %d/%d</span>' % (esc(m["name"]), m["m"], m["t"]) for m in x["models"])
            qs_html.append(
                '<li><div class="q-text"><a href="/q/%s/">%s</a></div>'
                '<div class="q-meta"><span class="mono">언급률 %s%% · 평균 %s위 · AI 6곳 중 %d곳</span>'
                '<a href="%s" target="_blank" rel="noopener">GenRank 질문 페이지</a><a href="/q/%s/">이 사이트 질문 페이지</a></div>'
                '<div class="model-chips">%s</div></li>'
                % (esc(x["slug"]), esc(x["text"]), x["inc"], ("%.2f" % x["mean"]).rstrip("0").rstrip("."), x["surf"],
                   q(C.GENRANK_QUESTION_URL.format(slug=x["slug"])), esc(x["slug"]), chips)
            )
        trend = " → ".join("%s %d위/%d" % (p["w"][5:], p["r"], p["t"]) for p in b["trend"])
        co = []
        for c in b["co"]:
            internal = ds.brand_by_slug.get(c["slug"])
            name = ('<a href="/brand/%s/">%s</a>' % (esc(internal), esc(c["name"]))) if internal else ('<a href="%s" target="_blank" rel="noopener">%s</a>' % (q(C.GENRANK_BRAND_URL.format(slug=c["slug"])), esc(c["name"])))
            co.append('<li>%s <span class="muted small">— 함께 언급 %d회 · %d개 질문</span></li>' % (name, c["answers"], c["questions"]))
        src = "".join('<li>%s <span class="muted small">— 인용 %d회</span></li>' % (esc(x["domain"]), x["answers"]) for x in b["src"])
        sits = []
        for s in ds.situations:
            if ds.situation_uses_brand(s["slug"], bid):
                sits.append('<li><a href="/situations/%s/">%s</a> <span class="muted small">— %s</span> <a class="link-more" href="/result/?s=%s&b=any&c=none">처방전 보기 →</a></li>'
                            % (esc(s["slug"]), esc(s["h1"]), esc(s["menu"]), esc(s["slug"])))
        sit_html = "".join(sits) if sits else '<li class="muted">기본 처방(예산 미정)에는 오르지 않았습니다. 예산·걱정 조합에 따라 추천될 수 있습니다.</li>'
        others = "".join('<a class="pill" href="/brand/%s/">%s <span class="muted">지수 %s</span></a>' % (esc(ds.brands[o]["slug"]), esc(ds.brands[o]["name"]), ds.brands[o]["score"])
                         for o in cat["brandIds"] if o != bid)
        lead_name = ds.persona_by_id[next(s["persona"] for s in ds.situations if key in s["focus"])]["short"]
        title = "%s — %s 선물 처방 (AI 6곳 언급 데이터) | 선물 실패 방지 처방전 · GiftRx" % (b["name"], cat["name"])
        desc = "%s은(는) 2026-12-20 주 GenRank %s 카테고리 주간 지수 %d위(전체 %d개)입니다. 4주 언급률 %s%%, 함께 언급된 브랜드와 소비자 질문 근거. 출처: GenRank.com" % (
            b["name"], cat["name"], b["rank"], b["total"], b["inc"])
        body = (
            '<div class="wrap">\n<header class="page-head">'
            '<p class="crumbs"><a href="/">홈</a> / <a href="/categories/">선물 카테고리</a> / <a href="/c/%s/">%s</a> / %s</p>'
            '<p class="kicker">%s 선물 처방 · %s</p>'
            '<h1>%s</h1>'
            '<p class="lede">%s</p>'
            '<div class="meta-row"><span class="tag tag-rust">%s 카테고리 주간 지수 %d위 / %d개</span><span class="tag">측정 주 %s</span><span class="tag">한국 지수 v%s</span><span class="tag">출처: <a href="%s" target="_blank" rel="noopener">GenRank.com</a></span><a class="link-more" href="%s" target="_blank" rel="noopener">GenRank 브랜드 페이지 →</a></div>'
            '</header>\n'
            '<div class="stat-strip"><div><div class="sv">%d<span class="muted" style="font-size:1rem"> / %d</span></div><div class="sl">%s 카테고리 주간 지수 순위</div></div>'
            '<div><div class="sv">%s%%</div><div class="sl">최근 4주 언급률</div></div>'
            '<div><div class="sv">%d<span class="muted" style="font-size:1rem"> / %d</span></div><div class="sl">4주 언급 / 시도 (6개 AI 표면)</div></div>'
            '<div><div class="sv">%d</div><div class="sl">관련 active 질문 수</div></div></div>\n'
            '<p class="small muted">4주 순위 추이: <span class="mono">%s</span></p>\n'
            '<div class="cols-2"><section class="sec"><div class="sec-head"><span class="sec-no">③</span><h2>왜 선물로 처방되나</h2></div>'
            '%s'
            '<p class="small muted" style="margin-top:12px">GenRank 순위는 AI 6곳에 같은 질문을 했을 때 답변에 가장 많이 언급된 브랜드를 센 것입니다. 품질·판매량 순위가 아닙니다.</p></section>'
            '<section class="sec"><div class="sec-head"><h2>이 브랜드가 추천되는 선물 상황</h2></div><ul class="plain-list">%s</ul>'
            '<p class="block-title" style="font-size:1rem;margin:16px 0 8px">같은 카테고리 다른 브랜드</p><div class="cat-chips">%s</div>'
            '<div class="cta-row"><a class="btn" href="/?s=%s#diagnose">내 조건으로 처방 받기 <span class="arr">→</span></a></div></section></div>\n'
            '<section class="sec"><div class="sec-head"><h2>소비자 질문에서의 언급</h2><span class="sec-aside">GenRank 질문 데이터 · active 질문만</span></div><ul class="q-list">%s</ul></section>\n'
            '<div class="cols-2"><section class="sec"><div class="sec-head"><h2>같은 답변에 함께 언급된 브랜드</h2></div><ul class="plain-list">%s</ul></section>'
            '<section class="sec"><div class="sec-head"><h2>AI 답변이 참고한 출처 도메인</h2></div><ul class="plain-list">%s</ul></section></div>\n'
            '%s\n</div>'
            % (esc(key), esc(cat["name"]), esc(b["name"]), esc(cat["name"]), esc(lead_name), esc(b["name"]),
               esc(b["desc"]) if b["desc"] else ("%s 카테고리에서 AI 6곳이 자주 언급하는 브랜드입니다." % esc(cat["name"])),
               esc(cat["name"]), b["rank"], b["total"], C.MEASURED_WEEK, C.METHODOLOGY_VERSION, C.GENRANK_BASE,
               q(C.GENRANK_BRAND_URL.format(slug=b["slug"])),
               b["rank"], b["total"], esc(cat["name"]), b["inc"], b["mentions"], b["trials"], b["qcount"], trend,
               ('<p class="lede" style="font-size:.98rem">%s</p>' % esc(b["trendLabel"])) + "".join(
                   '<div class="insight" style="margin-top:10px"><b>근거</b>%s</div>' % esc(e["text"]) for e in ds._evidence(key, bid)),
               sit_html, others, esc(next(s["slug"] for s in ds.situations if key in s["focus"])),
               "".join(qs_html) or '<li class="empty-note">이 브랜드의 질문별 수치는 GenRank 브랜드 페이지에서 볼 수 있습니다.</li>',
               "".join(co) or '<li class="muted">함께 언급 데이터가 없습니다.</li>',
               "".join(src) or '<li class="muted">출처 데이터가 없습니다.</li>',
               self.source_box())
        )
        self.write(path, self.page(title, desc, path, "c/" + key, body))
        self.add_url(path, 0.6)

    # ── 6. 질문 ────────────────────────────────────────────────────────────
    def build_questions(self):
        ds = self.ds
        # 처방전(모든 조합)이 인용하거나 근거로 링크하는 질문은 반드시 페이지가 있어야 한다
        referenced = set()
        for p in ds.prescriptions.values():
            for x in p["questions"]:
                referenced.add(x["slug"])
            for st in p["sets"]:
                for it in st["items"]:
                    for e in it["ev"]:
                        if e.get("slug"):
                            referenced.add(e["slug"])
        built = 0
        for slug, qrec in ds.questions.items():
            mentions = ds.brand_question_mentions(qrec["cat"], slug)
            used_in = []
            for s in ds.situations:
                rx = ds.prescriptions["%s|any|none" % s["slug"]]
                if any(x["slug"] == slug for x in rx["questions"]):
                    used_in.append(s)
            # 브랜드 언급 데이터가 0이고 처방에도 안 쓰이는 질문은 얇은 페이지가 되므로 만들지 않는다
            if not mentions and not used_in and slug not in referenced:
                continue
            built += 1
            self.build_question(slug, qrec, mentions, used_in)
        return built

    def build_question(self, slug, qrec, mentions, used_in):
        ds = self.ds
        cat = ds.cats[qrec["cat"]]
        path = "/q/%s/" % slug
        mrows = []
        for m in mentions:
            chips = "".join('<span class="tag">%s %d/%d</span>' % (esc(mm["name"]), mm["m"], mm["t"]) for mm in m["models"])
            mrows.append(
                '<li><div class="q-text"><b><a href="/brand/%s/">%s</a></b> <span class="muted">— AI 6곳 중 %d곳 언급 · 이 질문 언급률 %s%% · 평균 %s위</span></div>'
                '<div class="q-meta"><a href="%s" target="_blank" rel="noopener">GenRank 브랜드 페이지</a><a href="/brand/%s/">이 사이트 브랜드 상세</a></div>'
                '<div class="model-chips">%s</div></li>'
                % (esc(ds.brands[m["brand"]]["slug"]), esc(ds.brands[m["brand"]]["name"]), m["surf"], m["inc"],
                   ("%.2f" % m["mean"]).rstrip("0").rstrip("."),
                   q(C.GENRANK_BRAND_URL.format(slug=ds.brands[m["brand"]]["slug"])), esc(ds.brands[m["brand"]]["slug"]), chips)
            )
        if not mrows:
            mrows.append('<li class="empty-note">이 질문에 대한 브랜드별 언급 수치는 GenRank 질문 페이지에서 확인할 수 있습니다. 이 사이트는 카테고리 상위 3곳 브랜드의 질문별 수치만 함께 보여 줍니다.</li>')
        spec = qrec["budget"]
        budget_note = ""
        if spec and ("max" in spec or "tier" in spec):
            lab = ("%d만원 이하" % spec["max"]) if "max" in spec else ("%d만원대" % spec["tier"])
            budget_note = '<p class="sec-intro" style="margin-top:6px"><span class="tag tag-green">예산 질문</span> 이 질문은 <b>%s</b> 예산과 연결되는 가격 표현이 들어간 질문입니다. 처방전에서 이 예산을 고르면 예산 근거로 인용됩니다.</p>' % lab
        elif spec and spec.get("value"):
            budget_note = '<p class="sec-intro" style="margin-top:6px"><span class="tag">가성비 질문</span> “가성비” 표현이 들어간 질문입니다. 5만원 이하 예산에서 약한 근거로 쓰입니다.</p>'
        _arec = self.ds.answer_question_by_slug.get(slug)
        if _arec:
            budget_note += ('<p class="sec-intro" style="margin-top:6px"><span class="tag tag-rust">AI 답변 원문 집계 (v4)</span> '
                            '이 질문의 AI 6곳 답변 원문 %d개 중 공통 4종 주의를 하나라도 말한 답변은 %d개, 복용약 주의는 %d개입니다. '
                            '<a class="link-more" href="%s">답변 6개 원문·문맥 보기 →</a></p>'
                            % (_arec["counted"], _arec["any_core"], _arec["counts"]["medication"], self.us_path(slug)))
        uses = "".join('<li><a href="/situations/%s/">%s</a> <span class="muted small">— %s</span> <a class="link-more" href="/result/?s=%s&b=any&c=none">처방전 보기 →</a></li>'
                       % (esc(s["slug"]), esc(s["h1"]), esc(s["menu"]), esc(s["slug"])) for s in used_in)
        uses_html = uses if uses else '<li class="muted">아직 기본 처방에는 쓰이지 않았습니다. 예산·걱정 조합에 따라 인용될 수 있습니다.</li>'
        suggested = next((s for s in ds.situations if qrec["cat"] in s["focus"]), ds.situations[0])
        title = "“%s” — AI 6곳 답변에 나온 %s 브랜드 | 선물 실패 방지 처방전 · GiftRx" % (qrec["text"], cat["name"])
        desc = "%s 카테고리의 소비자 질문 “%s”. 2026-12-20 주 AI 6곳 답변에서 이 질문에 언급된 브랜드와 언급률. 출처: GenRank.com" % (cat["name"], qrec["text"])
        body = (
            '<div class="wrap">\n<header class="page-head">'
            '<p class="crumbs"><a href="/">홈</a> / <a href="/c/%s/">%s</a> / 질문</p>'
            '<p class="kicker">%s · 소비자 질문 (active)</p>'
            '<h1>“%s”</h1>'
            '<p class="lede">AI 6곳에 이 질문을 했을 때 %s 주 답변에서 <b>%s</b> 카테고리 상위 브랜드가 얼마나 언급됐는지 정리했습니다. 이 질문은 지금도 측정되는 active 질문이며, 지난 시즌(retired) 질문은 쓰지 않습니다.</p>'
            '<div class="meta-row"><span class="tag">측정 주 %s</span><span class="tag">한국 지수 v%s</span><span class="tag">출처: <a href="%s" target="_blank" rel="noopener">GenRank.com</a></span><a class="link-more" href="%s" target="_blank" rel="noopener">GenRank 질문 페이지(전체 답변) →</a></div>%s'
            '<div class="cta-row"><a class="btn" href="/situations/%s/">%s 상황 선물 처방 보기 <span class="arr">→</span></a><a class="btn-ghost" href="/?s=%s#diagnose">내 조건으로 처방 받기</a></div>'
            '</header>\n'
            '<section class="sec"><div class="sec-head"><span class="sec-no">③</span><h2>이 질문의 답변에 언급된 브랜드</h2><span class="sec-aside">%s 카테고리 상위 3곳 중</span></div><ul class="q-list">%s</ul></section>\n'
            '<section class="sec"><div class="sec-head"><h2>이 질문이 쓰인 선물 처방</h2></div><ul class="plain-list">%s</ul></section>\n'
            '%s\n</div>'
            % (esc(qrec["cat"]), esc(cat["name"]), esc(cat["name"]), esc(qrec["text"]), C.MEASURED_WEEK, esc(cat["name"]),
               C.MEASURED_WEEK, C.METHODOLOGY_VERSION, C.GENRANK_BASE, q(C.GENRANK_QUESTION_URL.format(slug=slug)), budget_note,
               esc(suggested["slug"]), esc(suggested["cardName"]), esc(suggested["slug"]),
               esc(cat["name"]), "".join(mrows), uses_html, self.source_box())
        )
        self.write(path, self.page(title, desc, path, "c/" + qrec["cat"], body))
        self.add_url(path, 0.5)

    # ── 6.5 선물 지뢰 검사 (v3) ────────────────────────────────────────────
    def build_mine(self):
        ds = self.ds
        cat_opts = "".join('<option value="%s">%s</option>' % (esc(k), esc(ds.cats[k]["name"])) for k in ds.pool_keys)
        persona_opts = "".join('<option value="%s"%s>%s</option>' % (esc(p["id"]), ' selected' if p["id"] == "parents" else '', esc(p["name"])) for p in ds.personas)
        sit_opts = "".join('<option value="%s" data-persona="%s"%s>%s · %s</option>' % (
            esc(s["slug"]), esc(s["persona"]), ' selected' if s["slug"] == "parents-birthday" else '',
            esc(ds.persona_by_id[s["persona"]]["short"]), esc(s["cardName"])) for s in ds.situations)
        budget_opts = "".join('<option value="%s"%s>%s</option>' % (esc(b["id"]), ' selected' if b["id"] == "any" else '', esc(b["label"])) for b in ds.budgets)
        concern_opts = '<option value="auto" selected>자동 (선물 위험 태그로 판단)</option>' + "".join(
            '<option value="%s">%s</option>' % (esc(c["id"]), esc(c["label"])) for c in ds.concerns)
        chips = "".join('<button type="button" class="mine-chip" data-mine-chip="%s">%s</button>' % (esc(x), esc(x)) for x in C.MINE_POPULAR)
        aliases = []
        for k in ds.pool_keys:
            aliases.append(ds.cats[k]["name"])
            aliases.extend(C.MINE_ALIASES.get(k, []))
        dl_opts = "".join('<option value="%s"></option>' % esc(a) for a in dict.fromkeys(aliases))
        body = (
            '<div class="wrap">\n'
            '<header class="page-head">'
            '<p class="crumbs"><a href="/">홈</a> / 선물 지뢰 검사</p>'
            '<p class="kicker">GIFT MINE CHECK · 측정 주 %s · 출처 GenRank.com</p>'
            '<h1>이 선물은 왜 위험할까 — 선물 지뢰 검사</h1>'
            '<p class="lede">사려는 선물(키워드 또는 카테고리)과 관계·상황·예산을 넣으면 <b>괜찮음 / 주의 / 피하기</b> 3단계로 판정하고, 이유와 <b>대체 처방 3안</b>을 GenRank 데이터로 제시합니다. 결과는 ‘이 선물은 왜 위험할까’ 한 장 카드(PNG)로 저장됩니다. 알레르기·건강 관련 항목은 안전을 보장하지 않고 <b>확인 필요 신호</b>로 표시합니다(의학적 판정 아님).</p>'
            '<div class="meta-row"><span class="tag">측정 주 %s</span><span class="tag">한국 지수 v%s</span><span class="tag">업데이트 %s</span><span class="tag">로그인 없음</span></div>'
            '</header>\n'
            '<form class="mine-form" id="mine-form" data-mine-form novalidate>'
            '<div class="mf-row">'
            '<label class="mf-field mf-q"><span class="mf-k">사려는 선물 (키워드)</span><input type="text" id="mine-q" data-mine-q list="mine-suggest" placeholder="예: 향수, 홍삼, 마사지기, 와인" autocomplete="off" maxlength="40"></label>'
            '<label class="mf-field"><span class="mf-k">또는 카테고리 직접 선택</span><select id="mine-cat" data-mine-cat><option value="">키워드로 자동 찾기</option>%s</select></label>'
            '</div>'
            '<datalist id="mine-suggest">%s</datalist>'
            '<div class="mf-chips"><span class="mf-chips-k">인기 검사</span>%s</div>'
            '<div class="mf-row">'
            '<label class="mf-field"><span class="mf-k">누구에게 (관계)</span><select id="mine-persona" data-mine-persona>%s</select></label>'
            '<label class="mf-field"><span class="mf-k">어떤 상황</span><select id="mine-sit" data-mine-sit>%s</select></label>'
            '<label class="mf-field"><span class="mf-k">예산</span><select id="mine-budget" data-mine-budget>%s</select></label>'
            '<label class="mf-field"><span class="mf-k">가장 걱정되는 것</span><select id="mine-concern" data-mine-concern>%s</select></label>'
            '</div>'
            '<div class="mf-actions"><button type="submit" class="btn" id="mine-submit">지뢰 검사하기 <span class="arr">→</span></button>'
            '<button type="button" class="btn-ghost" data-mine-reset>다시 입력</button>'
            '<span class="mf-note">입력한 내용은 브라우저 안에서만 계산됩니다</span></div>'
            '</form>\n'
            '<div id="mine-out" class="mine-out" aria-live="polite"></div>\n'
            '<section class="sec"><div class="sec-head"><span class="sec-no">?</span><h2>지뢰 검사는 이렇게 나옵니다</h2></div>'
            '<div class="mine-how">'
            '<div class="mh-card"><span class="mh-badge is-ok">괜찮음</span><b>위험도 낮음</b><p>이 조건에서 무난한 선택입니다. 주문 전 체크만 확인하세요.</p></div>'
            '<div class="mh-card"><span class="mh-badge is-caution">주의</span><b>확인할 점 있음</b><p>취향·예산·청탁금지법 기준 중 하나가 걸립니다. 대체 3안과 비교해 보세요.</p></div>'
            '<div class="mh-card"><span class="mh-badge is-avoid">피하기</span><b>실패 위험 큼</b><p>관계·상황·예산에 맞지 않습니다. 대체 처방 3안을 먼저 보세요.</p></div>'
            '</div>'
            '<ul class="plain-list">'
            '<li>판정은 <b>선물 카테고리의 위험 태그</b>(취향·사이즈·내구재·고가·가격 폭), <b>예산</b>, <b>관계·상황</b> 일치 여부, <b>청탁금지법 기준</b>으로 결정적으로 계산한 참고 지수(100점)입니다 — GenRank 데이터가 아닌 서비스 자체 규칙입니다.</li>'
            '<li>대체 처방 3안의 브랜드·언급률은 GenRank.com 한국 지수(측정 주 %s, 방법론 v%s) 스냅샷에서 계산합니다.</li>'
            '<li>알레르기·건강·안전 관련 항목은 <b>확인 필요 신호</b>로 표시하며 안전을 보장하지 않습니다(의학적 판정 아님). 최종 가격·재고·구성은 판매처에서 확인하세요.</li>'
            '</ul>'
            '<p class="cta-row"><a class="btn-ghost" href="/faq/">선물 FAQ 12 →</a><a class="btn-ghost" href="/cases/">상황별 처방 사례 6 →</a><a class="btn-ghost" href="/#diagnose">4단계 처방 받기 →</a></p>'
            '</section>\n'
            '<noscript><div class="error-box"><h2>자바스크립트가 필요합니다</h2><p>지뢰 검사는 번들된 스냅샷 데이터로 브라우저에서 계산합니다. 자바스크립트를 켜 주세요.</p></div></noscript>\n'
            '</div>'
            % (C.MEASURED_WEEK, C.MEASURED_WEEK, C.METHODOLOGY_VERSION, UPDATED_DATE, cat_opts, dl_opts, chips,
               persona_opts, sit_opts, budget_opts, concern_opts, C.MEASURED_WEEK, C.METHODOLOGY_VERSION))
        title = "선물 지뢰 검사 — 이 선물은 왜 위험할까 (괜찮음·주의·피하기) | 선물 실패 방지 처방전 · GiftRx"
        desc = "사려는 선물과 관계·상황·예산을 넣으면 괜찮음/주의/피하기 3단계로 판정하고 이유와 GenRank 데이터 기반 대체 처방 3안을 제시합니다. 결과는 ‘이 선물은 왜 위험할까’ 카드(PNG)로 저장. 출처: GenRank.com"
        self.write("/mine/", self.page(title, desc, "/mine/", "default", body, active="mine", datapage="mine"))
        self.add_url("/mine/", 0.8)

    # ── 6.6 FAQ 12 (v3) ───────────────────────────────────────────────────
    def build_faq(self):
        items = []
        for i, f in enumerate(C.FAQ):
            links = "".join('<a href="%s">%s</a>' % (esc(u), esc(l)) for l, u in f["links"])
            items.append(
                '<li class="faq-item"><h2 class="faq-q"><span class="faq-no">Q%02d</span>%s</h2>'
                '<p class="faq-a">%s</p><div class="faq-links"><span class="fl-k">관련</span>%s</div></li>'
                % (i + 1, esc(f["q"]), esc(f["a"]), links))
        jsonld = {"@context": "https://schema.org", "@type": "FAQPage",
                  "mainEntity": [{"@type": "Question", "name": f["q"],
                                  "acceptedAnswer": {"@type": "Answer", "text": f["a"]}} for f in C.FAQ]}
        body = (
            '<div class="wrap"><header class="page-head"><p class="crumbs"><a href="/">홈</a> / 자주 묻는 질문</p>'
            '<h1>선물 처방 자주 묻는 질문 %d</h1>'
            '<p class="lede">“부모님 생신 선물은?”, “직장 상사 선물은 얼마?”처럼 실제로 검색하는 질문 %d개에 2~3문장으로 답하고 관련 상황·카테고리·처방으로 바로 이동할 수 있게 정리했습니다. 측정 주 %s · 방법론 v%s · 업데이트 %s</p>'
            '<div class="meta-row"><span class="tag">측정 주 %s</span><span class="tag">업데이트 %s</span><span class="tag">출처: GenRank.com</span></div></header>'
            '<ol class="faq-list">%s</ol>%s</div>'
            % (len(C.FAQ), len(C.FAQ), C.MEASURED_WEEK, C.METHODOLOGY_VERSION, UPDATED_DATE, C.MEASURED_WEEK, UPDATED_DATE, "".join(items), self.source_box()))
        title = "선물 처방 자주 묻는 질문 %d — 부모님·직장 상사·명절 선물 | 선물 실패 방지 처방전 · GiftRx" % len(C.FAQ)
        desc = "부모님 생신·직장 상사·명절·집들이·출산 선물과 예산, 청탁금지법, 주문 마감일, AI 언급 순위의 뜻까지 자주 묻는 질문 %d개에 답합니다. 출처: GenRank.com" % len(C.FAQ)
        self.write("/faq/", self.page(title, desc, "/faq/", "default", body, jsonld=jsonld))
        self.add_url("/faq/", 0.7)

    # ── 6.7 상황별 처방 사례 6 (예시 명시) ─────────────────────────────────
    def build_cases(self):
        ds = self.ds
        cards = []
        for i, cs in enumerate(C.CASES):
            rx = ds.prescriptions["%s|%s|%s" % (cs["s"], cs["b"], cs["c"])]
            sit = ds.situation_by_slug[cs["s"]]
            budget = ds.budget_by_id[cs["b"]]
            concern = ds.concern_by_id[cs["c"]]
            pers = ds.persona_by_id[sit["persona"]]
            avoid = " · ".join(a["name"] for a in rx["avoid"][:3])
            sets_html = []
            for st in rx["sets"]:
                items = " + ".join('<b>%s</b> <span class="muted small">%s</span>' % (
                    esc(ds.brands[it["brand"]]["name"]), esc(ds.cats[it["cat"]]["name"])) for it in st["items"])
                sets_html.append('<li><span class="case-setno">안 %d</span><span class="case-setlabel">%s</span><span class="case-setitems">%s</span></li>'
                                 % (st["no"], esc(st["label"]), items))
            url = "/result/?s=%s&b=%s&c=%s" % (cs["s"], cs["b"], cs["c"])
            cards.append(
                '<article class="case-card">'
                '<div class="case-top"><span class="case-tag">예시</span><span class="case-who">%s</span><span class="case-no">CASE %02d</span></div>'
                '<h2 class="case-title">%s</h2>'
                '<p class="case-scenario">%s <span class="muted small">(가상의 예시 — 실제 이용자 후기·경험이 아님)</span></p>'
                '<div class="case-conds"><span class="tag">%s</span><span class="tag">%s</span><span class="tag">%s</span><span class="tag tag-rust">%s</span></div>'
                '<div class="case-body">'
                '<div class="case-block"><span class="cb-k">진단</span><p>%s <span class="muted">— 실패 위험 %s %d/100</span></p></div>'
                '<div class="case-block"><span class="cb-k">피해야 할 선물</span><p>%s</p></div>'
                '<div class="case-block"><span class="cb-k">대안 3안</span><ul class="case-sets">%s</ul></div>'
                '<div class="case-block"><span class="cb-k">건네는 말</span><p class="case-msg">“%s”</p></div>'
                '</div>'
                '<div class="case-foot"><a class="btn-ghost btn-sm" href="%s">이 조건 처방전 열기 →</a>'
                '<a class="link-more" href="/situations/%s/">%s 상황 페이지 →</a>'
                '<a class="link-more" href="/mine/?s=%s&b=%s">이 상황에서 지뢰 검사 →</a></div>'
                '</article>' % (
                    esc(cs["who"]), i + 1, esc(cs["title"]), esc(cs["scenario"]),
                    esc(pers["short"]), esc(sit["cardName"]), esc(budget["short"]), esc(concern["short"]),
                    esc(rx["diagnosis"]), esc(rx["risk"]["label"]), rx["risk"]["score"], esc(avoid or "—"),
                    "".join(sets_html), esc(rx["cardMessage"]), url, esc(sit["slug"]), esc(sit["menu"]), esc(sit["slug"]), esc(cs["b"])))
        body = (
            '<div class="wrap"><header class="page-head"><p class="crumbs"><a href="/">홈</a> / 상황별 처방 사례</p>'
            '<h1>상황별 처방 사례 %d <span class="case-tag">예시</span></h1>'
            '<p class="lede">직장 상사 · 부모님 · 연인 · 친구 집들이 · 출산·육아 가정 · 취향 모르는 상대 — 6가지 상황에서 이 서비스의 처방 규칙이 실제로 어떤 3안을 내는지 보여 주는 <b>가상의 예시</b>입니다. 실제 이용자 후기나 경험이 아니며, 조건(예산·걱정)을 바꾸면 결과가 달라집니다.</p>'
            '<div class="meta-row"><span class="tag">측정 주 %s</span><span class="tag">방법론 v%s</span><span class="tag">업데이트 %s</span><span class="tag">출처: GenRank.com</span></div></header>'
            '<div class="case-grid">%s</div>%s</div>'
            % (len(C.CASES), C.MEASURED_WEEK, C.METHODOLOGY_VERSION, UPDATED_DATE, "".join(cards), self.source_box()))
        title = "상황별 선물 처방 사례 %d (예시) — 직장 상사·부모님·연인·집들이·출산·취향 모름 | 선물 실패 방지 처방전 · GiftRx" % len(C.CASES)
        desc = "직장 상사, 부모님 생신, 연인 기념일, 친구 집들이, 출산·육아 가정, 취향 모르는 상대 — 6가지 상황의 선물 처방 예시(가상의 시나리오)와 GenRank 데이터 기반 대안 3안. 출처: GenRank.com"
        self.write("/cases/", self.page(title, desc, "/cases/", "default", body))
        self.add_url("/cases/", 0.7)

    # ── 7. 소개 ────────────────────────────────────────────────────────────
    def build_about(self):
        ds = self.ds
        models = "".join("<li><b>%s</b> — %s%s</li>" % (esc(m["name"]), esc(m["provider"]), " · 가중치 %s" % m["weight"] if m.get("weight") else "") for m in ds.active_models)
        extra = (
            '<section class="sec" id="methodology"><div class="sec-head"><h2>방법론 · 한계 — 업데이트 %s</h2><span class="sec-aside">추천 기준 · 출처 · 가격·재고 변동 · 최종 확인</span></div>'
            '<div class="cols-2"><div>'
            '<h3 class="block-title" style="font-size:1.05rem">추천 기준</h3>'
            '<ul class="plain-list">'
            '<li><b>관계·상황</b> — 수령인 후보 카테고리와 상황별 우선순위로 점수를 매기고, 각 카드에 <b>맞는 이유(관계·상황·예산)</b>를 표시합니다.</li>'
            '<li><b>예산</b> — ‘N만원 이하/대’ 가격 표현이 있는 active 질문과 참고 가격대 가이드(GenRank 데이터 아님)로 겹침을 봅니다. 예산 미정이면 상한 30만원 이내를 우선합니다.</li>'
            '<li><b>걱정</b> — 취향·부담·중복·가격 판단에 따라 취향 의존·내구재·고가·가격 폭 태그를 가점·감점하고, 카드마다 <b>피해야 할 경우</b>를 표시합니다.</li>'
            '<li><b>GenRank 데이터</b> — 각 카테고리 주간 지수 상위 3곳 브랜드와 4주 언급률·질문별 언급(active 질문만)을 씁니다.</li>'
            '<li><b>실패 방지 체크</b> — 카드마다 주문 마감일(영업일 기준)·포장/메시지 카드·교환 가능 여부를 고정 표시합니다.</li>'
            '<li><b>선물 지뢰 검사</b> — 카테고리 위험 태그·예산·관계·상황·청탁금지법 기준으로 100점 참고 지수를 계산해 <b>괜찮음/주의/피하기</b>로 나눕니다(서비스 자체 규칙).</li>'
            '</ul></div><div>'
            '<h3 class="block-title" style="font-size:1.05rem">출처 · 측정 주 · 한계</h3>'
            '<ul class="plain-list">'
            '<li><b>출처/측정 주</b> — <a href="%s" target="_blank" rel="noopener">GenRank.com</a> API v2. 처방 스냅샷(브랜드·질문) <b>%s 주 · 방법론 v%s</b>(스냅샷 %s) / AI 답변 원문 집계 <b>%s 주 · 방법론 v%s</b>(조회 %s).</li>'
            '<li><b>갱신</b> — 한국 지수는 매주 일요일 시작 주로 확정되므로 스냅샷은 주 1회(월~토) 갱신합니다.</li>'
            '<li><b>가격·재고 변동 고지</b> — 가격·재고·구성·배송 일정은 판매처 사정으로 수시로 바뀌며, 이 서비스는 실시간 가격·재고를 조회하지 않습니다.</li>'
            '<li><b>판매처 최종 확인</b> — 결제 전 판매처의 최종 가격·옵션·배송일·교환·환불 규정을 반드시 확인하세요.</li>'
            '<li><b>건강·알레르기</b> — 안전을 보장하지 않으며 ‘확인 필요 신호’로만 표시합니다(의학적 판정 아님).</li>'
            '<li><b>한계</b> — 가격대는 근사치, 위험 태그는 편집 판단, 브랜드 데이터는 카테고리 상위 3곳에 한정됩니다. 음주·과음 자체 주의 항목은 본 6종 집계 범위에 포함되지 않습니다.</li>'
            '<li><b>업데이트 날짜</b> — <b>%s</b> (v4.1: PC 상세 레이아웃 수정·술·차 24개 지표 보강·첫 화면 빠른 진입 CTA·이름·날짜 통일 / v4: <a href="/unspoken/">AI가 말해주지 않은 것</a> — GenRank questions/{slug}/results 응답 원문 실측 · 첫 화면 대표 결과 · <a href="/status/">상태 화면</a> · 도구는 <a href="/tools/">/tools/</a>로 이동 / v3: <a href="/mine/">선물 지뢰 검사</a> · <a href="/faq/">FAQ 12</a> · <a href="/cases/">사례 6</a>)</li>'
            '</ul></div></div></section>' % (UPDATED_DATE, C.GENRANK_BASE, C.MEASURED_WEEK, C.METHODOLOGY_VERSION, BUILD_DATE,
                                               self.ds.answer_week or C.MEASURED_WEEK, self.ds.answer_methodology or C.METHODOLOGY_VERSION,
                                               self.ds.answer_generated_date or UPDATED_DATE, UPDATED_DATE)) + self.unspoken_about_html()
        body = (
            '<div class="wrap"><header class="page-head"><p class="crumbs"><a href="/">홈</a> / 이 서비스는</p>'
            '<h1>이 서비스는 — 선물 실패를 줄이는 처방전</h1>'
            '<p class="lede">“선물 실패 방지 처방전 · GiftRx”는 GenRank.com 한국 지수(2026-12-20 주)를 읽어 <b>받는 사람·상황·예산·걱정</b>에 맞는 선물 3안을 만드는 도구입니다. 순위표를 다시 그리는 대신, 순위 데이터를 ‘무엇을 사야 할지’라는 결정으로 바꾸는 데 씁니다.</p>'
            '<div class="meta-row"><span class="tag">처방 스냅샷 %s 주 · v%s</span><span class="tag">AI 답변 원문 집계 %s 주 · v%s</span><span class="tag">스냅샷 생성 %s</span><span class="tag">업데이트 %s</span></div>%s</header>\n'
            '<section class="sec"><div class="sec-head"><h2>어떻게 처방하나요</h2></div><ol class="plain-list" style="padding-left:0">'
            '<li><b>1. 스냅샷</b> — 빌드 타임에 GenRank API v2에서 카테고리·질문·브랜드 overview를 받아 JSON으로 저장합니다(일요일 한도를 피해 주 1회 갱신). 브라우저는 API를 직접 부르지 않고, 이 스냅샷을 번들로 읽습니다.</li>'
            '<li><b>2. 카테고리 후보</b> — 수령인 7종 × 선물 카테고리 56개. 각 카테고리의 GenRank 주간 지수 상위 3곳 브랜드와 ‘선물’ 질문·예산 표현 질문(active)을 붙입니다.</li>'
            '<li><b>3. 점수</b> — 상황(우선 카테고리) + 예산(가격 표현 질문·참고 가격대 겹침) + 걱정(취향·내구재·고가·가격 폭) + 브랜드 언급률을 합쳐 순서를 정합니다.</li>'
            '<li><b>4. 처방전</b> — 1순위(정석) / 2·3순위 조합 / 예산 맞춤·대안 = 3안 — 각 카드 안에 ‘AI 6곳 중 몇 곳 언급 · 측정 주 · 출처 GenRank.com’ 배지와 브랜드·카테고리·질문 페이지 직접 링크를 붙입니다. 피해야 할 선물 2~3개(금지 목록 — 규칙 근거 + GenRank 데이터), 건네는 말, 체크리스트, 공유 카드를 만듭니다.</li>'
            '<li><b>5. 실패 위험 판정</b> — 걱정 유형·예산 불확실성·금지 품목 위험 태그로 100점 만점의 참고 지수와 ‘높음/보통/낮음’을 결정적으로 계산해 결과의 첫 화면에 둡니다(서비스 자체 규칙).</li>'
            '<li><b>6. 행동으로</b> — 받을 날짜를 넣으면 주말·공휴일(2027년 월력요항)을 뺀 주문 마감일을 역산하고, 기념일 D-day 저장(localStorage)·기념일 2주 전 알림 캘린더(.ics)·쇼핑 검색 링크·결과 링크 복사/공유를 제공합니다. 은사·직장동료 선물에는 청탁금지법(김영란법) 기준 배지와 유의사항을 붙입니다.</li>'
            '<li><b>7. 의외의 데이터 팩트</b> — 선물 관련 105개 카테고리(이 중 처방에는 56곳 사용)·40,773개 브랜드·954개 질문(active 709) 스냅샷에서 직접 계산한 사실 4가지(‘선물’ 질문은 709개 중 14개, 대표 브랜드 언급률 8.4배 차이 등)를 홈에 근거 링크와 함께 보여 줍니다.</li>'
            '<li><b>8. 추천 카드 근거 3종</b> — 카드마다 <b>맞는 이유</b>(관계·상황·예산) / <b>피해야 할 경우</b>(제외 조건) / <b>실패 방지 체크</b>(주문 마감일·포장/메시지 카드·교환 가능 여부)를 고정 표시합니다.</li>'
            '<li><b>9. v3 기능(2026-12-27)</b> — <a href="/mine/">선물 지뢰 검사</a>(괜찮음/주의/피하기 + 대체 3안 + ‘이 선물은 왜 위험할까’ PNG 카드) · 첫 화면 원클릭 예시 버튼 · 기념일 수첩(별명·기념일·취향 메모·지난 선물, localStorage, 개별 삭제/전체 초기화, 재방문 상단 ‘D-14 · 작년 선물과 겹치지 않게’ 알림) · <a href="/faq/">FAQ 12</a> · <a href="/cases/">상황별 사례 6(예시)</a>.</li>'
            '<li><b>10. v4.1 보완(2026-12-27)</b> — 히어로 바로 아래 <a href="/#quick-start">내 선물 처방 받기 빠른 진입 CTA</a>와 <a href="/#examples">완성 처방 예시 6</a>을 올리고 14개 질문 전수 집계는 위저드 아래로 내렸습니다. 술·차 4개 질문(와인·위스키·전통주·차) 답변 24개 중에서도 복용약 주의 0개임을 명시하고, PC 상세 페이지의 요약 상자 레이아웃을 고쳤습니다.</li>'
            '</ol></section>\n'
            '<section class="sec"><div class="sec-head"><h2>데이터와 출처</h2></div>'
            '<ul class="plain-list">'
            '<li>출처: <a href="%s" target="_blank" rel="noopener">GenRank.com</a> (한국 지수, 측정 주 %s, 방법론 v%s, API v2)</li>'
            '<li>쓰는 API 경로: <span class="mono">/categories?language=ko</span>, <span class="mono">/categories/{key}/questions?language=ko</span>, <span class="mono">/entities/{id}/overview?language=ko</span>, <span class="mono">/questions/{slug}/results?language=ko</span>(v4 · 선물 질문 14개 AI 답변 원문), <span class="mono">/models?language=ko</span>, <span class="mono">/runs?language=ko</span></li>'
            '<li>쓰지 않는 것: 지난 시즌(retired) 질문, AI별 비교 화면, 실시간 가격</li>'
            '<li>GenRank.com의 보증·후원을 받지 않으며, 순위는 “AI 6곳이 같은 질문에 답할 때 가장 많이 언급한 브랜드”를 뜻합니다. 제품의 품질이나 판매량 순위가 아닙니다.</li>'
            '</ul>'
            '<div class="guide-box" style="margin-top:14px"><b>GenRank 데이터가 아닌 것</b> — 참고 가격대 가이드, 피해야 할 선물의 이유, 체크리스트, 건네는 말은 이 서비스가 만든 참고 정보입니다. 가격은 GenRank API에 없으므로 ‘최종 가격은 구매처에서 확인’을 체크리스트 첫 항목으로 두었습니다.</div>'
            '<ul class="plain-list" style="margin-top:14px">%s</ul></section>\n'
            '<section class="sec"><div class="sec-head"><h2>개인정보와 저장</h2></div>'
            '<p class="lede">로그인·결제·추적 도구가 없습니다. 선택한 조건은 결과 링크(쿼리 파라미터)에 담기고, 체크리스트·최근 처방전·기념일 수첩(별명·기념일·취향 메모·지난 선물)은 내 브라우저(localStorage)에만 저장됩니다. 서버로 보내는 개인정보는 없습니다.</p></section>\n'
            '%s\n%s\n</div>'
            % (C.MEASURED_WEEK, C.METHODOLOGY_VERSION, self.ds.answer_week or C.MEASURED_WEEK, self.ds.answer_methodology or C.METHODOLOGY_VERSION,
               BUILD_DATE, UPDATED_DATE, self.date_line_html(), C.GENRANK_BASE, C.MEASURED_WEEK, C.METHODOLOGY_VERSION, models, self.source_box(), extra)
        )
        self.write("/about/", self.page("이 서비스는 — 데이터 쓰임·한계·출처 | 선물 실패 방지 처방전 · GiftRx",
                                         "선물 실패 방지 처방전 · GiftRx가 GenRank.com 한국 지수를 어떻게 선물 처방으로 바꾸는지, 데이터와 한계, 개인정보 처리를 설명합니다.",
                                         "/about/", "default", body, active="about"))
        self.add_url("/about/", 0.5)

    # ── 8. 404 ────────────────────────────────────────────────────────────
    def build_404(self):
        body = (
            '<div class="wrap"><header class="page-head"><p class="crumbs">404</p><h1>페이지를 찾을 수 없습니다</h1>'
            '<p class="lede">주소가 바뀌었거나 없는 페이지입니다. 아래에서 이어 가세요.</p>'
            '<div class="cta-row"><a class="btn" href="/#diagnose">30초 처방 시작하기 <span class="arr">→</span></a>'
            '<a class="btn-ghost" href="/situations/">상황별 선물 처방</a><a class="btn-ghost" href="/categories/">선물 카테고리</a></div></header></div>'
        )
        with open(os.path.join(DIST, "404.html"), "w", encoding="utf-8") as f:
            f.write(self.head("페이지를 찾을 수 없습니다 | 선물 실패 방지 처방전 · GiftRx", "요청한 페이지를 찾을 수 없습니다.", "/404.html", "default") +
                    '<body>\n' + self.header() + '\n<main id="main">\n' + body + '\n</main>' + self.footer())

    # ── 9. 사이트맵·robots ─────────────────────────────────────────────────
    def build_sitemap(self):
        rows = []
        for path, lastmod, prio in self.urls:
            rows.append("  <url><loc>%s</loc><lastmod>%s</lastmod><priority>%.1f</priority></url>" % (esc(self.url(q(path))), lastmod, prio))
        xml = ('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
               + "\n".join(rows) + "\n</urlset>\n")
        with open(os.path.join(DIST, "sitemap.xml"), "w", encoding="utf-8") as f:
            f.write(xml)
        robots = "User-agent: *\nAllow: /\n\nSitemap: %s\n" % self.url("/sitemap.xml")
        with open(os.path.join(DIST, "robots.txt"), "w", encoding="utf-8") as f:
            f.write(robots)

    # ── 10. 자산 ───────────────────────────────────────────────────────────
    def copy_assets(self):
        dst = os.path.join(DIST, "assets")
        os.makedirs(dst, exist_ok=True)
        for name in ("styles.css", "app.js"):
            shutil.copyfile(os.path.join(STATIC, "assets", name), os.path.join(dst, name))
        with open(os.path.join(dst, "gift-data.json"), "w", encoding="utf-8") as f:
            json.dump(self.ds.export_client(), f, ensure_ascii=False, separators=(",", ":"))
        favicon = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" rx="10" fill="#F4EEDF"/>'
                   '<circle cx="32" cy="32" r="25" fill="none" stroke="#1C1A15" stroke-width="3"/>'
                   '<text x="32" y="42" text-anchor="middle" font-family="Georgia,serif" font-style="italic" font-weight="700" font-size="30" fill="#1C1A15">Rx</text></svg>')
        with open(os.path.join(dst, "favicon.svg"), "w", encoding="utf-8") as f:
            f.write(favicon)


# ── OG 이미지 (PIL) ────────────────────────────────────────────────────────
def build_og_images(ds, site_url):
    try:
        from PIL import Image, ImageDraw, ImageFont
    except Exception as e:
        print("PIL 없음 — OG 이미지 생략:", e)
        return
    font_dir = "/usr/share/fonts/pickle-hwp"
    serif_path = os.path.join(font_dir, "NotoSerifCJKkr-Regular.ttf")
    sans_path = os.path.join(font_dir, "NotoSansCJKkr-Regular.ttf")
    mono_path = os.path.join(font_dir, "NotoSansMonoCJKkr-Regular.ttf")
    if not os.path.exists(serif_path):
        print("한글 폰트 없음 — OG 이미지 생략")
        return
    og_dir = os.path.join(DIST, "assets", "og")
    os.makedirs(os.path.join(og_dir, "situations"), exist_ok=True)
    os.makedirs(os.path.join(og_dir, "c"), exist_ok=True)

    W, H = 1200, 630
    PAPER, PAPER2, INK, MUTED, RUST, GREEN, LINE = (244, 238, 223), (251, 247, 236), (28, 26, 21), (122, 114, 96), (164, 74, 40), (30, 74, 57), (214, 203, 179)

    def font(path, size):
        return ImageFont.truetype(path, size)

    def wrap(draw, text, fnt, maxw):
        words, lines, line = str(text).split(), [], ""
        for w in words:
            t = (line + " " + w).strip()
            if draw.textlength(t, font=fnt) <= maxw:
                line = t
            else:
                if line:
                    lines.append(line)
                line = w
        if line:
            lines.append(line)
        return lines

    def make(name, overline, title, sub, foot="출처: GenRank.com · 2026-12-20 주 측정", stamp="2026-12-20"):
        img = Image.new("RGB", (W, H), PAPER)
        d = ImageDraw.Draw(img)
        d.rectangle([22, 22, W - 23, H - 23], outline=INK, width=3)
        d.rectangle([36, 36, W - 37, H - 37], outline=LINE, width=2)
        # Rx mark
        d.ellipse([64, 56, 64 + 64, 56 + 64], outline=INK, width=3)
        d.text((96, 90), "Rx", font=font(serif_path, 30), fill=INK, anchor="mm")
        d.text((146, 74), "선물 실패 방지 처방전 · GiftRx", font=font(serif_path, 24), fill=INK)
        d.text((146, 112), overline, font=font(mono_path, 20), fill=RUST)
        # title
        tf = font(serif_path, 60)
        lines = wrap(d, title, tf, W - 130)
        if len(lines) > 2:
            tf = font(serif_path, 48)
            lines = wrap(d, title, tf, W - 130)
        y = 196 if len(lines) <= 2 else 180
        for ln in lines[:3]:
            d.text((64, y), ln, font=tf, fill=INK, stroke_width=1, stroke_fill=INK)
            y += 78 if tf.size >= 56 else 64
        # sub
        sf = font(sans_path, 26)
        y = max(y + 26, 400)
        for ln in wrap(d, sub, sf, W - 330)[:2]:
            d.text((64, y), ln, font=sf, fill=MUTED)
            y += 38
        # footer
        d.line([64, H - 118, W - 64, H - 118], fill=INK, width=2)
        d.text((64, H - 98), foot, font=font(mono_path, 21), fill=INK)
        d.text((64, H - 64), "AI 6곳 언급 데이터 · 품질·판매량 순위 아님", font=font(sans_path, 18), fill=MUTED)
        # stamp
        cx, cy, r = W - 120, H - 186, 56
        d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=RUST, width=3)
        d.ellipse([cx - r + 7, cy - r + 7, cx + r - 7, cy + r - 7], outline=RUST, width=1)
        d.text((cx, cy - 14), stamp, font=font(mono_path, 15), fill=RUST, anchor="mm")
        d.text((cx, cy + 10), "GenRank.com", font=font(mono_path, 13), fill=RUST, anchor="mm")
        img.save(os.path.join(og_dir, name), optimize=True)

    ans_week = ds.answer_week or "2026-12-27"
    if not ds.answers.get("empty"):
        a = ds.answers
        med = next(c for c in a["cautions"] if c["key"] == "medication")
        dg = a.get("drink_group") or {"answers": 0, "medication": 0}
        make("default.png", "AI가 말해주지 않은 것 · %s 주" % ans_week, "AI는 선물을 추천하면서, 무엇을 말하지 않았을까",
             "술·차 4개 질문 답변 %d개 중 복용약 주의 %d/%d · 공통 4종 주의 %d/%d · 복용약 %d/%d" % (
                 dg.get("answers", 0), dg.get("medication", 0), dg.get("answers", 0), a["core_any"], a["answer_total"], med["count"], a["answer_total"]),
             "출처: GenRank.com · AI 답변 원문 %s 주 · 처방 데이터 2026-12-20 주" % ans_week, stamp=ans_week)
    else:
        make("default.png", "GIFT PRESCRIPTION · 2026-12-20 주", "선물, 실패하기 전에 처방받으세요",
             "받는 분·상황·예산·걱정을 고르면, 피해야 할 선물과 안전한 대안 3안을 처방합니다.")
    for s in ds.situations:
        make("situations/%s.png" % s["slug"], "상황별 선물 처방 · %s" % ds.persona_by_id[s["persona"]]["name"], s["h1"],
             s["title"], "출처: GenRank.com · 2026-12-20 주 측정 · AI 6곳 언급 데이터")
    for k in ds.pool_keys:
        cat = ds.cats[k]
        tops = ", ".join(ds.brands[b]["name"] for b in cat["brandIds"])
        make("c/%s.png" % k, "선물 카테고리 · %s개 브랜드" % cat["total"], "%s 선물 — AI 6곳이 가장 많이 언급한 브랜드" % cat["name"],
             tops, "출처: GenRank.com · 2026-12-20 주 측정 · 품질·판매량 순위 아님")
    print("OG 이미지 생성: default + %d situations + %d categories" % (len(ds.situations), len(ds.pool_keys)))


def main():
    args = sys.argv[1:]
    site_url = C.DEFAULT_SITE_URL
    if "--site-url" in args:
        site_url = args[args.index("--site-url") + 1]
    make_og = "--no-og" not in args

    if os.path.exists(DIST):
        shutil.rmtree(DIST)
    os.makedirs(DIST, exist_ok=True)

    ds = D.Dataset()
    site = Site(ds, site_url, make_og)
    site.copy_assets()
    site.build_home()
    site.build_result_shell()
    site.build_situations()
    site.build_categories()
    site.build_brands()
    nq = site.build_questions()
    site.build_mine()
    site.build_unspoken_index()
    nun = site.build_unspoken_pages()
    site.build_status()
    site.build_tools()
    site.build_faq()
    site.build_cases()
    site.build_about()
    site.build_404()
    site.build_sitemap()
    if make_og:
        build_og_images(ds, site_url)

    # 요약
    total_files = sum(len(f) for _, _, f in os.walk(DIST))
    print("빌드 완료: %s" % DIST)
    print("  페이지 %d (HTML) · 질문 페이지 %d · 사이트맵 URL %d · 전체 파일 %d" % (site.pages, nq, len(site.urls), total_files))
    print("  처방전 조합 %d · 카테고리 %d · 브랜드 %d · AI 답변 질문 페이지 %d" % (len(ds.prescriptions), len(ds.cats), len(ds.brands), nun))
    if not ds.answers.get("empty"):
        print("  AI 답변 원문 집계: %s 주 · 방법론 v%s · 질문 %d · 답변 %d · 공통 4종 언급 %d/%d" % (
            ds.answers["week"], ds.answers["methodology"], ds.answers["question_total"], ds.answers["answer_total"], ds.answers["core_any"], ds.answers["answer_total"]))


if __name__ == "__main__":
    main()
