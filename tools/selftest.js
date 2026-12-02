/* Samotest strony (wstrzykiwany przez tools/qa.py przez Marionette; nie jest częścią strony). */
(function () {
  var out = [], errs = [];
  window.addEventListener('error', function (e) { errs.push(e.message + ' @' + (e.filename || '').split('/').pop() + ':' + e.lineno); });
  function ok(c, m) { out.push((c ? 'PASS ' : 'FAIL ') + m); }
  function sleep(ms) { return new Promise(function (r) { setTimeout(r, ms); }); }
  var D = window.VK_DATA;
  function title(id) { return D.concepts.filter(function (c) { return c.id === id; })[0].title; }

  async function run() {
    await sleep(300);
    // 1. każdy węzeł: reveal -> panel z właściwym tytułem, ikona węzła w DOM i widoczna
    var bad = [];
    for (var i = 0; i < D.concepts.length; i++) {
      var c = D.concepts[i];
      if (!c.parent) continue;
      window.vkGo(c.id);
      await sleep(15);
      var h2 = document.querySelector('#panel-body h2');
      var g = document.querySelector('.node[data-id="' + c.id + '"]');
      if (!h2 || h2.textContent !== c.title) bad.push('panel:' + c.id);
      if (!g || g.style.display === 'none') bad.push('node:' + c.id);
      if (c.code.length && document.querySelectorAll('#panel-body .codebox').length !== c.code.length) bad.push('code:' + c.id);
      if (c.figures.length && document.querySelectorAll('#panel-body figure img').length !== c.figures.length) bad.push('fig:' + c.id);
    }
    ok(bad.length === 0, 'wszystkie ' + (D.concepts.length - 1) + ' pojęć: panel/węzeł/kod/grafiki ' + (bad.length ? bad.slice(0, 8).join(',') : ''));

    // 2. grafiki ładują się
    var figs = []; D.concepts.forEach(function (c) { c.figures.forEach(function (f) { figs.push(f.img); }); });
    var uniq = Array.from(new Set(figs)), failed = [];
    await Promise.all(uniq.map(function (n) { return new Promise(function (res) { var im = new Image(); im.onload = function () { res(); }; im.onerror = function () { failed.push(n); res(); }; im.src = 'assets/img/' + n + '.webp'; }); }));
    ok(failed.length === 0, 'grafiki: ' + uniq.length + ' plików załadowanych ' + failed.join(','));

    // 3. klik: rozwijanie / zwijanie
    document.getElementById('btn-collapse').click(); await sleep(400);
    var vis0 = document.querySelectorAll('.node').length, shown0 = Array.from(document.querySelectorAll('.node')).filter(function (n) { return n.style.display !== 'none'; }).length;
    var gfx = document.querySelector('.node[data-id="gfx"]'); gfx.dispatchEvent(new MouseEvent('click', { bubbles: true })); await sleep(500);
    var shown1 = Array.from(document.querySelectorAll('.node')).filter(function (n) { return n.style.display !== 'none'; }).length;
    ok(shown1 === shown0 + 5, 'klik w "' + title('gfx') + '" rozwija 5 podpojęć (' + shown0 + ' -> ' + shown1 + ')');
    ok(document.querySelector('#panel-body h2').textContent === title('gfx'), 'klik pokazuje panel');
    gfx.dispatchEvent(new MouseEvent('click', { bubbles: true })); await sleep(500);
    var shown2 = Array.from(document.querySelectorAll('.node')).filter(function (n) { return n.style.display !== 'none'; }).length;
    ok(shown2 === shown0, 'ponowny klik zwija (' + shown2 + ')');

    // 4. focus klawiaturą otwiera panel
    var q = document.querySelector('.node[data-id="commands"]'); q.focus(); await sleep(50);
    ok(document.querySelector('#panel-body h2').textContent === title('commands'), 'focus pokazuje panel');

    // 5. motyw
    var t0 = document.documentElement.getAttribute('data-theme'); document.getElementById('btn-theme').click();
    ok(document.documentElement.getAttribute('data-theme') !== t0, 'przełączenie motywu');
    document.getElementById('btn-theme').click();

    // 6. wyszukiwarka
    var s = document.getElementById('search'); s.value = window.VkI18n.lang === 'pl' ? 'semafor' : 'semaphore'; s.dispatchEvent(new Event('input')); await sleep(30);
    ok(document.querySelectorAll('#search-results li[data-i]').length >= 1, 'wyszukiwarka znajduje semafor');
    s.value = 'swap'; s.dispatchEvent(new Event('input')); ok(document.querySelectorAll('#search-results li[data-i]').length >= 1, 'wyszukiwarka znajduje "swap"');

    // 7. quiz od początku do końca
    document.getElementById('btn-quiz').click(); await sleep(50);
    ok(!document.getElementById('quiz').hidden, 'quiz się otwiera');
    document.querySelector('#quiz-body [data-act="start"]').click();
    var n = 0, right = 0, guard = 0;
    while (document.querySelector('#quiz-body .opt') && guard++ < 40) {
      var opts = document.querySelectorAll('#quiz-body .opt'); opts[0].click(); n++;
      if (document.querySelector('#quiz-body .opt.right')) right++;
      document.getElementById('qnext').click(); await sleep(5);
    }
    ok(n === 10 && !!document.querySelector('#quiz-body .score'), 'quiz: ' + n + ' pytań -> ekran wyniku');
    document.getElementById('quiz-close').click();

    // 8. rozmiar quizu / pokrycie pojęć pytaniami
    ok(D.quiz.length >= 60, 'liczba pytań: ' + D.quiz.length);
    var summary = (errs.length ? 'BŁĘDY JS: ' + errs.join(' | ') : 'brak błędów JS');
    ok(errs.length === 0, summary);
    return out;
  }
  window.__selftest = function () { return run().catch(function (e) { out.push('FAIL wyjątek: ' + e.message + ' ' + (e.stack || '')); return out; }); };
})();
