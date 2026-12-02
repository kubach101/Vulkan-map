#!/usr/bin/env python3
"""Buduje docs/js/data.js z modułów tools/content/*.py i waliduje spójność danych.

Użycie:  python3 tools/build_data.py
"""
import importlib.util, glob, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import vk

for f in sorted(glob.glob(os.path.join(HERE, 'content', '[0-9]*.py'))) + sorted(glob.glob(os.path.join(HERE, 'content_en', '[0-9]*.py'))):
    spec = importlib.util.spec_from_file_location(os.path.basename(f)[:-3], f)
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)

C, Q = vk.CONCEPTS, vk.QUIZ
errors = []
ids = [c['id'] for c in C]
dups = {i for i in ids if ids.count(i) > 1}
if dups: errors.append('zduplikowane id: %s' % dups)
byid = {c['id']: c for c in C}
roots = [c for c in C if c['parent'] is None]
if len(roots) != 1 or roots[0]['id'] != vk.ROOT: errors.append('musi być dokładnie jeden korzeń "%s"' % vk.ROOT)

for c in C:
    if c['parent'] is not None and c['parent'] not in byid: errors.append('%s: brak rodzica %s' % (c['id'], c['parent']))
    if c['diff'] not in (1, 2, 3): errors.append('%s: zła trudność' % c['id'])
    for l in c['links']:
        if l not in byid: errors.append('%s: link do nieistniejącego %s' % (c['id'], l))
        if l == c['id']: errors.append('%s: link do siebie' % c['id'])
    for f in c['figures']:
        p = os.path.join(ROOT, 'docs', 'assets', 'img', f['img'] + '.webp')
        if not os.path.exists(p): errors.append('%s: brak grafiki %s' % (c['id'], p))
    if c['parent'] and not c['summary']: errors.append('%s: brak summary' % c['id'])
    if c['parent'] and len(c['body']) == 0: errors.append('%s: brak body' % c['id'])
# cykle
for c in C:
    seen, cur = set(), c
    while cur['parent']:
        if cur['id'] in seen: errors.append('cykl przy %s' % c['id']); break
        seen.add(cur['id']); cur = byid.get(cur['parent'], {'parent': None, 'id': '?'})

for i, q in enumerate(Q):
    tag = 'quiz #%d (%s)' % (i, q['concept'])
    if q['concept'] not in byid: errors.append('%s: nieistniejące pojęcie' % tag)
    if not (2 <= len(q['opts']) <= 4): errors.append('%s: liczba opcji' % tag)
    if not (0 <= q['a'] < len(q['opts'])): errors.append('%s: zły indeks odpowiedzi' % tag)
    if len(set(q['opts'])) != len(q['opts']): errors.append('%s: powtórzone opcje' % tag)
    if not q['why']: errors.append('%s: brak wyjaśnienia' % tag)

if errors and '--partial' in sys.argv:  # podgląd niepełnej treści: porzuć wiszące linki
    for c in C: c['links'] = [l for l in c['links'] if l in byid]
    errors = [e for e in errors if 'nieistniejącego' not in e]
if errors:
    print('BŁĘDY:'); [print(' -', e) for e in errors]; sys.exit(1)

# symetryzacja linków
for c in C:
    for l in list(c['links']):
        if c['id'] not in byid[l]['links']: byid[l]['links'].append(c['id'])


out = os.path.join(ROOT, 'docs', 'js', 'data.js')
data = {'concepts': C, 'quiz': Q}
with open(out, 'w', encoding='utf-8') as fh:
    fh.write('/* Plik generowany przez tools/build_data.py — nie edytuj ręcznie. */\n')
    fh.write('window.VK_DATA = ' + json.dumps(data, ensure_ascii=False, separators=(',', ':')) + ';\n')

# ---------- wersja angielska (overlay) ----------
import re, i18n_en
EN, QEN = vk.EN, vk.QEN
en_errors = []
for c in C:
    t = EN.get(c['id'])
    if not t: en_errors.append('EN: brak tłumaczenia pojęcia %s' % c['id']); continue
    for key in ('body', 'points', 'figures'):
        if len(t[key]) != len(c[key]): en_errors.append('EN %s: %s ma %d elementów, PL %d' % (c['id'], key, len(t[key]), len(c[key])))
    if len(t['notes']) != len(c['notes']): en_errors.append('EN %s: notes %d vs %d' % (c['id'], len(t['notes']), len(c['notes'])))
    if len(t['code']) != len(c['code']): en_errors.append('EN %s: code %d vs %d' % (c['id'], len(t['code']), len(c['code'])))
    if c['parent'] and not t['summary']: en_errors.append('EN %s: brak summary' % c['id'])
for i in EN:
    if i not in byid: en_errors.append('EN: nieznane pojęcie %s' % i)
if len(QEN) != len(Q): en_errors.append('EN quiz: %d pytań vs PL %d' % (len(QEN), len(Q)))
for i, (a, b) in enumerate(zip(Q, QEN)):
    if a['concept'] != b['concept']: en_errors.append('EN quiz #%d: pojęcie %s vs %s' % (i, b['concept'], a['concept'])); break
    if len(a['opts']) != len(b['opts']): en_errors.append('EN quiz #%d (%s): liczba opcji' % (i, a['concept']))

def tr_code(text):
    for pl, en_ in i18n_en.COMMENTS:
        text = text.replace(pl, en_)
    return text
def tr_source(src):
    for pl, en_ in i18n_en.SOURCES:
        src = src.replace(pl, en_)
    return src

polish = re.compile(r'[ąćęłńóśźżĄĆĘŁŃÓŚŹŻ]')
en_concepts = {}
for c in C:
    t = EN.get(c['id'])
    if not t: continue
    codes = []
    for cb, title in zip(c['code'], t['code']):
        txt = tr_code(cb['text'])
        if polish.search(txt): en_errors.append('EN %s: w kodzie zostały polskie znaki: %s' % (c['id'], [l.strip() for l in txt.split('\n') if polish.search(l)][:2]))
        codes.append({'title': title, 'source': tr_source(cb['source']) if cb['source'] else '', 'text': txt})
    figs = [{'img': f['img'], 'cap': cap} for f, cap in zip(c['figures'], t['figures'])]
    notes = [{'t': tt, 'k': n['k']} for n, tt in zip(c['notes'], t['notes'])]
    en_concepts[c['id']] = {'title': t['title'], 'summary': t['summary'], 'body': t['body'], 'points': t['points'], 'notes': notes, 'figures': figs, 'code': codes}
for c in C:
    t = EN.get(c['id'], {})
    for key in ('title', 'summary'):
        if t.get(key) and polish.search(t[key]): en_errors.append('EN %s: polskie znaki w %s' % (c['id'], key))
    for key in ('body', 'points', 'notes', 'figures'):
        for x in t.get(key, []):
            if polish.search(x): en_errors.append('EN %s: polskie znaki w %s' % (c['id'], key)); break
for i, q in enumerate(QEN):
    if polish.search(q['q'] + q['why'] + ''.join(q['opts'])): en_errors.append('EN quiz #%d: polskie znaki' % i)
if en_errors:
    print('BŁĘDY EN:'); [print(' -', e) for e in en_errors[:40]]; sys.exit(1)
out_en = os.path.join(ROOT, 'docs', 'js', 'data.en.js')
with open(out_en, 'w', encoding='utf-8') as fh:
    fh.write('/* Plik generowany przez tools/build_data.py — nie edytuj ręcznie. */\n')
    fh.write('window.VK_DATA_EN = ' + json.dumps({'concepts': en_concepts, 'quiz': [{'q': q['q'], 'opts': q['opts'], 'why': q['why']} for q in QEN]}, ensure_ascii=False, separators=(',', ':')) + ';\n')
print('EN OK: %.1f KB' % (os.path.getsize(out_en) / 1024))

from collections import Counter
print('OK: %d pojęć, %d pytań, %.1f KB' % (len(C), len(Q), os.path.getsize(out) / 1024))
print('trudność:', dict(Counter(c['diff'] for c in C)))
cnt = Counter(q['concept'] for q in Q)
print('pojęcia bez pytań:', [c['id'] for c in C if c['parent'] and c['id'] not in cnt])
