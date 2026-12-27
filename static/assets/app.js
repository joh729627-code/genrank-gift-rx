/* 선물 실패 방지 처방전 · GiftRx — 홈 진단 마법사 + 결과 화면 + 주문 마감일 계산기 + 공유 카드(Canvas) */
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

  /* ─────────────────────────── 날짜·공휴일 유틸 ─────────────────────────── */
  // 관공서 공휴일(2027년 월력요항 · 대체공휴일 포함). 임시공휴일은 미반영.
  var HOLIDAYS = {
    '2026-12-25': '성탄절',
    '2027-01-01': '신정',
    '2027-02-06': '설날 연휴', '2027-02-07': '설날', '2027-02-08': '설날 연휴', '2027-02-09': '대체공휴일(설날)',
    '2027-03-01': '삼일절',
    '2027-05-01': '노동절', '2027-05-03': '대체공휴일(노동절)', '2027-05-05': '어린이날', '2027-05-13': '부처님오신날',
    '2027-06-06': '현충일',
    '2027-07-17': '제헌절', '2027-07-19': '대체공휴일(제헌절)',
    '2027-08-15': '광복절', '2027-08-16': '대체공휴일(광복절)',
    '2027-09-14': '추석 연휴', '2027-09-15': '추석', '2027-09-16': '추석 연휴',
    '2027-10-03': '개천절', '2027-10-04': '대체공휴일(개천절)', '2027-10-09': '한글날', '2027-10-11': '대체공휴일(한글날)',
    '2027-12-25': '성탄절', '2027-12-27': '대체공휴일(성탄절)'
  };
  var WD = ['일', '월', '화', '수', '목', '금', '토'];
  function pad2(n) { return (n < 10 ? '0' : '') + n; }
  function parseYmd(s) { var p = String(s).split('-'); return new Date(Number(p[0]), Number(p[1]) - 1, Number(p[2])); }
  function ymd(d) { return d.getFullYear() + '-' + pad2(d.getMonth() + 1) + '-' + pad2(d.getDate()); }
  function addDaysStr(s, n) { var d = parseYmd(s); d.setDate(d.getDate() + n); return ymd(d); }
  function dowOf(s) { return parseYmd(s).getDay(); }
  function todayYmd() { return ymd(new Date()); }
  function diffDays(a, b) { return Math.round((parseYmd(b) - parseYmd(a)) / 86400000); }
  function isBizDay(s) { var w = dowOf(s); return w !== 0 && w !== 6 && !HOLIDAYS[s]; }
  function bizMinus(s, n) {
    var cur = s, count = 0, skipped = [];
    while (count < n) {
      cur = addDaysStr(cur, -1);
      if (isBizDay(cur)) count++; else skipped.push(cur);
    }
    return { date: cur, skipped: skipped };
  }
  function fmtKo(s) { var d = parseYmd(s); return d.getFullYear() + '.' + pad2(d.getMonth() + 1) + '.' + pad2(d.getDate()) + ' (' + WD[d.getDay()] + ')'; }
  function fmtDot(s) { var d = parseYmd(s); return d.getFullYear() + '.' + pad2(d.getMonth() + 1) + '.' + pad2(d.getDate()); }

  /* ─────────────────────────── 부팅 ─────────────────────────── */
  document.addEventListener('DOMContentLoaded', function () {
    initCalcWidgets();
    initNotebook();
    renderDday();
    renderDdayBanner();
    initUnspokenStates();
    var page = document.body.getAttribute('data-page');
    if (page !== 'home' && page !== 'result' && page !== 'mine') return;
    fetch(DATA_URL).then(function (r) {
      if (!r.ok) throw new Error('HTTP ' + r.status);
      return r.json();
    }).then(function (d) {
      data = d;
      if (page === 'home') initHome();
      else if (page === 'result') initResult();
      else initMine();
      initCalcWidgets();
      initNotebook();
      renderDday();
      renderDdayBanner();
    }).catch(function () {
      if (page === 'result') {
        var root = $('#rx-root');
        if (root) root.innerHTML = '<div class="error-box"><h2>처방 데이터를 불러오지 못했습니다</h2><p>네트워크 연결을 확인한 뒤 새로고침해 주세요. 계속 안 되면 <a href="/">처방 받기 첫 화면</a>으로 돌아가 다시 시도해 주세요.</p></div>';
      }
      if (page === 'mine') {
        var mo = $('#mine-out');
        if (mo) mo.innerHTML = '<div class="error-box"><h2>지뢰 검사 데이터를 불러오지 못했습니다</h2><p>네트워크 연결을 확인한 뒤 새로고침해 주세요.</p></div>';
      }
      var msg = $('#wizard-msg');
      if (msg) msg.textContent = '데이터를 불러오지 못했습니다. 새로고침해 주세요.';
    });
  });

  /* ─────────────────────────── v4: 상태 화면 재현 (?state=empty|slow|error|linkfail) ─────────────────────────── */
  function initUnspokenStates() {
    if (document.body.getAttribute('data-page') !== 'unspoken') return;
    var qs = new URLSearchParams(location.search);
    var st = qs.get('state');
    if (!st) return;
    var map = { empty: 'us-state-empty', slow: 'us-state-slow', error: 'us-state-error', linkfail: 'us-state-linkfail' };
    if (!map[st]) return;
    var box = $('#' + map[st]);
    if (!box) return;
    var banner = $('#us-state-banner');
    var result = $('#us-result');
    document.body.classList.add('is-state-preview');
    if (banner) {
      banner.hidden = false;
      banner.innerHTML = '<span class="usb-tag">상태 화면 재현</span> 실제 장애가 아닙니다 · <code>?state=' + esc(st) + '</code> · <a href="' + location.pathname + '">정상 화면으로</a> · <a href="/status/">상태 목록</a>';
    }
    if (st === 'empty') {
      if (result) result.hidden = true;
      box.hidden = false;
    } else if (st === 'slow') {
      box.hidden = false;
      window.setTimeout(function () {
        box.hidden = true;
        if (banner) banner.innerHTML += ' <b>· 1.8초 지연 후 저장된 스냅샷으로 표시했습니다.</b>';
      }, 1800);
    } else if (st === 'error') {
      box.hidden = false;
    } else if (st === 'linkfail') {
      box.hidden = false;
      $all('details.us-ans-text').forEach(function (d) { d.open = true; });
    }
  }

  /* ─────────────────────────── 주문 마감일 계산기 (모든 페이지) ─────────────────────────── */
  function situationLeadFromSelect(sel) {
    if (sel && sel.selectedOptions && sel.selectedOptions[0]) {
      var o = sel.selectedOptions[0];
      return {
        min: Number(o.getAttribute('data-lead-min') || 3),
        max: Number(o.getAttribute('data-lead-max') || 5),
        slug: o.value, label: o.textContent.replace(/^\s+|\s+$/g, '')
      };
    }
    return { min: 3, max: 5, slug: '', label: '선물' };
  }

  function calcResultHtml(dateStr, L) {
    var today = todayYmd();
    var rec = bizMinus(dateStr, L.max);
    var late = bizMinus(dateStr, L.min);
    var dRec = diffDays(today, rec.date);
    var dLate = diffDays(today, late.date);
    var w = dowOf(dateStr);
    var warn = '';
    if (w === 0 || w === 6) warn = '<p class="co-warn">받는 날이 ' + WD[w] + '요일입니다 — 주말 전에 도착해야 하므로 미리 주문하세요.</p>';
    else if (HOLIDAYS[dateStr]) warn = '<p class="co-warn">받는 날이 공휴일(' + esc(HOLIDAYS[dateStr]) + ')입니다 — 그 전 영업일에 도착하게 주문하세요.</p>';
    var st;
    if (dLate < 0) st = '<p class="co-status is-over">늦어도 이 날(' + fmtKo(late.date) + ')도 지났어요 — 매장 픽업·빠른 배송으로 확인하세요.</p>';
    else if (dRec < 0) st = '<p class="co-status is-soon">권장일은 지났고, 늦어도 이 날까지는 <b>' + dLate + '일</b> 남았어요.</p>';
    else st = '<p class="co-status is-ok">오늘(' + fmtKo(today) + ') 기준 권장일까지 <b>D-' + dRec + '</b> · 아직 여유 있어요.</p>';
    // 건너뛴 날 정리
    var skipAll = rec.skipped.concat(late.skipped);
    var seen = {}, wk = 0, hol = [];
    skipAll.forEach(function (d) {
      if (seen[d]) return; seen[d] = 1;
      if (HOLIDAYS[d]) hol.push(fmtDot(d) + ' ' + HOLIDAYS[d]); else wk++;
    });
    var skipTxt = '주말 ' + wk + '일' + (hol.length ? ', 공휴일 ' + hol.length + '일(' + hol.join(' · ') + ')' : '');
    return '<div class="co-main">' +
      '<div class="co-date">' + fmtKo(dateStr) + '에 받는다면 — <b>' + esc(L.label) + '</b></div>' +
      '<div class="co-rows">' +
      '<div class="co-row is-rec"><span class="co-k">권장 주문일</span><span class="co-v">' + fmtKo(rec.date) + '</span><span class="co-d">받기 ' + L.max + '영업일 전</span></div>' +
      '<div class="co-row is-late"><span class="co-k">늦어도 이 날</span><span class="co-v">' + fmtKo(late.date) + '</span><span class="co-d">' + L.min + '영업일 전</span></div>' +
      '</div>' + warn + st +
      '<p class="co-skip">주말·공휴일 건너뜀: ' + esc(skipTxt) + '</p></div>';
  }

  function initCalcWidgets(root) {
    $all('[data-datecalc]', root || document).forEach(function (box) {
      if (box.getAttribute('data-dc-ready')) return;
      box.setAttribute('data-dc-ready', '1');
      var dateIn = $('[data-dc-date]', box);
      var sitSel = $('[data-dc-sit]', box);
      var out = $('[data-dc-out]', box);
      var saveBtn = $('[data-dc-save]', box);
      var icsBtn = $('[data-dc-ics]', box);
      if (dateIn && !dateIn.value) dateIn.value = addDaysStr(todayYmd(), 14);
      var curUrl = box.getAttribute('data-dc-url') || '';
      var curSit = box.getAttribute('data-dc-cur-sit') || '';
      function lead() { return situationLeadFromSelect(sitSel); }
      function targetUrl(L) { return (curUrl && L.slug === curSit) ? curUrl : calcRxUrl(L.slug); }
      function valid(v) { return /^\d{4}-\d{2}-\d{2}$/.test(v || ''); }
      function recalc() {
        var v = dateIn ? dateIn.value : '';
        if (!valid(v)) { if (out) out.innerHTML = '<p class="co-hint">받을 날짜를 고르면 주말·공휴일을 뺀 주문 마감일을 거꾸로 계산합니다.</p>'; return; }
        if (out) out.innerHTML = calcResultHtml(v, lead());
        box.setAttribute('data-dc-date-val', v);
      }
      if (dateIn) { dateIn.addEventListener('change', recalc); dateIn.addEventListener('input', recalc); }
      if (sitSel) sitSel.addEventListener('change', recalc);
      if (saveBtn) saveBtn.addEventListener('click', function () {
        var v = dateIn ? dateIn.value : '';
        if (!valid(v)) return;
        var L = lead();
        saveDateEntry({ date: v, slug: L.slug, label: L.label, url: targetUrl(L), ts: Date.now() });
        if (out) {
          var note = document.createElement('p');
          note.className = 'co-saved';
          note.textContent = '기념일로 저장했습니다 — D-day 목록에서 볼 수 있어요.';
          var old = $('.co-saved', out); if (old) old.remove();
          out.appendChild(note);
        }
      });
      if (icsBtn) icsBtn.addEventListener('click', function () {
        var v = dateIn ? dateIn.value : '';
        if (!valid(v)) return;
        var L = lead();
        var url = targetUrl(L);
        var desc = L.label + ' 선물 준비 — 2주 전 알림. 주문 마감일과 처방전을 확인하세요.\n처방전: ' + url;
        downloadIcs({ date: v, label: L.label, desc: desc, url: url });
        if (out) {
          var old = $('.co-saved', out); if (old) old.remove();
          var note = document.createElement('p');
          note.className = 'co-saved';
          note.textContent = '캘린더 파일(.ics)을 내려받았습니다 — 열면 기념일 2주 전 알림이 등록됩니다.';
          out.appendChild(note);
        }
      });
      recalc();
    });
  }

  function calcRxUrl(slug) {
    var base = location.origin;
    if (slug) return base + '/result/?s=' + encodeURIComponent(slug) + '&b=any&c=none';
    return base + '/';
  }

  /* ─────────────────────────── .ics 캘린더 파일 ─────────────────────────── */
  function utf8Len(s) { return encodeURIComponent(s).replace(/%[A-F\d]{2}/g, 'x').length; }
  function icsFold(line) {
    var res = [], cur = '', n = 0;
    for (var i = 0; i < line.length; i++) {
      var ch = line[i], b = utf8Len(ch);
      var limit = res.length ? 73 : 75;
      if (n + b > limit) { res.push(cur); cur = ' ' + ch; n = 1 + b; }
      else { cur += ch; n += b; }
    }
    res.push(cur);
    return res.join('\r\n');
  }
  function icsEsc(s) {
    return String(s).replace(/\\/g, '\\\\').replace(/;/g, '\\;').replace(/,/g, '\\,').replace(/\r?\n/g, '\\n');
  }
  function buildIcs(o) {
    var dtstamp = new Date().toISOString().replace(/[-:]/g, '').replace(/\.\d+Z$/, 'Z');
    var d = o.date.replace(/-/g, '');
    var end = addDaysStr(o.date, 1).replace(/-/g, '');
    var lines = [
      'BEGIN:VCALENDAR', 'VERSION:2.0', 'PRODID:-//Gift Rx//GenRank Gift Prescription//KO', 'CALSCALE:GREGORIAN', 'METHOD:PUBLISH',
      'BEGIN:VEVENT',
      'UID:giftrx-' + d + '-' + Math.random().toString(36).slice(2, 10) + '@genrank-gift-rx.pages.dev',
      'DTSTAMP:' + dtstamp,
      'DTSTART;VALUE=DATE:' + d,
      'DTEND;VALUE=DATE:' + end,
      'SUMMARY:' + icsEsc('D-14 · ' + o.label + ' 선물 주문 준비 (Gift Rx)'),
      'DESCRIPTION:' + icsEsc(o.desc + '\n출처: GenRank.com · 측정 주 ' + (data && data.meta ? data.meta.week : '2026-12-20')),
      'URL:' + o.url,
      'BEGIN:VALARM', 'ACTION:DISPLAY', 'TRIGGER:-P14D',
      'DESCRIPTION:' + icsEsc(o.label + ' 2주 전 — 선물 주문 마감일과 처방전을 확인하세요'),
      'END:VALARM',
      'END:VEVENT', 'END:VCALENDAR'
    ];
    return lines.map(icsFold).join('\r\n') + '\r\n';
  }
  function downloadIcs(o) {
    var blob = new Blob([buildIcs(o)], { type: 'text/calendar;charset=utf-8' });
    var a = document.createElement('a');
    a.href = URL.createObjectURL(blob);
    a.download = 'giftrx-anniversary-' + o.date + '.ics';
    document.body.appendChild(a); a.click(); a.remove();
    setTimeout(function () { URL.revokeObjectURL(a.href); }, 4000);
  }

  /* ─────────────────────── 기념일 수첩 · D-day · 상단 배너 (localStorage) ─────────────────────── */
  var DKEY = 'giftrx:dates';      // v2 레거시(마이그레이션 후 비움)
  var PKEY = 'giftrx:people';     // v3: 별명·기념일·취향 메모·지난 선물
  function loadPeople() {
    var list = [];
    try { list = JSON.parse(localStorage.getItem(PKEY) || '[]'); } catch (e) { list = []; }
    if (!Array.isArray(list)) list = [];
    try {
      var legacy = JSON.parse(localStorage.getItem(DKEY) || '[]');
      if (Array.isArray(legacy) && legacy.length) {
        legacy.forEach(function (x) {
          var id = 'p_' + (x.date || '') + '_' + (x.slug || '');
          if (!list.some(function (p) { return p.id === id; })) {
            list.push({ id: id, nickname: '', date: x.date || '', slug: x.slug || '', label: x.label || '', memo: '', past: [], url: x.url || '', ts: x.ts || Date.now() });
          }
        });
        localStorage.setItem(DKEY, '[]');
        localStorage.setItem(PKEY, JSON.stringify(list));
      }
    } catch (e) {}
    return list;
  }
  function savePeople(list) { try { localStorage.setItem(PKEY, JSON.stringify(list.slice(0, 30))); } catch (e) {} }
  function sitLabelOf(slug) {
    if (!slug) return '';
    var sel = document.querySelector('[data-nb-sit], [data-dc-sit]');
    if (sel) {
      var opt = sel.querySelector('option[value="' + slug + '"]');
      if (opt) return opt.textContent.replace(/^.*·\s*/, '').trim();
    }
    if (data && data.situations) {
      var s = data.situations.filter(function (x) { return x.slug === slug; })[0];
      if (s) return s.cardName;
    }
    return '';
  }
  function saveDateEntry(e) {
    var list = loadPeople();
    var id = 'p_' + e.date + '_' + (e.slug || '');
    var found = null;
    for (var i = 0; i < list.length; i++) if (list[i].id === id) { found = list[i]; break; }
    if (found) {
      found.ts = Date.now();
      if (e.url) found.url = e.url;
      if (!found.label && e.label) found.label = e.label;
    } else {
      list.unshift({ id: id, nickname: '', date: e.date, slug: e.slug || '', label: e.label || '', memo: '', past: [], url: e.url || '', ts: Date.now() });
    }
    savePeople(list);
    renderDday(); renderDdayBanner(); renderNotebook();
  }
  function removePersonById(id) {
    savePeople(loadPeople().filter(function (x) { return x.id !== id; }));
    renderDday(); renderDdayBanner(); renderNotebook();
  }
  function ddayBadge(d) { return d === 0 ? 'D-DAY' : (d > 0 ? 'D-' + d : 'D+' + (-d)); }

  function renderDday() {
    var boxes = $all('#dday-box');
    if (!boxes.length) return;
    var list = loadPeople().filter(function (p) { return /^\d{4}-\d{2}-\d{2}$/.test(p.date || ''); })
      .slice().sort(function (a, b) { return a.date < b.date ? -1 : 1; });
    var today = todayYmd();
    boxes.forEach(function (box) {
      if (!list.length) { box.hidden = true; return; }
      box.hidden = false;
      var ul = $('ul', box);
      if (!ul) return;
      ul.innerHTML = list.map(function (r) {
        var d = diffDays(today, r.date);
        var badge = ddayBadge(d);
        var cls = d < 0 ? ' is-past' : (d <= 14 ? ' is-soon' : '');
        var href = r.url || calcRxUrl(r.slug);
        var nm = r.nickname || r.label || sitLabelOf(r.slug) || '기념일';
        var extra = (r.past && r.past.length) ? ' · 지난 선물 ' + r.past.join(', ') : '';
        return '<li class="dd' + cls + '"><span class="dd-b">' + badge + '</span>' +
          '<a href="' + esc(href) + '">' + esc(nm) + ' · ' + esc(r.date) + esc(extra) + '</a>' +
          '<button type="button" class="dd-x" data-dd-del="' + esc(r.id) + '" aria-label="지우기">×</button></li>';
      }).join('');
      $all('[data-dd-del]', box).forEach(function (btn) {
        btn.addEventListener('click', function () { removePersonById(btn.getAttribute('data-dd-del')); });
      });
    });
  }

  function renderDdayBanner() {
    var el = document.getElementById('dday-banner');
    if (!el) return;
    var list = loadPeople().filter(function (p) { return /^\d{4}-\d{2}-\d{2}$/.test(p.date || ''); });
    if (!list.length) { el.hidden = true; el.innerHTML = ''; return; }
    var today = todayYmd();
    var up = list.map(function (p) { return { p: p, d: diffDays(today, p.date) }; })
      .filter(function (x) { return x.d >= 0; })
      .sort(function (a, b) { return a.d - b.d; });
    if (!up.length) { el.hidden = true; el.innerHTML = ''; return; }
    var x = up[0], p = x.p;
    var badge = ddayBadge(x.d);
    var name = p.nickname || p.label || sitLabelOf(p.slug) || '기념일';
    var hasPast = p.past && p.past.length;
    var head = hasPast ? (badge + ' · 작년 선물과 겹치지 않게') : (badge + ' · ' + name + ' 선물 준비');
    var sub = name + ' · ' + p.date + (hasPast ? ' · 지난 선물: ' + p.past.join(', ') : '');
    var href = p.url || calcRxUrl(p.slug);
    el.hidden = false;
    el.innerHTML = '<a class="ddb-link" href="' + esc(href) + '"><b class="ddb-head">' + esc(head) + '</b>' +
      '<span class="ddb-sub">' + esc(sub) + ' → 처방 보기</span></a>';
  }

  /* ─────────────────────── 내 기념일 수첩 UI (홈) ─────────────────────── */
  function initNotebook() {
    var box = document.querySelector('[data-notebook]');
    if (!box || box.getAttribute('data-nb-ready')) return;
    box.setAttribute('data-nb-ready', '1');
    var form = $('[data-nb-form]', box);
    var dateIn = $('[data-nb-date]', box);
    if (dateIn && !dateIn.value) dateIn.value = addDaysStr(todayYmd(), 14);
    if (form) form.addEventListener('submit', function (e) {
      e.preventDefault();
      var nick = ($('[data-nb-nickname]', box).value || '').trim();
      var date = dateIn ? dateIn.value : '';
      var sitSel = $('[data-nb-sit]', box);
      var slug = sitSel ? sitSel.value : '';
      var memo = ($('[data-nb-memo]', box).value || '').trim();
      var pastRaw = ($('[data-nb-past]', box).value || '').trim();
      var msg = $('[data-nb-msg]', box);
      if (!/^\d{4}-\d{2}-\d{2}$/.test(date || '')) { if (msg) msg.textContent = '기념일 날짜를 골라 주세요.'; return; }
      var past = pastRaw ? pastRaw.split(/[,，\n]/).map(function (s) { return s.trim(); }).filter(Boolean).slice(0, 8) : [];
      var label = sitLabelOf(slug);
      var id = 'p_' + date + '_' + slug;
      var list = loadPeople();
      var rec = { id: id, nickname: nick, date: date, slug: slug, label: label, memo: memo, past: past, url: calcRxUrl(slug), ts: Date.now() };
      var idx = -1;
      for (var i = 0; i < list.length; i++) if (list[i].id === id) { idx = i; break; }
      if (idx >= 0) list[idx] = rec; else list.unshift(rec);
      savePeople(list);
      if (msg) msg.textContent = '수첩에 저장했습니다 — 화면 상단과 D-day 목록에 표시됩니다.';
      renderDday(); renderDdayBanner(); renderNotebook();
    });
    var clearBtn = $('[data-nb-clear]', box);
    if (clearBtn) clearBtn.addEventListener('click', function () {
      if (clearBtn.getAttribute('data-armed') !== '1') {
        clearBtn.setAttribute('data-armed', '1');
        clearBtn.textContent = '정말 전체 초기화할까요? 한 번 더 누르세요';
        return;
      }
      clearBtn.removeAttribute('data-armed');
      clearBtn.textContent = '전체 초기화';
      savePeople([]);
      var msg = $('[data-nb-msg]', box);
      if (msg) msg.textContent = '수첩을 비웠습니다.';
      renderDday(); renderDdayBanner(); renderNotebook();
    });
    renderNotebook();
  }

  function renderNotebook() {
    var box = document.querySelector('[data-notebook]');
    if (!box) return;
    var list = loadPeople().filter(function (p) { return /^\d{4}-\d{2}-\d{2}$/.test(p.date || ''); })
      .slice().sort(function (a, b) { return a.date < b.date ? -1 : 1; });
    var ul = $('[data-nb-list]', box);
    var clearBtn = $('[data-nb-clear]', box);
    if (clearBtn) clearBtn.hidden = !list.length;
    if (!ul) return;
    if (!list.length) {
      ul.innerHTML = '<li class="nb-empty">아직 저장한 기념일이 없습니다. 위에서 별명·기념일·취향 메모·지난 선물을 넣어 저장해 보세요 — 이 브라우저에만 남습니다.</li>';
      return;
    }
    var today = todayYmd();
    ul.innerHTML = list.map(function (p) {
      var d = diffDays(today, p.date);
      var cls = d < 0 ? ' is-past' : (d <= 14 ? ' is-soon' : '');
      var nm = p.nickname || p.label || sitLabelOf(p.slug) || '기념일';
      var sit = sitLabelOf(p.slug);
      var past = (p.past || []).map(function (g) { return '<span class="nb-past-chip">' + esc(g) + '</span>'; }).join('');
      return '<li class="nb-item' + cls + '">' +
        '<span class="nb-badge">' + ddayBadge(d) + '</span>' +
        '<div class="nb-main">' +
        '<div class="nb-name"><b>' + esc(nm) + '</b><span class="nb-date">' + esc(p.date) + '</span>' + (sit ? '<span class="nb-sit">' + esc(sit) + '</span>' : '') + '</div>' +
        (p.memo ? '<p class="nb-memo"><span class="nb-k">취향 메모</span>' + esc(p.memo) + '</p>' : '') +
        (past ? '<div class="nb-past"><span class="nb-k">지난 선물</span>' + past + '</div>' : '') +
        '<div class="nb-links"><a class="link-more" href="' + esc(p.url || calcRxUrl(p.slug)) + '">처방 보기 →</a>' +
        '<button type="button" class="nb-del" data-nb-del="' + esc(p.id) + '">삭제</button></div>' +
        '</div></li>';
    }).join('');
    $all('[data-nb-del]', ul).forEach(function (btn) {
      btn.addEventListener('click', function () { removePersonById(btn.getAttribute('data-nb-del')); });
    });
  }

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
    var msg = $('#wizard-msg');
    var legalHint = $('[data-legal-hint]', wizard);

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
      if (legalHint) legalHint.hidden = (id !== 'colleagues');
      renderSituations(id);
      show(2);
    }
    function chooseSituation(slug) { sel.situation = slug; show(3); }
    function chooseBudget(id) { sel.budget = id; show(4); }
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
        if (legalHint) legalHint.hidden = (sit.persona !== 'colleagues');
        renderSituations(sit.persona);
        $all('[data-situation]', sitBox).forEach(function (b) {
          if (b.getAttribute('data-situation') === sit.slug) b.setAttribute('aria-pressed', 'true');
        });
        show(3);
      }
    }
    // 홈 계산기의 상황 선택을 첫 상황으로 맞춰 두기 (이미 빌드된 select가 있으면 그대로)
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
    document.title = rx.diagnosisSub + ' 선물 처방전 ' + rx.code + ' · 선물 실패 방지 처방전 · GiftRx';
    var metaDesc = document.querySelector('meta[name="description"]');
    if (metaDesc) metaDesc.setAttribute('content', rx.diagnosis + ' ' + rx.diagnosisSub + ' — 실패 위험 판정, 피해야 할 선물 금지 목록, AI 6곳 언급 데이터 기반 선물 3안, 주문 마감일 계산기, 건네는 말. 출처: GenRank.com (2026-12-20 주).');

    root.innerHTML = renderResult(rx, sit, persona);
    bindResult(root, rx);
    initCalcWidgets(root);
    drawShareCard($('#share-canvas'), rx, data);
    saveRecent(rx);
    renderRecent();
    renderDday();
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
  function budgetWords(bId) {
    return ({ 'under3': '3만원 이하', '3-5': '3~5만원', '5-10': '5~10만원', '10-20': '10~20만원', 'over20': '20만원 이상' })[bId] || '';
  }
  function naverShopUrl(q) { return 'https://search.shopping.naver.com/search/all?query=' + encodeURIComponent(q); }
  function coupangUrl(q) { return 'https://www.coupang.com/np/search?q=' + encodeURIComponent(q); }

  function renderVerdict(rx) {
    var r = rx.risk;
    var pts = r.points.map(function (p) {
      return '<li><span class="vp-k">' + esc(p.k) + '</span><span class="vp-v">' + esc(p.v) + '</span></li>';
    }).join('');
    return '<div class="verdict is-' + r.level + '">' +
      '<div class="verdict-gauge"><span class="vg-l">실패 위험</span><span class="vg-v">' + esc(r.label) + '</span><span class="vg-s">' + r.score + '<small>/100</small></span></div>' +
      '<div class="verdict-body"><p class="verdict-advice">' + esc(r.advice) + '</p><ul class="verdict-points">' + pts + '</ul>' +
      '<p class="verdict-foot">걱정 유형·예산 불확실성·금지 품목 위험 태그로 계산한 참고 지수입니다(규칙 기반 · 서비스 자체 판단).</p></div></div>';
  }

  function renderLegal(rx) {
    var L = rx.legal || (data && data.legal);
    if (!L) return '';
    return '<aside class="legal-box" aria-label="청탁금지법 기준 안내">' +
      '<div class="lb-head"><span class="lb-tag">' + esc(L.name) + ' 기준</span><b>은사·직장동료 선물 — 직무 관련 공직자등에게는 금액 한도가 있습니다</b></div>' +
      '<ul class="lb-list">' +
      '<li><b>선물: ' + esc(L.gift.replace('선물 1회 ', '')) + '</b> (일반 물품·용역상품권)</li>' +
      '<li>' + esc(L.agri) + '</li><li>' + esc(L.meal) + '</li><li>' + esc(L.condolence) + '</li>' +
      '<li>' + esc(L.excluded) + '</li><li>' + esc(L.non_duty) + '</li>' +
      '</ul>' +
      '<p class="lb-note">' + esc(L.note) + ' (' + esc(L.asof) + ') · <a href="' + esc(encodeURI(L.url)) + '" target="_blank" rel="noopener">시행령 별표 1 보기</a></p>' +
      '</aside>';
  }

  function renderSets(rx) {
    return rx.sets.map(function (set) {
      var items = set.items.map(function (it) {
        var cat = data.cats[it.cat];
        var brand = data.brands[it.brand];
        var alt = it.alt ? data.brands[it.alt] : null;
        var ev = it.ev.map(function (e) { return '<li>' + esc(e.text) + '</li>'; }).join('');
        var qEv = it.ev.filter(function (e) { return e.k === 'q' && e.slug; })[0];
        var qSlug = it.qslug || (qEv ? qEv.slug : null);
        var qLink = qSlug ? '<a href="' + qUrl(qSlug) + '" target="_blank" rel="noopener">질문 페이지</a>' : '';
        var surf = it.surf;
        var badgeN = surf ? 'AI 6곳 중 <b>' + surf + '곳</b> 언급' : 'AI 6곳 언급 데이터';
        var badge = '<div class="gr-badge" data-surf="' + (surf == null ? '' : surf) + '"><span class="gr-badge-n">' + badgeN + '</span>' +
          '<span class="gr-badge-meta">측정 주 ' + esc(data.meta.week) + '</span>' +
          '<span class="gr-badge-src">출처 <a href="' + GENRANK + '" target="_blank" rel="noopener">GenRank.com</a></span></div>';
        return '<div class="rx-item">' +
          '<div class="rx-item-cat"><span>' + esc(cat.name) + '</span><span>·</span><span>' + esc(cat.total) + '개 브랜드 중 상위</span></div>' +
          '<div class="rx-item-brand"><a href="/brand/' + esc(brand.slug) + '/">' + esc(brand.name) + '</a></div>' +
          badge +
          '<p class="rx-item-why">' + esc(it.why) + '</p>' +
          '<ul class="ev-list">' + ev + '</ul>' +
          '<div class="ev-blocks">' +
          '<div class="ev-block is-fit"><span class="eb-k">맞는 이유</span><p class="eb-v">' + esc(it.fitWhy || '') + '</p></div>' +
          '<div class="ev-block is-avoid"><span class="eb-k">피해야 할 경우</span><p class="eb-v">' + esc(it.avoidIf || '') + '</p></div>' +
          '<div class="ev-block is-check"><span class="eb-k">실패 방지 체크</span><p class="eb-v">' + esc(it.failCheck || '') + '</p></div>' +
          '</div>' +
          '<div class="ev-links gr-links"><span class="ev-k">GenRank.com 원문</span>' +
          '<a href="' + brandUrl(brand.slug) + '" target="_blank" rel="noopener">' + esc(brand.name) + ' 브랜드 페이지</a>' +
          '<a href="' + catUrl(it.cat) + '" target="_blank" rel="noopener">' + esc(cat.name) + ' 카테고리 페이지</a>' + qLink + '</div>' +
          '<div class="ev-links site-links"><span class="ev-k">이 사이트</span><a href="/c/' + esc(it.cat) + '/">카테고리 처방</a><a href="/brand/' + esc(brand.slug) + '/">브랜드 상세</a></div>' +
          (alt ? '<div class="alt-line"><span class="alt-k">다른 브랜드</span><a href="/brand/' + esc(alt.slug) + '/">' + esc(alt.name) + '</a><span class="muted">같은 카테고리의 다른 선택</span></div>' : '') +
          '</div>';
      }).join('');
      var bq = (set.budgetQs || []).map(function (q) { return '<span class="bq">‘' + esc(q.text) + '’ 질문 근거</span>'; }).join('');
      var legal = set.legal ? '<span class="legal-pill is-' + set.legal.level + '">' + esc(set.legal.label) + '</span>' : '';
      return '<article class="rx-set">' +
        '<div class="rx-set-top"><span class="set-no">안 ' + set.no + '</span><h3 class="set-label">' + esc(set.label) + '</h3>' +
        '<span class="set-sub">' + esc(set.sub) + '</span>' +
        '<span class="set-tags">' + legal + '<span class="badge is-' + set.budget.level + '">' + levelLabel(set.budget.level) + '</span></span></div>' +
        '<div class="rx-set-body">' + items +
        '<div class="set-budget"><span>' + esc(set.budget.text) + '</span>' + bq + '</div>' +
        '</div></article>';
    }).join('');
  }

  function calcBoxHtml(rx) {
    var opts = data.situations.map(function (s) {
      return '<option value="' + esc(s.slug) + '" data-lead-min="' + s.lead[0] + '" data-lead-max="' + s.lead[1] + '"' +
        (s.slug === rx.s ? ' selected' : '') + '>' + esc(s.cardName) + '</option>';
    }).join('');
    return '<div class="calc-box" data-datecalc data-dc-url="' + esc(location.origin + location.pathname + location.search) + '" data-dc-cur-sit="' + esc(rx.s) + '">' +
      '<div class="calc-inputs">' +
      '<label class="ci"><span class="ci-k">받을 날짜</span><input type="date" data-dc-date min="2026-12-26" max="2027-12-31"></label>' +
      '<label class="ci"><span class="ci-k">상황</span><select data-dc-sit>' + opts + '</select></label>' +
      '<div class="calc-actions"><button type="button" class="btn btn-sm" data-dc-save>기념일로 저장 (D-day)</button>' +
      '<button type="button" class="btn-ghost btn-sm" data-dc-ics>캘린더 알림 .ics (2주 전)</button></div>' +
      '</div>' +
      '<div class="calc-out" data-dc-out aria-live="polite"><p class="co-hint">받을 날짜를 고르면 주말·공휴일을 뺀 주문 마감일을 거꾸로 계산합니다.</p></div>' +
      '<p class="calc-note">공휴일은 관공서 공휴일(2027년 월력요항, 대체휴일 포함) 기준 · 임시공휴일과 택배사 사정은 반영되지 않습니다.</p>' +
      '</div>';
  }

  function pastNote(rx) {
    var list = loadPeople().filter(function (p) { return p.slug === rx.s && p.past && p.past.length; });
    if (!list.length) return '';
    var items = list.map(function (p) {
      return esc(p.nickname || p.label || '기념일') + ': ' + esc(p.past.join(', '));
    }).join(' / ');
    return '<div class="past-note"><b>기념일 수첩</b> 작년 선물과 겹치지 않게 — ' + items + ' <a href="/#notebook">수첩 보기 →</a></div>';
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
      var tags = (a.tagLabels || []).map(function (t) { return '<span class="av-tag">' + esc(t) + '</span>'; }).join('');
      var dataLine = a.top ? '<span class="av-data">GenRank: 이 카테고리 1위 ' + esc(a.top.name) + ' · 4주 언급률 ' + a.top.inc + '% · ' + esc(a.total) + '개 브랜드</span>' : '';
      return '<li><span class="av-n">' + (i + 1 < 10 ? '0' + (i + 1) : i + 1) + '</span><div>' +
        '<div class="av-name">' + esc(a.name) + '</div>' +
        '<p class="av-reason">' + esc(a.reason) + '</p>' +
        '<div class="av-ev"><span class="av-rule">규칙 근거</span>' + tags + dataLine + '</div>' +
        '<div class="av-meta"><span>참고 가격대 ' + esc(a.guide) + ' · 구매처 확인</span>' +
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

    var shopRows = [];
    rx.sets.forEach(function (st) {
      st.items.forEach(function (it) {
        var brand = data.brands[it.brand].name, cat = data.cats[it.cat].name;
        var query = [brand, cat, budgetWords(rx.b), '선물'].filter(Boolean).join(' ');
        shopRows.push('<li><span class="sl-set">안 ' + st.no + '</span><b>' + esc(brand) + '</b> <span class="muted small">' + esc(cat) + '</span>' +
          '<span class="shop-links"><a href="' + naverShopUrl(query) + '" target="_blank" rel="noopener">네이버 쇼핑 검색</a>' +
          '<a href="' + coupangUrl(query) + '" target="_blank" rel="noopener">쿠팡 검색</a></span></li>');
      });
    });
    var firstItem = rx.sets[0].items[0];
    var dockQuery = [data.brands[firstItem.brand].name, data.cats[firstItem.cat].name, budgetWords(rx.b), '선물'].filter(Boolean).join(' ');
    var models = data.meta.models.map(function (m) { return m.name; }).join(' · ');

    return '' +
      '<header class="rx-head">' +
      '<div class="rx-code"><span>처방전 <span class="code">' + esc(rx.code) + '</span></span><span>측정 주 ' + esc(data.meta.week) + '</span><span>출처: <a href="' + GENRANK + '" target="_blank" rel="noopener">GenRank.com</a></span></div>' +
      '<h1 class="rx-diag">' + esc(rx.diagnosis) + '</h1>' +
      '<p class="rx-sub">' + esc(rx.diagnosisSub) + (sit ? ' — ' + esc(sit.note || '') : '') + '</p>' +
      '<div class="switcher">' +
      '<div class="pill-row"><span class="pill-label">예산</span>' + budgetPills + '</div>' +
      '<div class="pill-row"><span class="pill-label">걱정</span>' + concernPills + '</div>' +
      '</div>' +
      (rx.widened ? '<div class="widened"><b>안내</b>' + esc(rx.widenedNote) + '</div>' : '') +
      pastNote(rx) +
      '</header>' +

      '<section class="sec" id="verdict"><div class="sec-head"><span class="sec-no">①</span><h2>실패 위험 판정</h2><span class="sec-aside">규칙 기반 · GenRank 데이터 대조</span></div>' +
      renderVerdict(rx) + '</section>' +

      (rx.legal ? renderLegal(rx) : '') +

      '<section class="sec" id="avoid"><div class="sec-head"><span class="sec-no">②</span><h2>피해야 할 선물 — 금지 목록</h2><span class="sec-aside">' + esc(rx.avoidTitle) + '</span></div>' +
      '<p class="sec-intro">' + esc(rx.avoidHelp) + ' 아래 이유는 이 서비스의 선물 판단 기준이며, 가격대는 참고용 가이드입니다.</p>' +
      '<ol class="avoid-list">' + avoid + '</ol></section>' +

      '<section class="sec" id="sets"><div class="sec-head"><span class="sec-no">③</span><h2>안전한 처방 대안 3안</h2><span class="sec-aside">AI 6곳 언급 데이터 · ' + esc(data.meta.week) + ' 주</span></div>' +
      '<p class="sec-intro">GenRank 주간 지수에서 각 카테고리 상위 3곳 안에 오른 브랜드 중, 이 상황·예산·걱정에 맞는 쪽을 골라 조합했습니다. 카드마다 ‘AI 6곳 중 몇 곳이 언급했는지 · 측정 주 · 출처 GenRank.com’과 브랜드·카테고리·질문 페이지 직접 링크를 붙였습니다. 순위는 ‘AI 6곳이 같은 질문에 답할 때 가장 많이 언급한 브랜드’를 뜻하며, 제품 품질이나 판매량 순위가 아닙니다.</p>' +
      '<div class="rx-sets">' + renderSets(rx) + '</div>' +
      '<div class="insight"><b>데이터 한 줄</b>' + esc(rx.insight) + '</div></section>' +

      '<section class="sec" id="message"><div class="sec-head"><span class="sec-no">④</span><h2>건네는 말</h2><span class="sec-aside">카드에 이렇게 적어 보세요</span></div>' +
      '<div class="card-msg"><div class="cm-label">' + esc(rx.diagnosisSub) + '</div><blockquote>' + esc(rx.cardMessage) + '</blockquote>' +
      '<p class="cm-foot">문구는 예시입니다. 받는 분과의 관계에 맞게 한 줄만 바꿔도 좋습니다.</p></div></section>' +

      '<section class="sec calc-sec" id="datecalc"><div class="sec-head"><span class="sec-no">⑤</span><h2>주문 마감일 · 캘린더 알림 · D-day</h2><span class="sec-aside">주말·공휴일 제외 · 영업일 기준</span></div>' +
      '<p class="sec-intro">받을 날짜를 넣으면 이 상황의 주문 여유(' + esc(sit ? sit.timing : '3~5일 전') + ')를 반영해 주말·공휴일을 뺀 <b>권장 주문일</b>과 <b>늦어도 이 날</b>을 계산합니다. 기념일은 브라우저에 D-day로 저장되고, <b>.ics</b> 캘린더 파일은 기념일 2주 전 알림과 지금 이 처방전 링크를 담아 내려받습니다.</p>' +
      calcBoxHtml(rx) +
      '<div class="recent-box dday-box" id="dday-box" hidden><h3>다가오는 기념일 (D-day)</h3><ul></ul></div>' +
      '</section>' +

      '<section class="sec" id="checklist"><div class="sec-head"><span class="sec-no">⑥</span><h2>구매 전 체크리스트</h2><span class="sec-aside">' + rx.checklist.length + '개 항목</span></div>' +
      '<ul class="check-list">' + check + '</ul>' +
      '<p class="check-foot">체크 상태는 이 브라우저에만 저장됩니다. 최종 가격은 구매처에서 확인하세요.</p></section>' +

      '<section class="sec" id="share"><div class="sec-head"><span class="sec-no">⑦</span><h2>내 선물 처방전 저장 · 공유 · 다음 행동</h2></div>' +
      '<div class="share"><canvas id="share-canvas" width="1080" height="1350" aria-label="내 선물 처방전 이미지 미리보기"></canvas>' +
      '<div><h3>한 장으로 캡처해 두세요</h3>' +
      '<p>진단 한 줄, 피해야 할 선물, 3안, 건네는 말을 한 장에 담은 <b>내 선물 처방전</b>입니다. 이미지로 저장해 쇼핑할 때 보거나, 결과 링크를 그대로 보내도 같은 처방전이 열립니다.</p>' +
      '<div class="actions"><button type="button" class="btn" id="btn-save">이미지 저장 (PNG)</button><button type="button" class="btn-ghost" id="btn-copy">결과 링크 복사</button><button type="button" class="btn-ghost" id="btn-copy-text">처방전 텍스트 복사</button><button type="button" class="btn-ghost" id="btn-share" hidden>공유하기</button></div>' +
      '<div class="share-status" id="share-status" role="status"></div>' +
      '<p class="tips">링크에는 지금 고른 조건이 담겨 있어, 받는 사람도 같은 처방전을 볼 수 있습니다. 이 이미지에는 “출처: GenRank.com · ' + esc(data.meta.week) + ' 주 측정”이 함께 표시됩니다.</p>' +
      '</div></div>' +

      '<div class="next-actions" aria-label="다음 행동 3종">' +
      '<h3 class="na-title">다음 행동</h3>' +
      '<div class="na-grid">' +
      '<button type="button" class="na-btn" id="na-copy"><span class="na-n">①</span><b>처방전 텍스트·링크 복사·공유</b><span class="na-d">진단·금지 목록·3안·건네는 말을 한 번에</span></button>' +
      '<a class="na-btn" href="' + naverShopUrl(dockQuery) + '" target="_blank" rel="noopener"><span class="na-n">②</span><b>예산 맞는 쇼핑 검색</b><span class="na-d">네이버 쇼핑 · 쿠팡에서 ‘' + esc(data.brands[firstItem.brand].name) + '’ 찾기</span></a>' +
      '<a class="na-btn" href="/#diagnose"><span class="na-n">③</span><b>다른 상황 다시 진단</b><span class="na-d">받는 분·상황·예산 바꿔 새 처방전</span></a>' +
      '</div>' +
      '<div class="shop-box"><h4>3안 브랜드 쇼핑 검색 링크 <span class="muted small">가격은 구매처에서 확인 · 예산 키워드 포함 검색</span></h4><ul class="shop-list">' + shopRows.join('') + '</ul></div>' +
      '<div class="recent-box" id="recent-box" hidden><h3>최근 처방전 다시 보기</h3><ul></ul></div>' +
      '</div></section>' +

      '<section class="sec" id="evidence"><div class="sec-head"><span class="sec-no">⑧</span><h2>이 처방의 근거</h2><span class="sec-aside">소비자 질문 원문 · ' + esc(data.meta.week) + ' 주 active 질문만 사용</span></div>' +
      '<ul class="q-list">' + qrows + '</ul>' +
      '<div class="source"><div class="src-line">출처: <a href="' + GENRANK + '" target="_blank" rel="noopener">GenRank.com</a> · 측정 주 ' + esc(data.meta.week) + ' (한국 지수, 방법론 v' + esc(data.meta.methodology) + ') · 스냅샷 생성 ' + esc(String(data.meta.generatedAt || '').slice(0, 10)) + '</div>' +
      '<p>이 처방전은 GenRank.com 한국 지수 스냅샷(2026-12-20 주)에서 카테고리·브랜드·질문 데이터를 읽어 만들었습니다. 지난 시즌(retired) 질문은 쓰지 않았습니다.</p>' +
      '<p>GenRank 순위는 AI 6곳에 같은 질문을 했을 때 답변에 가장 많이 언급된 브랜드를 센 것이며, 제품의 품질·판매량 순위가 아니고 GenRank.com의 보증이나 후원을 받지 않습니다. 가격대 가이드·피해야 할 선물·체크리스트·건네는 말은 이 서비스가 만든 참고 정보입니다.</p>' +
      '<div class="models">측정 표면 6곳: ' + esc(models) + '</div></div></section>' +

      '<nav class="action-dock" aria-label="다음 행동 3종 고정 버튼">' +
      '<button type="button" class="dock-btn is-primary" id="dock-copy">① 처방전 복사·공유</button>' +
      '<a class="dock-btn" id="dock-shop" href="' + naverShopUrl(dockQuery) + '" target="_blank" rel="noopener">② 쇼핑 검색</a>' +
      '<a class="dock-btn" id="dock-again" href="/#diagnose">③ 다시 진단</a>' +
      '</nav>' +
      '<div class="dock-toast" id="dock-toast" role="status" aria-live="polite"></div>';
  }

  function saveRecent(rx) {
    try {
      var recent = JSON.parse(localStorage.getItem('giftrx:recent') || '[]');
      recent = recent.filter(function (r) { return !(r.s === rx.s && r.b === rx.b && r.c === rx.c); });
      recent.unshift({ s: rx.s, b: rx.b, c: rx.c, ts: Date.now() });
      localStorage.setItem('giftrx:recent', JSON.stringify(recent.slice(0, 8)));
    } catch (e) {}
  }

  function rxText(rx) {
    var lines = [];
    lines.push('[선물 실패 방지 처방전 · GiftRx ' + rx.code + '] ' + rx.diagnosisSub);
    lines.push('① 진단: ' + rx.diagnosis);
    lines.push('실패 위험 판정: ' + rx.risk.label + ' (' + rx.risk.score + '/100) — ' + rx.risk.advice);
    lines.push('② 피해야 할 선물: ' + rx.avoid.map(function (a) { return a.name; }).join(', '));
    lines.push('③ 대안 3안:');
    rx.sets.forEach(function (st) {
      lines.push(' - 안 ' + st.no + ' ' + st.label + ': ' + st.items.map(function (it) {
        return data.brands[it.brand].name + ' (' + data.cats[it.cat].name + ')';
      }).join(' + '));
    });
    lines.push('④ 건네는 말: “' + rx.cardMessage + '”');
    lines.push('측정 주 ' + data.meta.week + ' · 출처 GenRank.com · AI 6곳 언급 데이터');
    lines.push(location.href);
    return lines.join('\n');
  }

  function fallbackCopy(t) {
    var ta = document.createElement('textarea');
    ta.value = t; ta.style.position = 'fixed'; ta.style.opacity = '0';
    document.body.appendChild(ta); ta.select();
    var ok = false;
    try { ok = document.execCommand('copy'); } catch (e) { ok = false; }
    ta.remove();
    return ok;
  }
  function copyText(t) {
    return new Promise(function (resolve) {
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(t).then(function () { resolve(true); }, function () { resolve(fallbackCopy(t)); });
      } else { resolve(fallbackCopy(t)); }
    });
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
    var toast = $('#dock-toast', root);
    var toastTimer = null;
    function say(t) { if (status) status.textContent = t; }
    function sayToast(t) {
      if (!toast) return;
      toast.textContent = t; toast.classList.add('is-on');
      if (toastTimer) clearTimeout(toastTimer);
      toastTimer = setTimeout(function () { toast.classList.remove('is-on'); }, 3200);
    }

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
        say(fallbackCopy(url) ? '결과 링크를 복사했습니다.' : '복사가 막혔습니다. 주소창의 링크를 복사해 주세요.');
      }
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(url).then(function () { say('결과 링크를 복사했습니다.'); }, fallback);
      } else fallback();
    });

    function doCopyRx(where) {
      var text = rxText(rx);
      copyText(text).then(function (ok) {
        var m = ok ? '처방전 텍스트와 링크를 복사했습니다.' : '복사가 막혔습니다. 결과 링크 복사 버튼을 눌러 주세요.';
        if (where === 'dock') sayToast(m); else say(m);
      });
    }
    var btnCopyText = $('#btn-copy-text', root);
    if (btnCopyText) btnCopyText.addEventListener('click', function () { doCopyRx('share'); });
    var naCopy = $('#na-copy', root);
    if (naCopy) naCopy.addEventListener('click', function () { doCopyRx('share'); });
    var dockCopy = $('#dock-copy', root);
    if (dockCopy) dockCopy.addEventListener('click', function () {
      if (navigator.share) {
        var text = rxText(rx);
        navigator.share({ title: '내 선물 처방전 ' + rx.code + ' — ' + rx.diagnosisSub, text: text, url: location.href })
          .then(function () { sayToast('공유했습니다.'); }, function () { doCopyRx('dock'); });
      } else doCopyRx('dock');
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
    // ① 진단 (+ 실패 위험)
    ctx.fillStyle = RUST; ctx.font = font(500, 19, MONO);
    ctx.fillText('① 진단 · 실패 위험 ' + rx.risk.label + ' ' + rx.risk.score + '/100', X, y + 38);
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

  /* ─────────────────────────── 선물 지뢰 검사 (v3) ─────────────────────────── */
  var MINE_ALIASES = null;
  function normQ(s) { return String(s == null ? '' : s).toLowerCase().replace(/\s+/g, ''); }
  function buildAliases() {
    if (MINE_ALIASES) return MINE_ALIASES;
    var out = [];
    Object.keys(data.cats).forEach(function (k) {
      var c = data.cats[k];
      (c.aliases || []).forEach(function (a) { out.push({ a: normQ(a), key: k }); });
      out.push({ a: normQ(c.name), key: k });
    });
    out.sort(function (x, y) { return y.a.length - x.a.length; });
    MINE_ALIASES = out;
    return out;
  }
  function resolveCategory(q) {
    var nq = normQ(q);
    if (!nq) return null;
    if (data.cats[q]) return q;
    var al = buildAliases();
    for (var i = 0; i < al.length; i++) {
      var a = al[i].a;
      if (!a) continue;
      if (nq === a || nq.indexOf(a) >= 0 || (a.length >= 2 && a.indexOf(nq) >= 0)) return al[i].key;
    }
    return null;
  }
  function wonNum(v) { return (Math.abs(v - Math.round(v)) < 1e-9) ? String(Math.round(v)) : String(v); }

  function mineAssess(catKey, sit, budget, concernId, q) {
    var cat = data.cats[catKey];
    var persona = data.personas.filter(function (p) { return p.id === sit.persona; })[0];
    var tags = cat.tags || [];
    var g = cat.guide;
    var eff = concernId;
    if (!eff || eff === 'auto') {
      if (tags.indexOf('taste') >= 0) eff = 'taste';
      else if (tags.indexOf('durable') >= 0) eff = 'duplicate';
      else if (tags.indexOf('expensive') >= 0) eff = 'burden';
      else if (tags.indexOf('wide') >= 0) eff = 'price';
      else eff = 'none';
    }
    var concern = data.concerns.filter(function (c) { return c.id === eff; })[0] || data.concerns[data.concerns.length - 1];
    var autoConcern = !concernId || concernId === 'auto';
    var score = 0;
    var reasons = [];
    var tagW = { taste: 12, size: 6, personal: 6, durable: 8, expensive: 10, wide: 8 };
    tags.forEach(function (t) { score += (tagW[t] || 6); });
    if (eff === 'taste') { if (tags.indexOf('taste') >= 0) score += 14; if (tags.indexOf('size') >= 0) score += 8; }
    if (eff === 'burden') { if (tags.indexOf('expensive') >= 0) score += 10; if (tags.indexOf('personal') >= 0) score += 8; }
    if (eff === 'duplicate') { if (tags.indexOf('durable') >= 0) score += 16; }
    if (eff === 'price') { if (tags.indexOf('wide') >= 0) score += 10; }
    var inPersona = (persona.categories || []).indexOf(catKey) >= 0;
    var inFocus = (sit.focus || []).indexOf(catKey) >= 0;
    if (!inPersona) score += 18;
    if (!inFocus) score += 10;
    var budText = '', budKind = '';
    if (budget.lo === null) {
      score += 4; budKind = 'note';
      budText = '예산 미정 — 참고 가격대 ' + wonNum(g.min) + '~' + wonNum(g.max) + '만원, 상한 30만원 이내 기준으로 봤어요.';
    } else {
      var lo = budget.lo, hi = budget.hi;
      if (hi !== null && g.min >= hi) {
        score += 40; budKind = 'risk';
        budText = '참고 가격대가 ' + wonNum(g.min) + '만원부터라 예산(' + budget.short + ')을 넘어요.';
      } else if (hi !== null && g.max > hi) {
        score += 6; budKind = 'risk';
        budText = '참고 가격대가 최대 ' + wonNum(g.max) + '만원까지라 예산(' + budget.short + ')을 넘을 수 있어요.';
      } else if (g.max < lo) {
        score += 4; budKind = 'note';
        budText = '참고 가격대가 ' + wonNum(g.max) + '만원까지라 예산(' + budget.short + ')보다 훨씬 저렴해요.';
      } else {
        budKind = 'ok';
        budText = '예산(' + budget.short + ')과 참고 가격대 ' + wonNum(g.min) + '~' + wonNum(g.max) + '만원이 겹쳐요.';
      }
    }
    var legalKind = '', legalText = '';
    if (persona.id === 'colleagues') {
      if (budget.hi !== null && budget.hi > 5) {
        score += (budget.hi > 15 ? 36 : 22); legalKind = 'risk';
        legalText = '청탁금지법 기준 선물 1회 5만원(농수산물 15만원, 설·추석 30만원)을 넘을 수 있어요 — 직무 관련 공직자·교원·언론인에게는 부적합해요.';
      } else if (budget.hi === null && g.min > 5) {
        score += 22; legalKind = 'risk';
        legalText = '청탁금지법 기준 선물 1회 5만원을 넘을 수 있어요 — 직무 관련 공직자·교원·언론인에게는 부적합해요.';
      } else if (budget.hi !== null && budget.hi <= 5) {
        legalKind = 'ok';
        legalText = '청탁금지법 선물 1회 5만원 이하 기준 안에 들어요.';
      }
    }
    if (inPersona && inFocus) reasons.push({ k: 'ok', t: '‘' + persona.short + '’ · ‘' + sit.cardName + '’ 상황의 우선 후보 카테고리예요.' });
    if (!inPersona) reasons.push({ k: 'risk', t: '‘' + persona.name + '’ 선물 후보 카테고리가 아니에요 — 관계에 따라 어색할 수 있어요.' });
    else if (!inFocus) reasons.push({ k: 'note', t: '‘' + sit.cardName + '’ 상황의 우선 카테고리는 아니에요.' });
    if (cat.reason) reasons.push({ k: score >= 30 ? 'risk' : 'note', t: cat.reason });
    reasons.push({ k: budKind, t: budText });
    if (legalText) reasons.push({ k: legalKind, t: legalText });
    try {
      var people = loadPeople();
      var nq = normQ(q || '');
      var hits = [];
      people.forEach(function (p) {
        (p.past || []).forEach(function (gift) {
          var ng = normQ(gift);
          if (!ng) return;
          if ((nq && (ng.indexOf(nq) >= 0 || nq.indexOf(ng) >= 0)) || (ng.length >= 2 && normQ(cat.name).indexOf(ng) >= 0) ||
              (cat.aliases || []).some(function (al) { return normQ(al).length >= 2 && ng.indexOf(normQ(al)) >= 0; })) {
            hits.push((p.nickname || p.label || '기념일') + '의 ‘' + gift + '’');
          }
        });
      });
      if (hits.length) {
        score += 20;
        reasons.push({ k: 'risk', t: '기념일 수첩에 기록된 지난 선물(' + hits.slice(0, 2).join(', ') + ')과 겹칠 수 있어요.' });
      }
    } catch (e) {}
    score = Math.max(0, Math.min(100, Math.round(score)));
    var level, label, advice;
    if (score >= 65) { level = 'avoid'; label = '피하기'; advice = '지금 조건에서는 실패 위험이 커요. 아래 대체 처방 3안을 먼저 보세요.'; }
    else if (score >= 30) { level = 'caution'; label = '주의'; advice = '무난하지만 확인할 점이 있어요. 아래 대체안과 비교하고 주문 전 체크를 확인하세요.'; }
    else { level = 'ok'; label = '괜찮음'; advice = '이 조건에서는 무난한 선택이에요. 주문 전 체크만 확인하세요.'; }
    var hay = normQ(q || '') + normQ(cat.name);
    var health = cat.health || '';
    if (!health && /(건강|알레르기|임신|복용|질환|보약)/.test(hay)) health = '건강·섭취와 관련된 선물은 알레르기·복용 중인 약·임신·질환에 따라 달라질 수 있어요 — 확인 필요 신호(안전 보장 아님 · 의학적 판정 아님).';
    var order = { risk: 0, check: 1, note: 2, ok: 3 };
    reasons.sort(function (a, b) { return order[a.k] - order[b.k]; });
    return { cat: catKey, catName: cat.name, tags: tags, score: score, level: level, label: label, advice: advice,
      reasons: reasons, health: health, effConcern: eff, autoConcern: autoConcern, concern: concern,
      persona: persona, sit: sit, budget: budget };
  }

  function mineOutHtml(a, q) {
    var rxKey = a.sit.slug + '|' + a.budget.id + '|' + a.effConcern;
    var useKey = data.rx[rxKey] ? rxKey : (a.sit.slug + '|' + a.budget.id + '|none');
    var rx = data.rx[useKey];
    var effC = useKey.split('|')[2];
    var risks = a.reasons.filter(function (x) { return x.k === 'risk'; });
    var others = a.reasons.filter(function (x) { return x.k !== 'risk'; });
    var showReasons = risks.concat(others.slice(0, 2));
    var whyHtml = showReasons.map(function (x) {
      return '<li class="mr-' + x.k + '"><span class="mr-dot"></span>' + esc(x.t) + '</li>';
    }).join('');
    var alts = rx.sets.map(function (st) {
      var items = st.items.map(function (it) {
        var isSame = it.cat === a.cat;
        return '<span class="alt-item"><b>' + esc(data.brands[it.brand].name) + '</b> <span class="muted small">' + esc(data.cats[it.cat].name) + '</span>' +
          (isSame ? '<span class="alt-warn">검사한 선물과 같은 카테고리</span>' : '') + '</span>';
      }).join(' + ');
      return '<a class="alt-card" href="/result/?s=' + encodeURIComponent(a.sit.slug) + '&b=' + encodeURIComponent(a.budget.id) + '&c=' + encodeURIComponent(effC) + '">' +
        '<span class="alt-no">안 ' + st.no + '</span><span class="alt-label">' + esc(st.label) + '</span>' +
        '<span class="alt-items">' + items + '</span>' +
        '<span class="alt-go">처방전 보기 →</span></a>';
    }).join('');
    return '<div class="mine-result is-' + a.level + '" id="mine-result">' +
      '<div class="mr-head">' +
      '<div class="mr-title"><span class="mr-kicker">이 선물은 왜 위험할까 · 지뢰 검사 결과</span>' +
      '<h2 class="mr-gift">' + esc(q || a.catName) + ' <span class="mr-cat">(' + esc(a.catName) + ')</span></h2>' +
      '<p class="mr-conds">' + esc(a.persona.short) + ' · ' + esc(a.sit.cardName) + ' · ' + esc(a.budget.short) +
      ' · 걱정: ' + esc(a.concern.short) + (a.autoConcern ? ' (자동 선택)' : '') + '</p></div>' +
      '<div class="mr-verdict"><span class="mr-vlabel">' + esc(a.label) + '</span><span class="mr-score">' + a.score + '<small>/100</small></span></div>' +
      '</div>' +
      '<p class="mr-advice">' + esc(a.advice) + '</p>' +
      '<ul class="mr-reasons">' + whyHtml + '</ul>' +
      (a.health ? '<div class="mr-health"><span class="mr-health-tag">확인 필요 신호</span><p>' + esc(a.health) + '</p></div>' : '') +
      '<div class="mr-alts"><div class="mr-alts-head"><h3>대체 처방 3안</h3>' +
      '<span class="small muted">‘' + esc(a.sit.cardName) + '’ · ' + esc(a.budget.short) + ' · 걱정 ‘' + esc(a.concern.short) + '’ 기준 · AI 6곳 언급 데이터</span></div>' +
      '<div class="alt-grid">' + alts + '</div>' +
      '<p class="small muted">대체안의 브랜드·언급률은 GenRank.com 한국 지수 ' + esc(data.meta.week) + ' 주 스냅샷에서 계산했습니다. 같은 카테고리가 포함된 안은 가격·구성을 다시 확인하세요.</p>' +
      '<p class="cta-row"><a class="btn" href="/result/?s=' + encodeURIComponent(a.sit.slug) + '&b=' + encodeURIComponent(a.budget.id) + '&c=' + encodeURIComponent(effC) + '">이 조건 전체 처방전 열기 <span class="arr">→</span></a>' +
      '<a class="btn-ghost" href="/mine/">다른 선물 검사하기</a></p></div>' +
      '<div class="mine-share"><div class="ms-canvas"><canvas id="mine-canvas" width="1080" height="1350" aria-label="이 선물은 왜 위험할까 카드 미리보기"></canvas></div>' +
      '<div class="ms-copy"><h3>‘이 선물은 왜 위험할까’ 카드로 저장</h3>' +
      '<p>선물 이름, 판정, 위험 이유, 확인 필요 신호, 대체 3안을 한 장 카드(1080×1350)로 담았습니다. 이미지로 저장해 쇼핑할 때 보거나 가족·동료에게 보여 주세요.</p>' +
      '<div class="actions"><button type="button" class="btn" id="mine-save">카드 이미지 저장 (PNG)</button>' +
      '<button type="button" class="btn-ghost" id="mine-copy">결과 링크 복사</button></div>' +
      '<div class="share-status" id="mine-status" role="status"></div></div></div>' +
      '</div>';
  }

  function bindMine(root, a) {
    var status = $('#mine-status', root);
    function say(t) { if (status) status.textContent = t; }
    var btnSave = $('#mine-save', root);
    if (btnSave) btnSave.addEventListener('click', function () {
      var canvas = $('#mine-canvas', root);
      if (!canvas) return;
      if (canvas.toBlob) {
        canvas.toBlob(function (blob) {
          if (!blob) { say('이미지를 만들지 못했습니다.'); return; }
          var url = URL.createObjectURL(blob);
          var link = document.createElement('a');
          link.href = url;
          link.download = '선물-지뢰-검사-' + a.catName.replace(/[\s/]+/g, '-') + '.png';
          document.body.appendChild(link); link.click(); link.remove();
          setTimeout(function () { URL.revokeObjectURL(url); }, 3000);
          say('카드 이미지를 저장했습니다 — 다운로드 폴더를 확인해 주세요.');
        }, 'image/png');
      } else {
        say('이 브라우저에서는 자동 저장이 어렵습니다. 이미지를 길게 눌러 저장해 주세요.');
      }
    });
    var btnCopy = $('#mine-copy', root);
    if (btnCopy) btnCopy.addEventListener('click', function () {
      var url = location.href;
      function fb() { say(fallbackCopy(url) ? '결과 링크를 복사했습니다.' : '복사가 막혔습니다. 주소창의 링크를 복사해 주세요.'); }
      if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(url).then(function () { say('결과 링크를 복사했습니다.'); }, fb);
      else fb();
    });
  }

  function initMine() {
    var form = $('#mine-form');
    if (!form) return;
    var qIn = $('[data-mine-q]', form);
    var catSel = $('[data-mine-cat]', form);
    var personaSel = $('[data-mine-persona]', form);
    var sitSel = $('[data-mine-sit]', form);
    var budgetSel = $('[data-mine-budget]', form);
    var concernSel = $('[data-mine-concern]', form);
    var out = $('#mine-out');
    var qs = new URLSearchParams(location.search);

    function fillSituations(personaId, keepSlug) {
      var list = data.situations.filter(function (s) { return s.persona === personaId; });
      sitSel.innerHTML = list.map(function (s) {
        return '<option value="' + esc(s.slug) + '" data-persona="' + esc(s.persona) + '">' + esc(s.cardName) + '</option>';
      }).join('');
      if (keepSlug && list.some(function (s) { return s.slug === keepSlug; })) sitSel.value = keepSlug;
      else if (list.length) sitSel.value = list[0].slug;
    }
    function syncPersonaFromSit() {
      var opt = sitSel.options[sitSel.selectedIndex];
      if (opt && opt.getAttribute('data-persona')) personaSel.value = opt.getAttribute('data-persona');
    }
    var initSit = qs.get('s');
    if (initSit && data.situations.some(function (s) { return s.slug === initSit; })) {
      var sitObj = data.situations.filter(function (s) { return s.slug === initSit; })[0];
      personaSel.value = sitObj.persona;
      fillSituations(sitObj.persona, initSit);
    } else {
      fillSituations(personaSel.value, null);
      syncPersonaFromSit();
    }
    if (qs.get('q')) qIn.value = qs.get('q');
    if (qs.get('cat') && data.cats[qs.get('cat')]) catSel.value = qs.get('cat');
    if (qs.get('b') && data.budgets.some(function (b) { return b.id === qs.get('b'); })) budgetSel.value = qs.get('b');
    if (qs.get('c')) {
      var cv = qs.get('c');
      if (cv === 'auto' || data.concerns.some(function (c) { return c.id === cv; })) concernSel.value = cv;
    }
    personaSel.addEventListener('change', function () { fillSituations(personaSel.value, null); });
    sitSel.addEventListener('change', syncPersonaFromSit);
    $all('[data-mine-chip]', form).forEach(function (btn) {
      btn.addEventListener('click', function () {
        qIn.value = btn.getAttribute('data-mine-chip');
        catSel.value = '';
        runMine();
      });
    });
    catSel.addEventListener('change', function () { if (catSel.value) qIn.value = ''; });
    form.addEventListener('submit', function (e) { e.preventDefault(); runMine(); });
    var resetBtn = $('[data-mine-reset]', form);
    if (resetBtn) resetBtn.addEventListener('click', function () {
      qIn.value = ''; catSel.value = ''; concernSel.value = 'auto'; budgetSel.value = 'any';
      out.innerHTML = ''; history.replaceState(null, '', '/mine/');
      qIn.focus();
    });

    function runMine() {
      var q = (qIn.value || '').trim();
      var catKey = null;
      if (q) catKey = resolveCategory(q);
      if (!catKey && catSel.value) catKey = catSel.value;
      if (!catKey) {
        out.innerHTML = '<div class="error-box"><h2>‘' + esc(q || '입력한 선물') + '’ — 선물을 찾지 못했어요</h2>' +
          '<p>아래 인기 선물 중 하나를 누르거나, ‘카테고리 직접 선택’에서 골라 주세요.</p>' +
          '<div class="mf-chips" style="margin-top:10px">' +
          ['향수', '홍삼', '마사지기', '와인', '핸드크림', '다이어리', '커피', '꽃다발', '수건', '장난감'].map(function (x) {
            return '<button type="button" class="mine-chip" data-mine-chip2="' + esc(x) + '">' + esc(x) + '</button>';
          }).join('') + '</div></div>';
        $all('[data-mine-chip2]', out).forEach(function (btn) {
          btn.addEventListener('click', function () { qIn.value = btn.getAttribute('data-mine-chip2'); catSel.value = ''; runMine(); });
        });
        return;
      }
      var sit = data.situations.filter(function (s) { return s.slug === sitSel.value; })[0] || data.situations[0];
      var budget = data.budgets.filter(function (b) { return b.id === budgetSel.value; })[0] || data.budgets[0];
      var concernId = concernSel.value || 'auto';
      var shownQ = q || data.cats[catKey].name;
      var a = mineAssess(catKey, sit, budget, concernId, shownQ);
      out.innerHTML = mineOutHtml(a, shownQ);
      drawMineCard($('#mine-canvas', out), a, shownQ);
      bindMine(out, a);
      var params = new URLSearchParams();
      if (q) params.set('q', q);
      if (!q && catSel.value) params.set('cat', catSel.value);
      params.set('s', sit.slug); params.set('b', budget.id); params.set('c', concernId);
      history.replaceState(null, '', '/mine/?' + params.toString());
      var y = out.getBoundingClientRect().top + window.pageYOffset - 70;
      if (Math.abs(window.pageYOffset - y) > 60) window.scrollTo({ top: y, behavior: 'smooth' });
    }
    if ((qs.get('q') || qs.get('cat')) && sitSel.value) runMine();
  }

  function drawMineCard(canvas, a, q) {
    if (!canvas || !canvas.getContext) return;
    var ctx = canvas.getContext('2d');
    var W = canvas.width, H = canvas.height;
    var SERIF = '"Noto Serif CJK KR","Noto Serif KR","Nanum Myeongjo",Georgia,serif';
    var SANS = '"Noto Sans CJK KR","Noto Sans KR","Apple SD Gothic Neo","Malgun Gothic",sans-serif';
    var MONO = '"Noto Sans Mono CJK KR","IBM Plex Mono",ui-monospace,monospace';
    var INK = '#1C1A15', MUTED = '#7A7260', RUST = '#A44A28', GREEN = '#1E4A39', GOLD = '#9A7A33', PAPER = '#FBF7EC', LINE = '#D6CBB3';
    var M = 62, X = M, R = W - M, MAXW = R - X;
    var vcol = a.level === 'avoid' ? RUST : (a.level === 'caution' ? GOLD : GREEN);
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
      return y + Math.max(0, lines.length - 1) * lh;
    }
    function rule(y, color, lw, dash) {
      ctx.strokeStyle = color || LINE; ctx.lineWidth = lw || 1.5;
      if (dash) ctx.setLineDash(dash);
      ctx.beginPath(); ctx.moveTo(X, y); ctx.lineTo(R, y); ctx.stroke();
      if (dash) ctx.setLineDash([]);
    }
    ctx.strokeStyle = INK; ctx.lineWidth = 2;
    ctx.beginPath(); ctx.arc(X + 24, 96, 24, 0, Math.PI * 2); ctx.stroke();
    ctx.fillStyle = INK; ctx.font = 'italic 700 26px ' + SERIF; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
    ctx.fillText('Rx', X + 24, 98);
    ctx.textAlign = 'left'; ctx.textBaseline = 'alphabetic';
    ctx.font = font(700, 30, SERIF); ctx.fillStyle = INK; ctx.fillText('이 선물은 왜 위험할까', X + 64, 105);
    ctx.font = font(400, 20, MONO); ctx.fillStyle = MUTED; ctx.textAlign = 'right';
    ctx.fillText('지뢰 검사 · ' + data.meta.week + ' 주', R, 104);
    ctx.textAlign = 'left';
    rule(138, INK, 2);
    var y = 138;
    var gf = 46, gl = [];
    while (gf > 28) { ctx.font = font(700, gf, SERIF); gl = wrap(q, MAXW); if (gl.length <= 2) break; gf -= 4; }
    ctx.fillStyle = INK;
    y = drawLines(gl, X, y + 66, Math.round(gf * 1.2));
    ctx.font = font(400, 21, SANS); ctx.fillStyle = MUTED;
    y += 34;
    ctx.fillText(a.catName + ' · ' + a.persona.short + ' · ' + a.sit.cardName + ' · ' + a.budget.short, X, y);
    y += 14;
    rule(y, LINE, 1.5);
    y += 12;
    ctx.fillStyle = vcol; ctx.fillRect(X, y + 6, MAXW, 104);
    ctx.fillStyle = PAPER; ctx.font = font(500, 20, MONO);
    ctx.fillText('판정 · 실패 위험', X + 22, y + 40);
    ctx.font = font(700, 46, SERIF);
    ctx.fillText(a.label, X + 22, y + 92);
    ctx.textAlign = 'right'; ctx.font = font(700, 44, MONO);
    ctx.fillText(String(a.score), R - 96, y + 90);
    ctx.font = font(400, 20, MONO); ctx.fillText('/100', R - 22, y + 90);
    ctx.textAlign = 'left';
    y += 128;
    ctx.fillStyle = RUST; ctx.font = font(500, 19, MONO); ctx.fillText('왜 위험한가', X, y + 24);
    y += 42;
    var footTop = H - 142;
    var shown = 0;
    for (var i = 0; i < a.reasons.length && shown < 4; i++) {
      var rr = a.reasons[i];
      ctx.font = font(400, 21, SANS);
      var lines = wrap(rr.t, MAXW - 26);
      if (y + lines.length * 27 > footTop - 150) break;
      ctx.fillStyle = rr.k === 'risk' ? RUST : (rr.k === 'ok' ? GREEN : MUTED);
      ctx.beginPath(); ctx.arc(X + 7, y + 10, 4, 0, Math.PI * 2); ctx.fill();
      ctx.fillStyle = INK;
      y = drawLines(lines, X + 24, y + 16, 27) + 12;
      shown++;
    }
    if (a.health && y + 86 < footTop - 116) {
      ctx.fillStyle = '#FBF1E8'; ctx.fillRect(X, y, MAXW, 78);
      ctx.strokeStyle = RUST; ctx.lineWidth = 1.5; ctx.strokeRect(X, y, MAXW, 78);
      ctx.fillStyle = RUST; ctx.font = font(500, 17, MONO); ctx.fillText('확인 필요 신호 — 안전 보장 아님', X + 14, y + 24);
      ctx.fillStyle = INK; ctx.font = font(400, 17, SANS);
      drawLines(wrap(a.health, MAXW - 28).slice(0, 2), X + 14, y + 46, 22);
      y += 92;
    }
    var rxKey = a.sit.slug + '|' + a.budget.id + '|' + a.effConcern;
    var rx = data.rx[rxKey] || data.rx[a.sit.slug + '|' + a.budget.id + '|none'];
    ctx.fillStyle = GREEN; ctx.font = font(500, 19, MONO); ctx.fillText('대신 이 3안 — 대체 처방', X, y + 24);
    y += 38;
    rx.sets.forEach(function (st) {
      var txt = st.items.map(function (it) { return data.brands[it.brand].name + ' (' + data.cats[it.cat].name + ')'; }).join(' + ');
      ctx.fillStyle = INK; ctx.font = font(600, 25, SERIF);
      ctx.fillText('안 ' + st.no + ' · ' + st.label, X, y + 26);
      ctx.fillStyle = MUTED; ctx.font = font(400, 20, SANS);
      var ls = wrap(txt, MAXW - 20).slice(0, 2);
      y = drawLines(ls, X + 20, y + 54, 26) + 12;
    });
    ctx.fillStyle = PAPER; ctx.fillRect(28, footTop, W - 56, H - 28 - footTop);
    ctx.strokeStyle = INK; ctx.lineWidth = 2; ctx.strokeRect(26, 26, W - 52, H - 52);
    ctx.strokeStyle = LINE; ctx.lineWidth = 1.5; ctx.setLineDash([7, 7]); ctx.strokeRect(40, footTop, W - 80, H - 40 - footTop); ctx.setLineDash([]);
    rule(footTop, INK, 2);
    ctx.fillStyle = INK; ctx.font = font(500, 21, MONO);
    ctx.fillText('출처: GenRank.com · ' + data.meta.week + ' 주 측정 · ' + (data.meta.updated || '2026-12-27') + ' 기준', X, footTop + 40);
    ctx.fillStyle = MUTED; ctx.font = font(400, 19, SANS);
    ctx.fillText('genrank-gift-rx.pages.dev/mine · 지뢰 검사는 서비스 자체 규칙 참고 지수', X, footTop + 72);
  }
})();
