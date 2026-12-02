/* Wersje językowe: PL / EN. Wybór: ?lang=, localStorage, język przeglądarki.
 * Łączy dane (data.js + overlay z data.en.js) i tłumaczy statyczne elementy z atrybutami data-i18n*. */
(function () {
  'use strict';
  var lang = 'pl';
  try {
    var q = /[?&]lang=(pl|en)/.exec(location.search);
    var saved = null; try { saved = localStorage.getItem('vk-lang'); } catch (e) {}
    if (q) lang = q[1];
    else if (saved === 'pl' || saved === 'en') lang = saved;
    else lang = /^pl\b/i.test(navigator.language || '') ? 'pl' : 'en';
  } catch (e) {}

  var S = {
    pl: {
      title: 'Vulkan w C — interaktywna mapa pojęć',
      desc: 'Minimalistyczna, interaktywna mapa pojęć Vulkan API z opisami, przykładami w C i quizem.',
      skip: 'Przejdź do grafu', search: 'Szukaj pojęcia…', searchAria: 'Szukaj pojęcia', noResults: 'Brak wyników',
      progress: 'Opanowane pojęcia', quiz: 'Quiz', theme: 'Przełącz motyw jasny/ciemny', themeTitle: 'Motyw',
      langBtn: 'EN', langAria: 'Switch to English', langTitle: 'English',
      graphAria: 'Mapa pojęć', stageAria: 'Graf pojęć Vulkan', legend: 'Legenda', panelAria: 'Opis pojęcia',
      d1: 'Podstawowy', d2: 'Średni', d3: 'Zaawansowany', rel: 'powiązanie',
      expandAll: 'Rozwiń wszystko', collapse: 'Zwiń', fit: 'Dopasuj', zoomIn: 'Przybliż', zoomOut: 'Oddal',
      hint: 'Kliknij pojęcie, aby rozwinąć jego podpojęcia i zobaczyć opis. Przeciągaj, aby przesuwać; kółko myszy lub szczypanie przybliża.',
      hintTouch: 'Dotknij pojęcia, aby rozwinąć podpojęcia i zobaczyć opis. Przeciągnij, aby przesunąć; ściśnij palcami, aby przybliżyć.',
      closePanel: 'Zamknij panel', closeQuiz: 'Zamknij quiz',
      foot: 'Treść: <a href="https://github.com/Overv/VulkanTutorial" rel="noopener">Vulkan Tutorial</a> © Alexander Overvoorde, <a href="https://creativecommons.org/licenses/by-sa/4.0/" rel="noopener">CC BY-SA 4.0</a> <span class="foot-x">(przetłumaczone i skrócone, grafiki z PDF)</span> · Kod w C: <a href="https://github.com/CodesOtakuYT/codotaku_vulkan_tutorial" rel="noopener">codotaku_vulkan_tutorial</a> © 2022 Codotaku, MIT · <a href="#/about" id="about-link">o projekcie</a>',
      level: 'poziom', crumbs: 'Ścieżka', difficulty: 'Poziom trudności', learned: 'opanowane',
      secKey: 'Najważniejsze', secCode: 'Przykład w C', secSub: 'Podpojęcia', secRel: 'Powiązane', secTest: 'Sprawdź się',
      quizOne: 'Quiz z tego pojęcia ({n} pytań)', copy: 'Kopiuj', copied: 'Skopiowano',
      introTitle: 'Mapa pojęć Vulkana',
      introLead: 'Wybierz pojęcie w grafie. Kliknięcie rozwija jego podpojęcia i pokazuje opis, grafiki oraz przykład w C.',
      introHow: 'Jak z tego korzystać',
      intro: '<li>Zacznij od gałęzi <strong>Podstawy</strong>, potem idź zgodnie z kolejnością w kodzie: inicjalizacja → prezentacja → potok → komendy → synchronizacja.</li>' +
        '<li>Kropki przy pojęciu pokazują trudność: <i class="pip d1"></i> podstawowy, <i class="pip d2"></i> średni, <i class="pip d3"></i> zaawansowany.</li>' +
        '<li>Przerywane linie łączą pojęcia z różnych gałęzi, które muszą ze sobą współpracować.</li>' +
        '<li>Klawiatura: <span class="kbd">Tab</span> wybiera węzeł, <span class="kbd">Enter</span> rozwija, strzałki nawigują po drzewie, <span class="kbd">/</span> szuka.</li>' +
        '<li>Oznaczaj opanowane pojęcia (zapisują się w przeglądarce) i sprawdź się w <strong>quizie</strong>.</li>',
      introNote: 'Przykłady kodu pochodzą z projektu <a href="https://github.com/CodesOtakuYT/codotaku_vulkan_tutorial" rel="noopener">codotaku_vulkan_tutorial</a> (C, Vulkan 1.3). Tam, gdzie go brakuje (bufory, tekstury, compute…), fragmenty są adaptacją przykładów z Vulkan Tutorial na C i są tak oznaczone.',
      aboutTitle: 'O projekcie', aboutLead: 'Statyczna strona (HTML/CSS/JS bez zależności), gotowa do GitHub Pages.', aboutSrc: 'Źródła i licencje',
      about: '<li>Opisy i grafiki: <a href="https://vulkan-tutorial.com" rel="noopener">Vulkan Tutorial</a>, © 2015–2023 Alexander Overvoorde, <a href="https://creativecommons.org/licenses/by-sa/4.0/" rel="noopener">CC BY-SA 4.0</a>. Teksty są przetłumaczone i skrócone, a całość strony (poza kodem) udostępniona na tej samej licencji.</li>' +
        '<li>Listingi kodu z oryginalnego tutoriala są na licencji CC0, a tekstura posągu użyta w przykładach jest na CC0.</li>' +
        '<li>Model i tekstura „Viking room”: autor <strong>nigelgoh</strong>, licencja <a href="https://creativecommons.org/licenses/by/4.0/" rel="noopener">CC BY 4.0</a> (grafiki pokazujące ten model są podpisane).</li>' +
        '<li>Kod C w stylu „codotaku”: <a href="https://github.com/CodesOtakuYT/codotaku_vulkan_tutorial" rel="noopener">CodesOtakuYT/codotaku_vulkan_tutorial</a>, © 2022 Codotaku, licencja MIT.</li>',
      aboutNote: 'Oryginalny tutorial jest w C++ i opisuje Vulkana „po staremu” (render passy, framebuffery). Autor sam odsyła do nowszych materiałów: <a href="https://vulkan.org/learn" rel="noopener">vulkan.org/learn</a>.',
      qTitle: 'Quiz', qSub: 'Sprawdź, co zostało w głowie. Pytania są losowe, a po każdej odpowiedzi dostajesz krótkie wyjaśnienie.',
      qScope: 'Zakres', qWithSub: ' (+ podpojęcia)', qAll: 'Cały graf', qLevel: 'Poziom trudności', qAllLevels: 'Wszystkie', qCount: 'Liczba pytań',
      qAvail: 'Dostępnych pytań', qBest: 'najlepszy wynik', qStart: 'Start', qQuestion: 'Pytanie', qRight: 'Dobrze.', qWrong: 'Niestety nie.',
      qSee: 'Zobacz', qNext: 'Dalej', qResult: 'Zobacz wynik', qResultTitle: 'Wynik', qGreat: 'Świetnie!', qGood: 'Całkiem dobrze.', qRevisit: 'Warto wrócić do mapy pojęć.',
      qReview: 'Do powtórki', qSettings: 'Zmień ustawienia', qAgain: 'Jeszcze raz'
    },
    en: {
      title: 'Vulkan in C — an interactive concept map',
      desc: 'A minimalist, interactive concept map of the Vulkan API with descriptions, C examples and a quiz.',
      skip: 'Skip to the graph', search: 'Search concepts…', searchAria: 'Search concepts', noResults: 'No results',
      progress: 'Concepts mastered', quiz: 'Quiz', theme: 'Toggle light/dark theme', themeTitle: 'Theme',
      langBtn: 'PL', langAria: 'Przełącz na polski', langTitle: 'Polski',
      graphAria: 'Concept map', stageAria: 'Vulkan concept graph', legend: 'Legend', panelAria: 'Concept description',
      d1: 'Basic', d2: 'Intermediate', d3: 'Advanced', rel: 'related',
      expandAll: 'Expand all', collapse: 'Collapse', fit: 'Fit', zoomIn: 'Zoom in', zoomOut: 'Zoom out',
      hint: 'Click a concept to expand its subconcepts and see its description. Drag to pan; the mouse wheel or a pinch zooms.',
      hintTouch: 'Tap a concept to expand its subconcepts and see its description. Drag to pan; pinch to zoom.',
      closePanel: 'Close panel', closeQuiz: 'Close quiz',
      foot: 'Content: <a href="https://github.com/Overv/VulkanTutorial" rel="noopener">Vulkan Tutorial</a> © Alexander Overvoorde, <a href="https://creativecommons.org/licenses/by-sa/4.0/" rel="noopener">CC BY-SA 4.0</a> <span class="foot-x">(adapted and shortened, figures from the PDF)</span> · C code: <a href="https://github.com/CodesOtakuYT/codotaku_vulkan_tutorial" rel="noopener">codotaku_vulkan_tutorial</a> © 2022 Codotaku, MIT · <a href="#/about" id="about-link">about</a>',
      level: 'level', crumbs: 'Path', difficulty: 'Difficulty level', learned: 'mastered',
      secKey: 'Key points', secCode: 'C example', secSub: 'Subconcepts', secRel: 'Related', secTest: 'Test yourself',
      quizOne: 'Quiz on this concept ({n} questions)', copy: 'Copy', copied: 'Copied',
      introTitle: 'The Vulkan concept map',
      introLead: 'Pick a concept in the graph. Clicking it expands its subconcepts and shows the description, figures and a C example.',
      introHow: 'How to use it',
      intro: '<li>Start with the <strong>Basics</strong> branch, then follow the order of the code: initialization → presentation → pipeline → commands → synchronization.</li>' +
        '<li>The dots next to a concept show its difficulty: <i class="pip d1"></i> basic, <i class="pip d2"></i> intermediate, <i class="pip d3"></i> advanced.</li>' +
        '<li>Dashed lines link concepts from different branches that have to work together.</li>' +
        '<li>Keyboard: <span class="kbd">Tab</span> selects a node, <span class="kbd">Enter</span> expands it, arrow keys move around the tree, <span class="kbd">/</span> searches.</li>' +
        '<li>Mark concepts as mastered (saved in your browser) and test yourself in the <strong>quiz</strong>.</li>',
      introNote: 'The code examples come from the <a href="https://github.com/CodesOtakuYT/codotaku_vulkan_tutorial" rel="noopener">codotaku_vulkan_tutorial</a> project (C, Vulkan 1.3). Where it has nothing (buffers, textures, compute…), the snippets are adapted from the Vulkan Tutorial examples to C and labelled as such.',
      aboutTitle: 'About', aboutLead: 'A static site (HTML/CSS/JS, no dependencies), ready for GitHub Pages.', aboutSrc: 'Sources and licenses',
      about: '<li>Descriptions and figures: <a href="https://vulkan-tutorial.com" rel="noopener">Vulkan Tutorial</a>, © 2015–2023 Alexander Overvoorde, <a href="https://creativecommons.org/licenses/by-sa/4.0/" rel="noopener">CC BY-SA 4.0</a>. The texts are adapted and shortened, and the whole site (apart from the code) is released under the same license.</li>' +
        '<li>The code listings of the original tutorial are CC0, and the statue texture used in the examples is CC0.</li>' +
        '<li>The "Viking room" model and texture: author <strong>nigelgoh</strong>, license <a href="https://creativecommons.org/licenses/by/4.0/" rel="noopener">CC BY 4.0</a> (figures showing this model are credited).</li>' +
        '<li>C code in the "codotaku" style: <a href="https://github.com/CodesOtakuYT/codotaku_vulkan_tutorial" rel="noopener">CodesOtakuYT/codotaku_vulkan_tutorial</a>, © 2022 Codotaku, MIT license.</li>',
      aboutNote: 'The original tutorial is in C++ and describes Vulkan "the old way" (render passes, framebuffers). Its author points to newer material: <a href="https://vulkan.org/learn" rel="noopener">vulkan.org/learn</a>.',
      qTitle: 'Quiz', qSub: 'Check what stuck. Questions are random, and after every answer you get a short explanation.',
      qScope: 'Scope', qWithSub: ' (+ subconcepts)', qAll: 'Whole graph', qLevel: 'Difficulty level', qAllLevels: 'All', qCount: 'Number of questions',
      qAvail: 'Available questions', qBest: 'best score', qStart: 'Start', qQuestion: 'Question', qRight: 'Correct.', qWrong: 'Not quite.',
      qSee: 'See', qNext: 'Next', qResult: 'See the result', qResultTitle: 'Result', qGreat: 'Great!', qGood: 'Pretty good.', qRevisit: 'Worth revisiting the concept map.',
      qReview: 'To review', qSettings: 'Change settings', qAgain: 'Try again'
    }
  };

  function t(key, vars) {
    var s = (S[lang] && S[lang][key] != null) ? S[lang][key] : (S.pl[key] != null ? S.pl[key] : key);
    if (vars) for (var k in vars) s = s.replace('{' + k + '}', vars[k]);
    return s;
  }

  // ---- dane: PL + overlay EN ----
  var D = window.VK_DATA, EN = window.VK_DATA_EN;
  if (lang === 'en' && EN) {
    D.concepts = D.concepts.map(function (c) {
      var e = EN.concepts[c.id]; if (!e) return c;
      var m = {}; for (var k in c) m[k] = c[k];
      for (var k2 in e) m[k2] = e[k2];
      return m;
    });
    D.quiz = D.quiz.map(function (q, i) {
      var e = EN.quiz[i]; if (!e) return q;
      return { concept: q.concept, a: q.a, q: e.q, opts: e.opts, why: e.why };
    });
  }

  // ---- statyczny HTML ----
  document.documentElement.lang = lang;
  document.title = t('title');
  var md = document.querySelector('meta[name="description"]'); if (md) md.setAttribute('content', t('desc'));
  function apply() {
    Array.prototype.forEach.call(document.querySelectorAll('[data-i18n]'), function (el) { el.textContent = t(el.getAttribute('data-i18n')); });
    Array.prototype.forEach.call(document.querySelectorAll('[data-i18n-html]'), function (el) { el.innerHTML = t(el.getAttribute('data-i18n-html')); });
    ['placeholder', 'aria-label', 'title'].forEach(function (a) {
      Array.prototype.forEach.call(document.querySelectorAll('[data-i18n-' + a + ']'), function (el) { el.setAttribute(a, t(el.getAttribute('data-i18n-' + a))); });
    });
  }
  apply();

  function setLang(l) {
    try { localStorage.setItem('vk-lang', l); } catch (e) {}
    var u = location.search.replace(/[?&]lang=(pl|en)/, '');
    if (u && u.charAt(0) === '&') u = '?' + u.slice(1);
    history.replaceState(null, '', location.pathname + u + location.hash);
    location.reload();
  }

  window.VkI18n = { lang: lang, t: t, apply: apply, setLang: setLang };
})();
