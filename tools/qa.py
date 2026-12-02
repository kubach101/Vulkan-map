#!/usr/bin/env python3
"""Testy w prawdziwej przeglądarce (headless Firefox przez Marionette) + zrzuty ekranu
w wielu rozmiarach ekranu i obu językach.

Wymaga zainstalowanego Firefoksa. Użycie:  python3 tools/qa.py [katalog_na_zrzuty]
"""
import os, subprocess, sys, tempfile, time
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import marionette

shots = sys.argv[1] if len(sys.argv) > 1 else tempfile.mkdtemp(prefix='vk-shots-')
os.makedirs(shots, exist_ok=True)
prof = tempfile.mkdtemp(prefix='vk-ff-')
ff = subprocess.Popen(['firefox', '--headless', '--no-remote', '--marionette', '--profile', prof],
                      stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

# (nazwa, szerokość, wysokość) — telefony, tablety, laptopy, monitor; pion i poziom
SIZES = [('phone-320x568', 320, 568), ('phone-360x640', 360, 640), ('phone-375x667', 375, 667), ('phone-390x844', 390, 844),
         ('phone-414x896', 414, 896), ('phone-land-667x375', 667, 375), ('phone-land-844x390', 844, 390),
         ('tablet-768x1024', 768, 1024), ('tablet-820x1180', 820, 1180), ('tablet-land-1024x768', 1024, 768),
         ('laptop-1280x800', 1280, 800), ('desktop-1920x1080', 1920, 1080)]

LAYOUT_JS = """
var vw = window.innerWidth, vh = window.innerHeight, bad = [];
var de = document.documentElement;
if (de.scrollWidth > vw + 1) bad.push('poziomy scroll strony: ' + de.scrollWidth + ' > ' + vw);
if (document.body.scrollHeight > vh + 1) bad.push('pionowy scroll strony: ' + document.body.scrollHeight + ' > ' + vh);
function inside(sel, name) { var e = document.querySelector(sel); if (!e) { bad.push('brak ' + name); return; }
  var r = e.getBoundingClientRect(); if (r.width === 0 || r.height === 0) { bad.push(name + ' ma zerowy rozmiar'); return; }
  if (r.left < -1 || r.right > vw + 1 || r.top < -1 || r.bottom > vh + 1) bad.push(name + ' poza ekranem: ' + [r.left, r.top, r.right, r.bottom].map(Math.round)); }
inside('#btn-quiz', 'przycisk Quiz'); inside('#btn-theme', 'przycisk motywu'); inside('#btn-lang', 'przycisk języka'); inside('#search', 'wyszukiwarka');
var sel = document.querySelector('.node.selected');
var panel = document.getElementById('panel'), pr = panel.getBoundingClientRect();
if (sel) { var nr = sel.getBoundingClientRect();
  if (nr.right < 0 || nr.left > vw || nr.bottom < 0 || nr.top > vh) bad.push('zaznaczony węzeł poza ekranem');
  else if (pr.width > vw * 0.9 && nr.bottom > pr.top + 2 && pr.top < vh) bad.push('zaznaczony węzeł schowany pod panelem (' + Math.round(nr.bottom) + ' > ' + Math.round(pr.top) + ')');
  else if (pr.width < vw * 0.9 && pr.left > 0 && nr.right > pr.left + 2) bad.push('zaznaczony węzeł pod panelem bocznym'); }
var tb = document.querySelector('.topbar').getBoundingClientRect(); if (tb.height > vh * 0.4) bad.push('pasek górny zajmuje ' + Math.round(tb.height) + 'px');
var small = Array.prototype.filter.call(document.querySelectorAll('.btn, .seg, .chip'), function (b) { var r = b.getBoundingClientRect(); return r.width > 0 && (r.height < 28); });
if (vw < 600 && vh > 520 && small.length) bad.push('małe cele dotyku (<28px): ' + small.slice(0, 3).map(function (b) { return b.textContent.trim().slice(0, 12); }));
return bad;
"""
fails = 0
try:
    for _ in range(40):
        try: m = marionette.M(); break
        except OSError: time.sleep(0.5)
    url = 'file://' + os.path.join(ROOT, 'docs', 'index.html')
    # 1. samotest funkcjonalny w obu językach
    for lang in ('pl', 'en'):
        m.size(1400, 900); m.get(url + '?still&lang=' + lang); time.sleep(0.5)
        m.js(open(os.path.join(HERE, 'selftest.js'), encoding='utf-8').read())
        res = m.ajs('var cb = arguments[arguments.length-1]; window.__selftest().then(cb);')
        print('== samotest [%s]' % lang); print('\n'.join(res))
        fails += sum(l.startswith('FAIL') for l in res)
    # 2. układ w wielu rozmiarach i językach
    print('== układ w rozmiarach ekranu')
    for name, w, h in SIZES:
        for lang in ('pl', 'en'):
            for hash_ in ('', '#/swapchain'):
                m.size(w, h); m.get(url + '?still&lang=' + lang + hash_); m.js('location.reload()'); time.sleep(0.6)
                if not hash_ and False: pass
                bad = m.js(LAYOUT_JS)
                tag = '%s %s %s' % (name, lang, hash_ or '(start)')
                if bad: fails += 1; print('FAIL', tag, '->', '; '.join(bad))
                if lang == 'en' or hash_:
                    m.shot(os.path.join(shots, '%s-%s%s.png' % (name, lang, '-open' if hash_ else '')))
        print('ok  ', name)
    # 3. quiz, o projekcie, tryb ciemny na telefonie
    for name, w, h in [('phone-390x844', 390, 844), ('desktop-1280x800', 1280, 800)]:
        for q, tag in [('?still&lang=en&theme=dark#/quiz', 'quiz-dark'), ('?still&lang=pl#/about', 'about')]:
            m.size(w, h); m.get(url + q); m.js('location.reload()'); time.sleep(0.6)
            m.shot(os.path.join(shots, '%s-%s.png' % (name, tag)))
    print('zrzuty:', shots)
    print('PORAŻKI:', fails)
    sys.exit(1 if fails else 0)
finally:
    ff.terminate()
