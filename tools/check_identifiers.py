#!/usr/bin/env python3
"""Sprawdza, czy identyfikatory Vulkan/GLFW użyte w przykładach kodu istnieją w nagłówkach.
To NIE jest kompilacja: wyłapuje literówki w nazwach funkcji/typów/stałych.

Użycie: python3 tools/check_identifiers.py KATALOG_Z_NAGŁÓWKAMI   (vulkan_core.h, vk_platform.h, glfw3.h)
"""
import json, os, re, sys
hdr = sys.argv[1]
known = set()
for f in os.listdir(hdr):
    if f.endswith('.h'):
        known |= set(re.findall(r'[A-Za-z_][A-Za-z0-9_]*', open(os.path.join(hdr, f), encoding='utf-8', errors='ignore').read()))
d = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'docs', 'js', 'data.js'), encoding='utf-8').read()
data = json.loads(d[d.index('=') + 1:].rstrip().rstrip(';'))
pat = re.compile(r'\b(vk[A-Z]\w*|Vk\w+|VK_\w+|PFN_vk\w+|VKAPI_\w+|glfw[A-Z]\w*|GLFW[A-Z_]\w*)\b')
bad = {}
n = 0
for c in data['concepts']:
    for cb in c['code']:
        text = re.sub(r'"[^"\n]*"', '""', cb['text'])      # pomiń literały napisów
        for t in set(pat.findall(text)):
            n += 1
            if t not in known:
                bad.setdefault(t, []).append(c['id'])
# pola w inicjalizatorach wskazywanych (.pole = ...): tylko informacyjnie, bo część to pola struktur z przykładów
fields = {}
for c in data['concepts']:
    for cb in c['code']:
        for f in re.findall(r'\.([a-z]\w*)\s*=', cb['text']):
            if f not in known: fields.setdefault(f, set()).add(c['id'])
if fields:
    print('pola spoza nagłówków (sprawdź, czy to pola własnych struktur):', ', '.join('%s[%s]' % (f, '/'.join(sorted(v))) for f, v in sorted(fields.items())))
print('sprawdzono %d użyć identyfikatorów' % n)
for t, where in sorted(bad.items()):
    print('BRAK W NAGŁÓWKACH:', t, '->', ', '.join(sorted(set(where))))
sys.exit(1 if bad else 0)
