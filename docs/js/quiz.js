/* Quiz: losowe pytania jednokrotnego wyboru, z wyjaśnieniem i linkiem do pojęcia. */
(function () {
  'use strict';
  var D = window.VK_DATA, fmt = window.vkFmt;
  var modal = document.getElementById('quiz'), body = document.getElementById('quiz-body');
  var byId = {}; D.concepts.forEach(function (c) { byId[c.id] = c; });
  var T = window.VkI18n.t;
  var LEVELS = [[0, T('qAllLevels')], [1, T('d1')], [2, T('d2')], [3, T('d3')]];
  var goTo = function () {};
  var cfg = { level: 0, count: 10, scope: null }, st = null, lastFocus = null;

  function esc(s) { return String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;'); }
  function shuffle(a) { a = a.slice(); for (var i = a.length - 1; i > 0; i--) { var j = Math.floor(Math.random() * (i + 1)); var t = a[i]; a[i] = a[j]; a[j] = t; } return a; }
  function subtree(id) {
    var out = {}; out[id] = 1; var ch = true;
    while (ch) { ch = false; D.concepts.forEach(function (c) { if (c.parent && out[c.parent] && !out[c.id]) { out[c.id] = 1; ch = true; } }); }
    return out;
  }
  function pool() {
    var sc = cfg.scope ? subtree(cfg.scope) : null;
    return D.quiz.filter(function (q) {
      if (sc && !sc[q.concept]) return false;
      return !cfg.level || byId[q.concept].diff === cfg.level;
    });
  }
  function best() { try { return JSON.parse(localStorage.getItem('vk-best') || 'null'); } catch (e) { return null; } }

  function setup() {
    var p = pool(), b = best();
    var h = '<div class="quiz"><h2 id="quiz-title">' + T('qTitle') + '</h2><p class="sub">' + T('qSub') + '</p>';
    if (cfg.scope) h += '<label class="fld">' + T('qScope') + '</label><div class="row"><span class="seg" aria-pressed="true">' + esc(byId[cfg.scope].title) +
      T('qWithSub') + '</span><button class="seg" data-act="all" type="button" aria-pressed="false">' + T('qAll') + '</button></div>';
    h += '<label class="fld">' + T('qLevel') + '</label><div class="row">';
    LEVELS.forEach(function (l) { h += '<button class="seg" data-level="' + l[0] + '" aria-pressed="' + (cfg.level === l[0]) + '" type="button">' + l[1] + '</button>'; });
    h += '</div><label class="fld">' + T('qCount') + '</label><div class="row">';
    [5, 10, 20].forEach(function (n) { h += '<button class="seg" data-count="' + n + '" aria-pressed="' + (cfg.count === n) + '" type="button">' + n + '</button>'; });
    h += '</div><div class="qfoot"><span class="sub" style="margin:0">' + T('qAvail') + ': <b>' + p.length + '</b>' +
      (b ? ' · ' + T('qBest') + ': <b>' + b.score + '/' + b.total + '</b>' : '') + '</span>' +
      '<button class="btn primary" data-act="start" type="button"' + (p.length ? '' : ' disabled') + '>' + T('qStart') + '</button></div></div>';
    body.innerHTML = h;
  }

  function start() {
    var qs = shuffle(pool()).slice(0, cfg.count).map(function (q) {
      var idx = shuffle(q.opts.map(function (_, i) { return i; }));
      return { q: q, order: idx };
    });
    st = { qs: qs, i: 0, score: 0, answered: false, missed: [] };
    question();
  }

  function question() {
    var cur = st.qs[st.i], q = cur.q, n = st.qs.length, c = byId[q.concept];
    var h = '<div class="quiz"><div class="qmeta"><span id="quiz-title">' + T('qQuestion') + ' ' + (st.i + 1) + ' / ' + n + '</span>' +
      '<span><i class="pip d' + c.diff + '"></i> ' + esc(c.title) + '</span></div>' +
      '<div class="qbar"><b style="width:' + (st.i / n * 100) + '%"></b></div>' +
      '<p class="qtext">' + fmt(q.q) + '</p><div class="opts">';
    cur.order.forEach(function (oi, k) {
      h += '<button class="opt" data-o="' + oi + '" type="button"><span class="k">' + 'ABCD'[k] + '</span><span>' + fmt(q.opts[oi]) + '</span></button>';
    });
    h += '</div><div id="feedback"></div></div>';
    body.innerHTML = h; st.answered = false;
    var first = body.querySelector('.opt'); if (first) first.focus();
  }

  function answer(oi) {
    if (st.answered) return; st.answered = true;
    var cur = st.qs[st.i], q = cur.q, ok = oi === q.a;
    if (ok) st.score++; else st.missed.push(q);
    body.querySelectorAll('.opt').forEach(function (b) {
      var o = +b.getAttribute('data-o'); b.disabled = true;
      if (o === q.a) b.classList.add('right'); else if (o === oi) b.classList.add('wrong');
    });
    var last = st.i === st.qs.length - 1;
    document.getElementById('feedback').innerHTML =
      '<p class="why"><strong>' + (ok ? T('qRight') : T('qWrong')) + '</strong> ' + fmt(q.why) +
      ' <a data-act="open" data-id="' + q.concept + '" role="button" tabindex="0">' + T('qSee') + ': ' + esc(byId[q.concept].title) + ' →</a></p>' +
      '<div class="qfoot"><span></span><button class="btn primary" id="qnext" data-act="next" type="button">' + (last ? T('qResult') : T('qNext')) + '</button></div>';
    document.getElementById('qnext').focus();
  }

  function result() {
    var n = st.qs.length, pct = Math.round(st.score / n * 100), b = best();
    if (!b || st.score / n > b.score / b.total) { try { localStorage.setItem('vk-best', JSON.stringify({ score: st.score, total: n })); } catch (e) {} }
    var msg = pct >= 90 ? T('qGreat') : pct >= 60 ? T('qGood') : T('qRevisit');
    var h = '<div class="quiz"><h2 id="quiz-title">' + T('qResultTitle') + '</h2><div class="score">' + st.score + ' / ' + n + '</div><p class="sub">' + pct + '% — ' + msg + '</p>';
    if (st.missed.length) {
      h += '<label class="fld">' + T('qReview') + '</label><ul class="missed">';
      var seen = {};
      st.missed.forEach(function (q) { if (seen[q.concept]) return; seen[q.concept] = 1;
        h += '<li><a data-act="open" data-id="' + q.concept + '" role="button" tabindex="0">' + esc(byId[q.concept].title) + '</a></li>'; });
      h += '</ul>';
    }
    h += '<div class="qfoot"><button class="btn" data-act="setup" type="button">' + T('qSettings') + '</button>' +
      '<button class="btn primary" data-act="start" type="button">' + T('qAgain') + '</button></div></div>';
    body.innerHTML = h;
  }

  body.addEventListener('click', function (e) {
    var t = e.target.closest('[data-level],[data-count],[data-act],[data-o]'); if (!t) return;
    if (t.hasAttribute('data-level')) { cfg.level = +t.getAttribute('data-level'); setup(); return; }
    if (t.hasAttribute('data-count')) { cfg.count = +t.getAttribute('data-count'); setup(); return; }
    if (t.hasAttribute('data-o')) { answer(+t.getAttribute('data-o')); return; }
    var a = t.getAttribute('data-act');
    if (a === 'all') { cfg.scope = null; setup(); }
    else if (a === 'start') start();
    else if (a === 'setup') setup();
    else if (a === 'next') { if (st.i === st.qs.length - 1) result(); else { st.i++; question(); } }
    else if (a === 'open') { var id = t.getAttribute('data-id'); close(); goTo(id); }
  });
  body.addEventListener('keydown', function (e) {
    if (e.key === 'Enter' && e.target.getAttribute && e.target.getAttribute('data-act') === 'open') e.target.click();
    if (/^[1-4abcd]$/i.test(e.key) && st && !st.answered && body.querySelector('.opt')) {
      var k = '1234'.indexOf(e.key); if (k < 0) k = 'abcd'.indexOf(e.key.toLowerCase());
      var btn = body.querySelectorAll('.opt')[k]; if (btn) btn.click();
    }
  });

  function open(scope) {
    lastFocus = document.activeElement; cfg.scope = scope || null; st = null;
    setup(); modal.hidden = false;
    var f = body.querySelector('[data-act="start"]'); if (f) f.focus();
  }
  function close() { modal.hidden = true; if (lastFocus && lastFocus.focus) try { lastFocus.focus(); } catch (e) {} }
  document.getElementById('quiz-close').addEventListener('click', close);
  modal.addEventListener('click', function (e) { if (e.target === modal) close(); });
  document.addEventListener('keydown', function (e) { if (e.key === 'Escape' && !modal.hidden) close(); });

  window.VkQuiz = { open: open, close: close, onOpenConcept: function (fn) { goTo = fn; }, poolSize: function (scope) { var s = cfg.scope; cfg.scope = scope; var l = cfg.level; cfg.level = 0; var n = pool().length; cfg.scope = s; cfg.level = l; return n; } };
})();
