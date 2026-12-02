/* Spina graf, panel opisu, motyw, wyszukiwarkę, postęp i quiz. */
(function () {
  'use strict';
  var D = window.VK_DATA, fmt = window.vkFmt, esc = window.vkEsc;
  var $ = function (id) { return document.getElementById(id); };
  var byId = {}, kids = {};
  D.concepts.forEach(function (c) { byId[c.id] = c; kids[c.id] = []; });
  D.concepts.forEach(function (c) { if (c.parent) kids[c.parent].push(c); });
  var T = window.VkI18n.t;
  var DIFF = ['', T('d1'), T('d2'), T('d3')];

  // ---------- błędy (tylko z ?debug) ----------
  if (/[?&]debug\b/.test(location.search)) {
    var box = document.createElement('pre');
    box.style.cssText = 'position:fixed;left:0;right:0;top:60px;z-index:999;margin:0;padding:6px 10px;background:#300;color:#fcc;font:12px monospace;max-height:30%;overflow:auto;white-space:pre-wrap';
    box.id = 'debug-log'; document.body.appendChild(box);
    window.__dbg = function (g) { box.textContent += g.debug() + '\n'; };
    window.addEventListener('error', function (e) { box.textContent += 'ERR ' + e.message + ' @' + (e.filename || '').split('/').pop() + ':' + e.lineno + '\n'; });
  }

  // ---------- zapamiętywanie ----------
  var learned = new Set();
  try { learned = new Set(JSON.parse(localStorage.getItem('vk-learned') || '[]').filter(function (id) { return byId[id]; })); } catch (e) {}
  function saveLearned() { try { localStorage.setItem('vk-learned', JSON.stringify(Array.from(learned))); } catch (e) {} }
  function updateProgress() {
    var total = D.concepts.length - 1, n = 0; learned.forEach(function (id) { if (byId[id].parent) n++; });
    $('progress-text').textContent = n + '/' + total;
    $('progress-bar').style.width = (n / total * 100) + '%';
  }

  // ---------- motyw ----------
  $('btn-theme').addEventListener('click', function () {
    var t = document.documentElement.getAttribute('data-theme') === 'dark' ? 'light' : 'dark';
    document.documentElement.setAttribute('data-theme', t);
    try { localStorage.setItem('vk-theme', t); } catch (e) {}
  });

  // ---------- graf ----------
  var current = null, layoutEl = document.querySelector('.layout');
  // telefon w pionie: panel jest wysuwanym arkuszem na dole
  function isSheet() { return !!(window.matchMedia && matchMedia('(max-width: 860px)').matches && !matchMedia('(max-height: 520px) and (orientation: landscape)').matches); }
  var graph = new window.VkGraph({
    svg: $('graph'), stage: $('stage'), concepts: D.concepts,
    getInset: function () { return isSheet() && layoutEl.classList.contains('has-panel') ? $('panel').getBoundingClientRect().height || $('stage').getBoundingClientRect().height * 0.56 : 0; },
    isLearned: function (id) { return learned.has(id); },
    onSelect: function (id) { if (id !== current) showPanel(id); }
  });

  // ---------- panel ----------
  function path(id) { var p = [], c = byId[id]; while (c) { p.unshift(c); c = c.parent ? byId[c.parent] : null; } return p; }
  function chip(c) { return '<button class="chip" type="button" data-go="' + c.id + '"><i class="pip d' + c.diff + '"></i>' + esc(c.title) + '</button>'; }

  function intro() {
    return '<div class="intro"><h2>' + T('introTitle') + '</h2><p class="lead">' + T('introLead') + '</p>' +
      '<h3>' + T('introHow') + '</h3><ul class="points">' + T('intro') + '</ul><p class="note">' + T('introNote') + '</p></div>';
  }

  function about() {
    return '<div class="intro"><h2>' + T('aboutTitle') + '</h2><p>' + T('aboutLead') + '</p>' +
      '<h3>' + T('aboutSrc') + '</h3><ul class="points">' + T('about') + '</ul><p class="note">' + T('aboutNote') + '</p></div>';
  }

  function showPanel(id) {
    var panel = $('panel'), host = $('panel-body');
    current = id; panel.scrollTop = 0;
    layoutEl.classList.toggle('has-panel', !!id);
    if (!id) { host.innerHTML = intro(); return; }
    if (id === '__about') { host.innerHTML = about(); layoutEl.classList.add('has-panel'); return; }
    var c = byId[id], h = '';
    h += '<nav class="crumbs" aria-label="' + T('crumbs') + '">' + path(id).map(function (p, i, a) {
      return (i ? '<span class="sep"></span>' : '') + (i < a.length - 1 ? '<a href="#/' + p.id + '" data-go="' + p.id + '">' + esc(p.title) + '</a>' : '<span>' + esc(p.title) + '</span>');
    }).join(' ') + '</nav>';
    h += '<h2>' + esc(c.title) + '</h2>';
    h += '<div class="badges"><span class="badge d' + c.diff + '" title="' + T('difficulty') + '"><span class="pips"><i></i><i></i><i></i></span><b>' + DIFF[c.diff] + '</b></span>';
    if (c.parent) h += '<label class="learn"><input type="checkbox" id="learned"' + (learned.has(id) ? ' checked' : '') + '> ' + T('learned') + '</label>';
    h += '</div>';
    if (c.summary) h += '<p class="lead">' + fmt(c.summary) + '</p>';
    (c.body || []).forEach(function (p) { h += '<p>' + fmt(p) + '</p>'; });
    (c.figures || []).forEach(function (f) {
      h += '<figure><div class="fig"><img src="assets/img/' + f.img + '.webp" alt="' + esc(f.cap) + '" loading="lazy"></div><figcaption>' + esc(f.cap) + '</figcaption></figure>';
    });
    if (c.points && c.points.length) {
      h += '<h3>' + T('secKey') + '</h3><ul class="points">' + c.points.map(function (p) { return '<li>' + fmt(p) + '</li>'; }).join('') + '</ul>';
    }
    (c.notes || []).forEach(function (n) { h += '<p class="note ' + (n.k || '') + '">' + fmt(n.t) + '</p>'; });
    if (c.code && c.code.length) {
      h += '<h3>' + T('secCode') + '</h3>';
      c.code.forEach(function (cb, i) {
        h += '<div class="codebox"><header><span class="src">' + esc(cb.title) + (cb.source ? ' · ' + esc(cb.source) : '') +
          '</span><button type="button" data-copy="' + i + '">' + T('copy') + '</button></header><pre><code>' + window.vkHighlight(cb.text) + '</code></pre></div>';
      });
    }
    var sub = kids[id];
    if (sub.length) h += '<h3>' + T('secSub') + '</h3><div class="chips">' + sub.map(chip).join('') + '</div>';
    if (c.links && c.links.length) h += '<h3>' + T('secRel') + '</h3><div class="chips">' + c.links.map(function (l) { return chip(byId[l]); }).join('') + '</div>';
    var qn = window.VkQuiz.poolSize(id);
    if (qn && c.parent) h += '<h3>' + T('secTest') + '</h3><button class="btn" type="button" data-quiz="' + id + '">' + T('quizOne', { n: qn }) + '</button>';
    host.innerHTML = h;

    var cb = $('learned');
    if (cb) cb.addEventListener('change', function () {
      if (cb.checked) learned.add(id); else learned.delete(id);
      saveLearned(); updateProgress(); graph.refresh();
    });
  }

  $('panel').addEventListener('click', function (e) {
    var t = e.target.closest('[data-go],[data-copy],[data-quiz]'); if (!t) return;
    if (t.hasAttribute('data-go')) { e.preventDefault(); go(t.getAttribute('data-go')); }
    else if (t.hasAttribute('data-quiz')) window.VkQuiz.open(t.getAttribute('data-quiz'));
    else {
      var cb = byId[current].code[+t.getAttribute('data-copy')];
      var done = function () { t.textContent = T('copied'); setTimeout(function () { t.textContent = T('copy'); }, 1400); };
      if (navigator.clipboard) navigator.clipboard.writeText(cb.text).then(done, function () {});
    }
  });
  $('panel-close').addEventListener('click', function () { graph.deselect(); layoutEl.classList.remove('has-panel'); });

  function go(id) {
    if (id === '__about') { current = null; showPanel('__about'); return; }
    if (!byId[id]) return;
    graph.reveal(id); showPanel(id);
    if (location.hash !== '#/' + id) history.replaceState(null, '', '#/' + id);
    $('hint').classList.add('hide');
  }
  window.vkGo = go;
  window.VkQuiz.onOpenConcept(go);

  // ---------- narzędzia ----------
  $('btn-fit').addEventListener('click', function () { graph.fit(); });
  $('btn-expand').addEventListener('click', function () { graph.expandAll(); });
  $('btn-collapse').addEventListener('click', function () { graph.collapseAll(); graph.deselect(); showPanel(null); });
  $('zoom-in').addEventListener('click', function () { graph.zoom(1.25); });
  $('zoom-out').addEventListener('click', function () { graph.zoom(0.8); });
  $('btn-quiz').addEventListener('click', function () { window.VkQuiz.open(null); });
  $('about-link').addEventListener('click', function (e) { e.preventDefault(); go('__about'); });
  $('graph').addEventListener('pointerdown', function () { $('hint').classList.add('hide'); });

  // ---------- wyszukiwarka ----------
  var sIn = $('search'), sOut = $('search-results'), sIdx = -1, sList = [];
  function norm(s) { return s.toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, '').replace(/ł/g, 'l'); }
  function search() {
    var q = norm(sIn.value.trim()); sIdx = -1;
    if (!q) { sOut.hidden = true; return; }
    sList = D.concepts.filter(function (c) { return c.parent && (norm(c.title).indexOf(q) >= 0 || norm((c.keywords || []).join(' ')).indexOf(q) >= 0); }).slice(0, 9);
    sOut.innerHTML = sList.map(function (c, i) {
      return '<li role="option" data-i="' + i + '"><span>' + esc(c.title) + '</span><small>' + DIFF[c.diff] + '</small></li>';
    }).join('') || '<li><small>' + T('noResults') + '</small></li>';
    sOut.hidden = false;
  }
  function pick(i) { var c = sList[i]; if (!c) return; sOut.hidden = true; sIn.value = ''; go(c.id); }
  function mark() { Array.prototype.forEach.call(sOut.children, function (li, i) { li.setAttribute('aria-selected', i === sIdx); }); }
  sIn.addEventListener('input', search);
  sIn.addEventListener('keydown', function (e) {
    if (e.key === 'ArrowDown') { e.preventDefault(); sIdx = Math.min(sList.length - 1, sIdx + 1); mark(); }
    else if (e.key === 'ArrowUp') { e.preventDefault(); sIdx = Math.max(0, sIdx - 1); mark(); }
    else if (e.key === 'Enter') pick(sIdx < 0 ? 0 : sIdx);
    else if (e.key === 'Escape') { sOut.hidden = true; sIn.blur(); }
  });
  sOut.addEventListener('mousedown', function (e) { var li = e.target.closest('li[data-i]'); if (li) { e.preventDefault(); pick(+li.getAttribute('data-i')); } });
  sIn.addEventListener('blur', function () { setTimeout(function () { sOut.hidden = true; }, 120); });
  document.addEventListener('keydown', function (e) {
    if (e.key === '/' && document.activeElement.tagName !== 'INPUT') { e.preventDefault(); sIn.focus(); }
  });

  // ---------- język i podpowiedź ----------
  $('btn-lang').addEventListener('click', function () { window.VkI18n.setLang(window.VkI18n.lang === 'pl' ? 'en' : 'pl'); });
  setTimeout(function () { $('hint').classList.add('hide'); }, 8000);
  $('hint').textContent = T(window.matchMedia && matchMedia('(pointer: coarse)').matches ? 'hintTouch' : 'hint');

  // ---------- start ----------
  updateProgress();
  showPanel(null);
  function fromHash() {
    var m = /^#\/([\w-]+)$/.exec(location.hash);
    if (m && (byId[m[1]] || m[1] === '__about')) go(m[1] === 'about' ? '__about' : m[1]);
    else if (m && m[1] === 'about') go('__about');
    else if (m && m[1] === 'quiz') window.VkQuiz.open(null);
  }
  window.addEventListener('hashchange', fromHash);
  graph.fit(false);
  fromHash();
  document.documentElement.setAttribute('data-ready', '1');
  if (window.__dbg) window.__dbg(graph);
})();
