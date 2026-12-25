/* 선물 실패 방지 처방전 — 홈 진단 마법사 + 결과 화면 + 공유 카드(Canvas) */
(function () {
  'use strict';

  var DATA_URL = '/assets/gift-data.json';
  var GENRANK = 'https://www.genrank.com/ko-kr';
  var data = null;

  function $(sel, root) { return (root || document).querySelector(sel); }
  function $all(sel, root) { return Array.prototype.slice.call((root || document).querySelectorAll(sel)); }
  function esc(s) {
    return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c];
    });
  }
  function catUrl(key) { return GENRANK + '/c/' + key; }
  function brandUrl(slug) { return GENRANK + '/e/' + encodeURIComponent(slug); }
  function qUrl(slug) { return GENRANK + '/q/' + slug; }

  document.addEventListener('DOMContentLoaded', function () {
    var page = document.body.getAttribute('data-page');
    if (page !== 'home' && page !== 'result') return;
    fetch(DATA_URL).then(function (r) {
      if (!r.ok) throw new Error('HTTP ' + r.status);
      return r.json();
    }).then(function (d) {
      data = d;
      if (page === 'home') initHome();
      else initResult();
    }).catch(function () {
      if (page === 'result') {
        var root = $('#rx-root');
        if (root) root.innerHTML = '<div class="error-box"><h2>처방 데이터를 불러오지 못했습니다</h2><p>네트워크 연결을 확인한 뒤 새로고침해 주세요. 계속 안 되면 <a href="/">처방 받기 첫 화면</a>으로 돌아가 다시 시도해 주세요.</p></div>';
      }
      var msg = $('#wizard-msg');
      if (msg) msg.textContent = '데이터를 불러오지 못했습니다. 새로고침해 주세요.';
    });
  });

  /* ─────────────────────────── HOME: 4단계 마법사 ─────────────────────────── */
  function initHome() {
    var wizard = $('[data-wizard]');
    if (!wizard) return;
    var sel = { persona: null, situation: null, budget: null, concern: null };
    var step = 1;
    var steps = $all('.step', wizard);
    var dots = $all('.steps li', wizard);
    var backBtn = $('[data-back]', wizard);
    var sitBox = $('[data-opts="situations"]', wizard);
    var sitTitle = $('[data-sit-title]', wizard);
    var msg = $('#wizard-msg');

    function show(n) {
      step = n;
      steps.forEach(function (el) { el.hidden = Number(el.getAttribute('data-step')) !== n; });
      dots.forEach(function (el) {
        var k = Number(el.getAttribute('data-step-dot'));
        el.classList.toggle('is-active', k === n);
        el.classList.toggle('is-done', k < n);
      });
      if (backBtn) backBtn.hidden = (n === 1);
      var active = steps[n - 1];
      if (active) {
        var h = $('.step-title', active);
        if (h) h.focus({ preventScroll: true });
      }
      var y = wizard.getBoundingClientRect().top + window.pageYOffset - 70;
      if (n > 1 && Math.abs(window.pageYOffset - y) > 160) window.scrollTo({ top: y, behavior: 'smooth' });
    }

    function markPressed(attr, value) {
      $all('[data-' + attr + ']', wizard).forEach(function (b) {
        if (b.getAttribute('data-' + attr) === value) b.setAttribute('aria-pressed', 'true');
      });
    }

    function renderSituations(personaId) {
      var list = data.situations.filter(function (s) { return s.persona === personaId; });
      sitBox.innerHTML = list.map(function (s, i) {
        return '<button type="button" class="opt" data-situation="' + esc(s.slug) + '" aria-pressed="false">' +
          '<span class="opt-top"><span class="opt-name">' + esc(s.cardName) + '</span><span class="opt-num">0' + (i + 1) + '</span></span>' +
          '<span class="opt-desc">' + esc(s.menu) + ' — ' + esc(s.title.split('—')[0].trim()) + '</span></button>';
      }).join('');
      $all('[data-situation]', sitBox).forEach(function (b) {
        b.addEventListener('click', function () { chooseSituation(b.getAttribute('data-situation')); });
      });
    }

    function choosePersona(id) {
      sel.persona = id; sel.situation = null;
      renderSituations(id);
      show(2);
    }
    function chooseSituation(slug) {
      sel.situation = slug;
      show(3);
    }
    function chooseBudget(id) {
      sel.budget = id;
      show(4);
    }
    function chooseConcern(id) {
      sel.concern = id;
      if (msg) msg.textContent = '';
      location.href = '/result/?s=' + encodeURIComponent(sel.situation) + '&b=' + encodeURIComponent(sel.budget) + '&c=' + encodeURIComponent(id);
    }

    $all('[data-persona]', wizard).forEach(function (b) {
      b.addEventListener('click', function () {
        $all('[data-persona]', wizard).forEach(function (x) { x.setAttribute('aria-pressed', 'false'); });
        b.setAttribute('aria-pressed', 'true');
        choosePersona(b.getAttribute('data-persona'));
      });
    });
    $all('[data-budget]', wizard).forEach(function (b) {
      b.addEventListener('click', function () {
        $all('[data-budget]', wizard).forEach(function (x) { x.setAttribute('aria-pressed', 'false'); });
        b.setAttribute('aria-pressed', 'true');
        chooseBudget(b.getAttribute('data-budget'));
      });
    });
    $all('[data-concern]', wizard).forEach(function (b) {
      b.addEventListener('click', function () {
        $all('[data-concern]', wizard).forEach(function (x) { x.setAttribute('aria-pressed', 'false'); });
        b.setAttribute('aria-pressed', 'true');
        chooseConcern(b.getAttribute('data-concern'));
      });
    });

    if (backBtn) {
      backBtn.addEventListener('click', function () {
        if (step === 2) show(1);
        else if (step === 3) show(2);
        else if (step === 4) show(3);
      });
    }

    // CTA / 상단 '30초 처방 시작하기'
    $all('[data-start]').forEach(function (a) {
      a.addEventListener('click', function (e) {
        e.preventDefault();
        wizard.scrollIntoView({ behavior: 'smooth', block: 'start' });
        var cur = steps[step - 1];
        var h = cur && $('.step-title', cur);
        if (h) h.focus({ preventScroll: true });
      });
    });

    // ?s=slug 로 들어오면 해당 상황의 수령인을 미리 선택한 채 3단계부터
    var qs = new URLSearchParams(location.search);
    var pre = qs.get('s');
    if (pre) {
      var sit = data.situations.filter(function (s) { return s.slug === pre; })[0];
      if (sit) {
        sel.persona = sit.persona; sel.situation = sit.slug;
        markPressed('persona', sit.persona);
        renderSituations(sit.persona);
        $all('[data-situation]', sitBox).forEach(function (b) {
          if (b.getAttribute('data-situation') === sit.slug) b.setAttribute('aria-pressed', 'true');
        });
        show(3);
      }
    }
    renderRecent();
  }

  function renderRecent() {
    var box = $('#recent-box');
    if (!box || !data) return;
    var recent = [];
    try { recent = JSON.parse(localStorage.getItem('giftrx:recent') || '[]'); } catch (e) { recent = []; }
    recent = recent.filter(function (r) { return data.rx[r.s + '|' + r.b + '|' + r.c]; }).slice(0, 4);
    if (!recent.length) { box.hidden = true; return; }
    box.hidden = false;
    var ul = $('ul', box);
    ul.innerHTML = recent.map(function (r) {
      var rx = data.rx[r.s + '|' + r.b + '|' + r.c];
      return '<li><a href="/result/?s=' + esc(r.s) + '&b=' + esc(r.b) + '&c=' + esc(r.c) + '">' + esc(rx.diagnosisSub) + '</a></li>';
    }).join('');
  }

  /* ─────────────────────────── RESULT ─────────────────────────── */
  function initResult() {
    var root = $('#rx-root');
    if (!root) return;
    var qs = new URLSearchParams(location.search);
    var s = qs.get('s') || '';
    var b = qs.get('b') || 'any';
    var c = qs.get('c') || 'none';
    var rx = data.rx[s + '|' + b + '|' + c];
    if (!rx) { renderNotFound(root, qs); return; }

    var sit = data.situations.filter(function (x) { return x.slug === rx.s; })[0];
    var persona = data.personas.filter(function (x) { return x.id === rx.to; })[0];
    document.title = rx.diagnosisSub + ' 선물 처방전 ' + rx.code + ' · 선물 실패 방지 처방전';
    var metaDesc = document.querySelector('meta[name="description"]');
    if (metaDesc) metaDesc.setAttribute('content', rx.diagnosis + ' ' + rx.diagnosisSub + ' — AI 6곳 언급 데이터 기반 선물 3안, 피해야 할 선물, 건네는 말. 출처: GenRank.com (2026-12-20 주).');

    root.innerHTML = renderResult(rx, sit, persona, data);
    bindResult(root, rx);
    drawShareCard($('#share-canvas'), rx, data);
    saveRecent(rx);
    var st = $('#share-status');
    if (st) st.textContent = '';
  }

  function renderNotFound(root, qs) {
    var picks = [['parents-birthday', '5-10', 'taste'], ['lovers-anniversary', '5-10', 'burden'], ['housewarming', '3-5', 'duplicate'], ['thank-you', '3-5', 'taste'], ['kids-birthday', '3-5', 'duplicate'], ['pet-birthday', '3-5', 'none']];
    var html = '<div class="error-box"><h2>조건을 찾을 수 없습니다</h2>' +
      '<p>받는 분·상황·예산·걱정을 다시 골라 주세요. 아래는 자주 찾는 처방전입니다.</p>' +
      '<div class="pill-row" style="margin-top:12px">' +
      picks.filter(function (p) { return data.rx[p[0] + '|' + p[1] + '|' + p[2]]; }).map(function (p) {
        var r = data.rx[p[0] + '|' + p[1] + '|' + p[2]];
        return '<a class="pill" href="/result/?s=' + p[0] + '&b=' + p[1] + '&c=' + p[2] + '">' + esc(r.diagnosisSub) + '</a>';
      }).join('') + '</div>' +
      '<p style="margin-top:16px"><a class="btn" href="/#diagnose">30초 처방 시작하기</a></p></div>';
    root.innerHTML = html;
  }

  function levelLabel(level) {
    return { fit: '예산과 겹침', over: '예산 초과 가능', under: '예산보다 여유', any: '예산 미정' }[level] || '';
  }

  function renderSets(rx) {
    return rx.sets.map(function (set) {
      var items = set.items.map(function (it) {
        var cat = data.cats[it.cat];
        var brand = data.brands[it.brand];
        var alt = it.alt ? data.brands[it.alt] : null;
        var ev = it.ev.map(function (e) { return '<li>' + esc(e.text) + '</li>'; }).join('');
        var qEv = it.ev.filter(function (e) { return e.k === 'q' && e.slug; })[0];
        var qLink = qEv ? '<a href="' + qUrl(qEv.slug) + '" target="_blank" rel="noopener">질문 페이지</a>' : '';
        return '<div class="rx-item">' +
          '<div class="rx-item-cat"><span>' + esc(cat.name) + '</span><span>·</span><span>' + esc(cat.total) + '개 브랜드 중 상위</span></div>' +
          '<div class="rx-item-brand"><a href="/brand/' + esc(brand.slug) + '/">' + esc(brand.name) + '</a></div>' +
          '<p class="rx-item-why">' + esc(it.why) + '</p>' +
          '<ul class="ev-list">' + ev + '</ul>' +
          '<div class="ev-links"><span class="ev-k">GenRank</span>' +
          '<a href="' + brandUrl(brand.slug) + '" target="_blank" rel="noopener">브랜드 페이지</a>' +
          '<a href="' + catUrl(it.cat) + '" target="_blank" rel="noopener">' + esc(cat.name) + ' 카테고리</a>' + qLink +
          '<span class="ev-k">이 사이트</span><a href="/c/' + esc(it.cat) + '/">카테고리 처방</a><a href="/brand/' + esc(brand.slug) + '/">브랜드 상세</a></div>' +
          (alt ? '<div class="alt-line"><span class="alt-k">다른 브랜드</span><a href="/brand/' + esc(alt.slug) + '/">' + esc(alt.name) + '</a><span class="muted">같은 카테고리의 다른 선택</span></div>' : '') +
          '</div>';
      }).join('');
      var bq = (set.budgetQs || []).map(function (q) { return '<span class="bq">‘' + esc(q.text) + '’ 질문 근거</span>'; }).join('');
      return '<article class="rx-set">' +
        '<div class="rx-set-top"><span class="set-no">안 ' + set.no + '</span><h3 class="set-label">' + esc(set.label) + '</h3>' +
        '<span class="set-sub">' + esc(set.sub) + '</span>' +
        '<span class="badge is-' + set.budget.level + '">' + levelLabel(set.budget.level) + '</span></div>' +
        '<div class="rx-set-body">' + items +
        '<div class="set-budget"><span>' + esc(set.budget.text) + '</span>' + bq + '</div>' +
        '</div></article>';
    }).join('');
  }

  function renderResult(rx, sit, persona) {
    var base = '/result/?s=' + encodeURIComponent(rx.s) + '&c=' + encodeURIComponent(rx.c) + '&b=';
    var budgetPills = data.budgets.map(function (b) {
      return '<a class="pill' + (b.id === rx.b ? ' is-on' : '') + '" href="' + base + encodeURIComponent(b.id) + '">' + esc(b.short) + '</a>';
    }).join('');
    var baseC = '/result/?s=' + encodeURIComponent(rx.s) + '&b=' + encodeURIComponent(rx.b) + '&c=';
    var concernPills = data.concerns.map(function (c) {
      return '<a class="pill' + (c.id === rx.c ? ' is-on' : '') + '" href="' + baseC + encodeURIComponent(c.id) + '">' + esc(c.short) + '</a>';
    }).join('');

    var avoid = rx.avoid.map(function (a, i) {
      return '<li><span class="av-n">' + (i + 1 < 10 ? '0' + (i + 1) : i + 1) + '</span><div>' +
        '<div class="av-name">' + esc(a.name) + '</div>' +
        '<p class="av-reason">' + esc(a.reason) + '</p>' +
        '<div class="av-meta"><span>참고 가격대 ' + esc(a.guide) + ' · 구매처 확인</span><span>' + esc(a.total) + '개 브랜드</span>' +
        '<a href="' + catUrl(a.cat) + '" target="_blank" rel="noopener">GenRank ' + esc(a.name) + ' 카테고리</a><a href="/c/' + esc(a.cat) + '/">이 카테고리 처방 보기</a></div>' +
        '</div></li>';
    }).join('');

    var check = rx.checklist.map(function (c) {
      return '<li><label><input type="checkbox" data-cid="' + esc(c.cid) + '"><span>' + esc(c.text) + '</span></label></li>';
    }).join('');

    var qrows = rx.questions.map(function (q) {
      return '<li><div class="q-text"><span class="tag tag-green">' + esc(q.tag) + '</span> <a href="' + qUrl(q.slug) + '" target="_blank" rel="noopener">' + esc(q.text) + '</a></div>' +
        '<div class="q-meta"><span>' + esc(data.cats[q.cat].name) + '</span><span>GenRank 질문 페이지</span><a href="/q/' + esc(q.slug) + '/">이 사이트 질문 페이지</a></div></li>';
    }).join('');

    var models = data.meta.models.map(function (m) { return m.name; }).join(' · ');

    return '' +
      '<header class="rx-head">' +
      '<div class="rx-code"><span>① 진단</span><span>처방전 <span class="code">' + esc(rx.code) + '</span></span><span>측정 주 ' + esc(data.meta.week) + '</span><span>출처: <a href="' + GENRANK + '" target="_blank" rel="noopener">GenRank.com</a></span></div>' +
      '<h1 class="rx-diag">' + esc(rx.diagnosis) + '</h1>' +
      '<p class="rx-sub">' + esc(rx.diagnosisSub) + (sit ? ' — ' + esc(sit.note || '') : '') + '</p>' +
      '<div class="switcher">' +
      '<div class="pill-row"><span class="pill-label">예산</span>' + budgetPills + '</div>' +
      '<div class="pill-row"><span class="pill-label">걱정</span>' + concernPills + '</div>' +
      '</div>' +
      (rx.widened ? '<div class="widened"><b>안내</b>' + esc(rx.widenedNote) + '</div>' : '') +
      '</header>' +

      '<section class="sec"><div class="sec-head"><span class="sec-no">②</span><h2>피해야 할 선물</h2><span class="sec-aside">' + esc(rx.avoidTitle) + '</span></div>' +
      '<p class="sec-intro">' + esc(rx.avoidHelp) + ' 아래 이유는 이 서비스의 선물 판단 기준이며, 가격대는 참고용 가이드입니다.</p>' +
      '<ol class="avoid-list">' + avoid + '</ol></section>' +

      '<section class="sec"><div class="sec-head"><span class="sec-no">③</span><h2>안전한 처방 대안 3안</h2><span class="sec-aside">AI 6곳 언급 데이터 · ' + esc(data.meta.week) + ' 주</span></div>' +
      '<p class="sec-intro">GenRank 주간 지수에서 각 카테고리 상위 3곳 안에 오른 브랜드 중, 이 상황·예산·걱정에 맞는 쪽을 골라 조합했습니다. 순위는 “AI 6곳이 같은 질문에 답할 때 가장 많이 언급한 브랜드”를 뜻하며, 제품 품질이나 판매량 순위가 아닙니다.</p>' +
      '<div class="rx-sets">' + renderSets(rx) + '</div>' +
      '<div class="insight"><b>데이터 한 줄</b>' + esc(rx.insight) + '</div></section>' +

      '<section class="sec"><div class="sec-head"><span class="sec-no">④</span><h2>건네는 말</h2><span class="sec-aside">카드에 이렇게 적어 보세요</span></div>' +
      '<div class="card-msg"><div class="cm-label">' + esc(rx.diagnosisSub) + '</div><blockquote>' + esc(rx.cardMessage) + '</blockquote>' +
      '<p class="cm-foot">문구는 예시입니다. 받는 분과의 관계에 맞게 한 줄만 바꿔도 좋습니다.</p></div></section>' +

      '<section class="sec"><div class="sec-head"><span class="sec-no">⑤</span><h2>구매 전 체크리스트</h2><span class="sec-aside">' + rx.checklist.length + '개 항목</span></div>' +
      '<ul class="check-list">' + check + '</ul>' +
      '<p class="check-foot">체크 상태는 이 브라우저에만 저장됩니다. 최종 가격은 구매처에서 확인하세요.</p></section>' +

      '<section class="sec"><div class="sec-head"><span class="sec-no">⑥</span><h2>내 선물 처방전 저장 · 공유</h2></div>' +
      '<div class="share"><canvas id="share-canvas" width="1080" height="1350" aria-label="내 선물 처방전 이미지 미리보기"></canvas>' +
      '<div><h3>한 장으로 캡처해 두세요</h3>' +
      '<p>진단 한 줄, 피해야 할 선물, 3안, 건네는 말을 한 장에 담은 <b>내 선물 처방전</b>입니다. 이미지로 저장해 쇼핑할 때 보거나, 결과 링크를 그대로 보내도 같은 처방전이 열립니다.</p>' +
      '<div class="actions"><button type="button" class="btn" id="btn-save">이미지 저장 (PNG)</button><button type="button" class="btn-ghost" id="btn-copy">결과 링크 복사</button><button type="button" class="btn-ghost" id="btn-share" hidden>공유하기</button></div>' +
      '<div class="share-status" id="share-status" role="status"></div>' +
      '<p class="tips">링크에는 지금 고른 조건이 담겨 있어, 받는 사람도 같은 처방전을 볼 수 있습니다. 이 이미지에는 “출처: GenRank.com · ' + esc(data.meta.week) + ' 주 측정”이 함께 표시됩니다.</p>' +
      '</div></div></section>' +

      '<section class="sec"><div class="sec-head"><span class="sec-no">⑦</span><h2>이 처방의 근거</h2><span class="sec-aside">소비자 질문 원문 · ' + esc(data.meta.week) + ' 주 active 질문만 사용</span></div>' +
      '<ul class="q-list">' + qrows + '</ul>' +
      '<div class="source"><div class="src-line">출처: <a href="' + GENRANK + '" target="_blank" rel="noopener">GenRank.com</a> · 측정 주 ' + esc(data.meta.week) + ' (한국 지수, 방법론 v' + esc(data.meta.methodology) + ') · 스냅샷 생성 ' + esc(String(data.meta.generatedAt || '').slice(0, 10)) + '</div>' +
      '<p>이 처방전은 GenRank.com 한국 지수 스냅샷(2026-12-20 주)에서 카테고리·브랜드·질문 데이터를 읽어 만들었습니다. 지난 시즌(retired) 질문은 쓰지 않았습니다.</p>' +
      '<p>GenRank 순위는 AI 6곳에 같은 질문을 했을 때 답변에 가장 많이 언급된 브랜드를 센 것이며, 제품의 품질·판매량 순위가 아니고 GenRank.com의 보증이나 후원을 받지 않습니다. 가격대 가이드·피해야 할 선물·체크리스트·건네는 말은 이 서비스가 만든 참고 정보입니다.</p>' +
      '<div class="models">측정 표면 6곳: ' + esc(models) + '</div></div></section>';
  }

  function saveRecent(rx) {
    try {
      var recent = JSON.parse(localStorage.getItem('giftrx:recent') || '[]');
      recent = recent.filter(function (r) { return !(r.s === rx.s && r.b === rx.b && r.c === rx.c); });
      recent.unshift({ s: rx.s, b: rx.b, c: rx.c, ts: Date.now() });
      localStorage.setItem('giftrx:recent', JSON.stringify(recent.slice(0, 8)));
    } catch (e) {}
  }

  function bindResult(root, rx) {
    // 체크리스트 상태
    var stored = {};
    try { stored = JSON.parse(localStorage.getItem('giftrx:checks') || '{}'); } catch (e) { stored = {}; }
    $all('.check-list input', root).forEach(function (cb) {
      var cid = cb.getAttribute('data-cid');
      if (stored[cid]) cb.checked = true;
      cb.addEventListener('change', function () {
        try {
          var cur = JSON.parse(localStorage.getItem('giftrx:checks') || '{}');
          if (cb.checked) cur[cid] = 1; else delete cur[cid];
          localStorage.setItem('giftrx:checks', JSON.stringify(cur));
        } catch (e) {}
      });
    });

    var status = $('#share-status', root);
    function say(t) { if (status) status.textContent = t; }

    var btnSave = $('#btn-save', root);
    if (btnSave) btnSave.addEventListener('click', function () {
      var canvas = $('#share-canvas', root);
      if (!canvas) return;
      if (canvas.toBlob) {
        canvas.toBlob(function (blob) {
          if (!blob) { say('이미지를 만들지 못했습니다. 캔버스를 길게 눌러 저장해 주세요.'); return; }
          var a = document.createElement('a');
          a.href = URL.createObjectURL(blob);
          a.download = '내-선물-처방전-' + rx.code.replace(/[^0-9]/g, '') + '.png';
          document.body.appendChild(a); a.click(); a.remove();
          setTimeout(function () { URL.revokeObjectURL(a.href); }, 3000);
          say('이미지를 저장했습니다 — 다운로드 폴더를 확인해 주세요.');
        }, 'image/png');
      } else {
        say('이 브라우저에서는 자동 저장이 어렵습니다. 이미지를 길게 눌러 저장해 주세요.');
      }
    });

    var btnCopy = $('#btn-copy', root);
    if (btnCopy) btnCopy.addEventListener('click', function () {
      var url = location.href;
      function fallback() {
        var ta = document.createElement('textarea');
        ta.value = url; ta.style.position = 'fixed'; ta.style.opacity = '0';
        document.body.appendChild(ta); ta.select();
        var ok = false;
        try { ok = document.execCommand('copy'); } catch (e) { ok = false; }
        ta.remove();
        say(ok ? '결과 링크를 복사했습니다.' : '복사가 막혔습니다. 주소창의 링크를 복사해 주세요.');
      }
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(url).then(function () { say('결과 링크를 복사했습니다.'); }, fallback);
      } else fallback();
    });

    var btnShare = $('#btn-share', root);
    if (btnShare && navigator.share) {
      btnShare.hidden = false;
      btnShare.addEventListener('click', function () {
        navigator.share({ title: '내 선물 처방전 ' + rx.code, text: rx.diagnosis + ' (' + rx.diagnosisSub + ')', url: location.href })
          .then(function () { say('공유했습니다.'); }, function () {});
      });
    }
  }

  /* ─────────────────────────── 공유 카드 Canvas (1080×1350) ─────────────────────────── */
  function drawShareCard(canvas, rx, data) {
    if (!canvas || !canvas.getContext) return;
    var ctx = canvas.getContext('2d');
    var W = canvas.width, H = canvas.height;
    var SERIF = '"Noto Serif CJK KR","Noto Serif KR","Nanum Myeongjo",Georgia,serif';
    var SANS = '"Noto Sans CJK KR","Noto Sans KR","Apple SD Gothic Neo","Malgun Gothic",sans-serif';
    var MONO = '"Noto Sans Mono CJK KR","IBM Plex Mono",ui-monospace,monospace';
    var INK = '#1C1A15', MUTED = '#7A7260', RUST = '#A44A28', GREEN = '#1E4A39', PAPER = '#FBF7EC', LINE = '#D6CBB3';
    var M = 62, X = M, R = W - M, MAXW = R - X;

    ctx.fillStyle = PAPER; ctx.fillRect(0, 0, W, H);
    ctx.strokeStyle = INK; ctx.lineWidth = 2; ctx.strokeRect(26, 26, W - 52, H - 52);
    ctx.strokeStyle = LINE; ctx.lineWidth = 1.5; ctx.setLineDash([7, 7]); ctx.strokeRect(40, 40, W - 80, H - 80); ctx.setLineDash([]);

    function font(weight, size, fam) { return weight + ' ' + size + 'px ' + fam; }
    function wrap(text, maxW) {
      var words = String(text).split(/\s+/), lines = [], line = '';
      for (var i = 0; i < words.length; i++) {
        var w = words[i];
        var test = line ? line + ' ' + w : w;
        if (ctx.measureText(test).width <= maxW) { line = test; continue; }
        if (line) { lines.push(line); line = ''; }
        if (ctx.measureText(w).width <= maxW) { line = w; continue; }
        var chunk = '';
        for (var j = 0; j < w.length; j++) {
          if (ctx.measureText(chunk + w[j]).width > maxW && chunk) { lines.push(chunk); chunk = w[j]; }
          else chunk += w[j];
        }
        line = chunk;
      }
      if (line) lines.push(line);
      return lines;
    }
    function drawLines(lines, x, y, lh) {
      for (var i = 0; i < lines.length; i++) ctx.fillText(lines[i], x, y + i * lh);
      return y + (lines.length - 1) * lh;
    }
    function rule(y, color, lw, dash) {
      ctx.strokeStyle = color || LINE; ctx.lineWidth = lw || 1.5;
      if (dash) ctx.setLineDash(dash);
      ctx.beginPath(); ctx.moveTo(X, y); ctx.lineTo(R, y); ctx.stroke();
      if (dash) ctx.setLineDash([]);
    }

    // header
    ctx.strokeStyle = INK; ctx.lineWidth = 2;
    ctx.beginPath(); ctx.arc(X + 24, 96, 24, 0, Math.PI * 2); ctx.stroke();
    ctx.fillStyle = INK; ctx.font = 'italic 700 26px ' + SERIF; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
    ctx.fillText('Rx', X + 24, 98);
    ctx.textAlign = 'left'; ctx.textBaseline = 'alphabetic';
    ctx.font = font(700, 30, SERIF); ctx.fillStyle = INK; ctx.fillText('내 선물 처방전', X + 64, 105);
    ctx.font = font(400, 20, MONO); ctx.fillStyle = MUTED; ctx.textAlign = 'right';
    ctx.fillText(rx.code + ' · ' + data.meta.week + ' 주', R, 104);
    ctx.textAlign = 'left';
    rule(138, INK, 2);

    var y = 138;
    // ① 진단
    ctx.fillStyle = RUST; ctx.font = font(500, 19, MONO);
    ctx.fillText('① 진단', X, y + 38);
    ctx.fillStyle = INK;
    var dSize = 46, dLines;
    while (dSize > 30) { ctx.font = font(700, dSize, SERIF); dLines = wrap(rx.diagnosis, MAXW); if (dLines.length <= 2) break; dSize -= 4; }
    y = drawLines(dLines, X, y + 88, Math.round(dSize * 1.24)) + 42;
    ctx.font = font(400, 21, SANS); ctx.fillStyle = MUTED;
    ctx.fillText(rx.diagnosisSub, X, y);
    y += 24;
    rule(y, LINE, 1.5);
    y += 12;

    // ② 피해야 할 선물
    ctx.fillStyle = RUST; ctx.font = font(500, 19, MONO); ctx.fillText('② 피해야 할 선물', X, y + 30);
    ctx.fillStyle = INK; ctx.font = font(600, 28, SERIF);
    var avNames = rx.avoid.slice(0, 3).map(function (a) { return a.name; }).join(' · ');
    var avLines = wrap(avNames, MAXW);
    y = drawLines(avLines, X, y + 72, 36) + 34;
    ctx.font = font(400, 19, SANS); ctx.fillStyle = MUTED;
    ctx.fillText(rx.avoidTitle, X, y);
    y += 20;
    rule(y, LINE, 1.5);
    y += 12;

    // ③ 안전한 처방 3안
    ctx.fillStyle = RUST; ctx.font = font(500, 19, MONO); ctx.fillText('③ 안전한 처방 대안 3안', X, y + 28);
    y += 50;
    var rows = [];
    rx.sets.forEach(function (set) {
      set.items.forEach(function (it, idx) {
        rows.push({ tag: idx === 0 ? ('안 ' + set.no + ' · ' + set.label) : '', brand: data.brands[it.brand].name, cat: data.cats[it.cat].name, cont: idx > 0 });
      });
    });
    var footerTop = H - 142;
    rows.forEach(function (row) {
      if (!row.cont) {
        ctx.fillStyle = GREEN; ctx.font = font(500, 19, MONO); ctx.fillText(row.tag, X, y + 16);
        var bs = 34;
        while (bs > 18) { ctx.font = font(700, bs, SERIF); if (ctx.measureText(row.brand).width <= MAXW - 230) break; bs -= 2; }
        ctx.fillStyle = INK; ctx.fillText(row.brand, X, y + 58);
        ctx.fillStyle = MUTED; ctx.font = font(400, 20, SANS); ctx.textAlign = 'right'; ctx.fillText(row.cat, R, y + 56); ctx.textAlign = 'left';
        y += 80;
      } else {
        var bs2 = 30;
        while (bs2 > 16) { ctx.font = font(700, bs2, SERIF); if (ctx.measureText(row.brand).width <= MAXW - 260) break; bs2 -= 2; }
        ctx.fillStyle = INK; ctx.fillText(row.brand, X + 30, y + 36);
        ctx.fillStyle = MUTED; ctx.font = font(400, 19, SANS); ctx.textAlign = 'right'; ctx.fillText(row.cat, R, y + 34); ctx.textAlign = 'left';
        y += 58;
      }
    });
    y += 4; rule(y, LINE, 1.5); y += 14;

    // ④ 건네는 말
    ctx.fillStyle = RUST; ctx.font = font(500, 19, MONO); ctx.fillText('④ 건네는 말', X, y + 22);
    ctx.fillStyle = INK; ctx.font = font(600, 27, SERIF);
    var msgLines = wrap('“' + rx.cardMessage + '”', MAXW - 6).slice(0, 2);
    y = drawLines(msgLines, X, y + 64, 36);

    // 데이터 한 줄 (공간이 있으면)
    if (rx.insight && y + 34 < footerTop - 40) {
      rule(y + 28, LINE, 1.5, [4, 6]);
      ctx.fillStyle = RUST; ctx.font = font(500, 17, MONO); ctx.fillText('데이터 한 줄', X, y + 56);
      ctx.fillStyle = MUTED; ctx.font = font(400, 19, SANS);
      drawLines(wrap(rx.insight, MAXW).slice(0, 2), X, y + 84, 29);
    }

    // footer
    ctx.fillStyle = PAPER; ctx.fillRect(28, footerTop, W - 56, H - 28 - footerTop);
    ctx.strokeStyle = INK; ctx.lineWidth = 2; ctx.strokeRect(26, 26, W - 52, H - 52);
    ctx.strokeStyle = LINE; ctx.lineWidth = 1.5; ctx.setLineDash([7, 7]); ctx.strokeRect(40, footerTop, W - 80, H - 40 - footerTop); ctx.setLineDash([]);
    rule(footerTop, INK, 2);
    ctx.fillStyle = INK; ctx.font = font(500, 21, MONO);
    ctx.fillText('출처: GenRank.com · ' + data.meta.week + ' 주 측정', X, footerTop + 40);
    ctx.fillStyle = MUTED; ctx.font = font(400, 19, SANS);
    ctx.fillText('AI 6곳 언급 데이터 기반 · 품질·판매량 순위 아님 · 가격은 구매처 확인', X, footerTop + 72);
  }
})();
