"""Pomocnicze funkcje do definiowania treści (pojęcia, kod, quiz)."""
import os, re, textwrap

HERE = os.path.dirname(os.path.abspath(__file__))
VENDOR = os.path.join(HERE, 'vendor', 'codotaku', 'src')

CONCEPTS = []
QUIZ = []
ROOT = 'vulkan'


def concept(id, parent, title, diff, summary, body=None, points=None, notes=None,
            code=None, figures=None, links=None, keywords=None):
    CONCEPTS.append(dict(id=id, parent=parent, title=title, diff=diff, summary=summary,
                         body=body or [], points=points or [], notes=notes or [],
                         code=code or [], figures=figures or [], links=links or [],
                         keywords=keywords or []))


def note(text, kind=''):
    return dict(t=text, k=kind)


def fig(img, cap):
    return dict(img=img, cap=cap)


def quiz(concept, q, opts, a, why):
    """opts: lista odpowiedzi, a: indeks poprawnej."""
    QUIZ.append(dict(concept=concept, q=q, opts=opts, a=a, why=why))


# ---- kod ----
def _clean(t):
    return textwrap.dedent(t).strip('\n').rstrip() + '\n'


def code(title, text, source=None):
    """Własny/adaptowany fragment. source: opis pochodzenia."""
    return dict(title=title, source=source or 'adaptacja z Vulkan Tutorial (C++ → C)', text=_clean(text))


def fn(file, *names, title=None, replace=()):
    """Wycina funkcje (po nazwie) z kodu codotaku — bez przepisywania ręcznego."""
    path = os.path.join(VENDOR, file)
    src = open(path, encoding='utf-8').read()
    parts = []
    for name in names:
        m = re.search(r'^(?:static )?[A-Za-z_][\w \*]*?\b' + re.escape(name) + r'\(.*?\) \{\n.*?^\}', src, re.S | re.M)
        if not m:
            raise SystemExit('Nie znaleziono funkcji %s w %s' % (name, file))
        parts.append(m.group(0))
    text = '\n\n'.join(parts) + '\n'
    for old, new in replace:
        if old not in text:
            raise SystemExit('replace: brak %r w %s %s' % (old, file, names))
        text = text.replace(old, new)
    return dict(title=title or ', '.join(names), source='codotaku_vulkan_tutorial · src/%s (MIT)' % file, text=text)


def snippet(file, start, end, title, replace=()):
    """Wycina zakres tekstu od `start` do (włącznie) `end` z pliku codotaku."""
    src = open(os.path.join(VENDOR, file), encoding='utf-8').read()
    i = src.index(start); i = src.rfind('\n', 0, i) + 1; j = src.index(end, i) + len(end)
    text = textwrap.dedent(src[i:j]).rstrip() + '\n'
    for old, new in replace:
        if old not in text:
            raise SystemExit('replace: brak %r' % old)
        text = text.replace(old, new)
    text = re.sub(r'[ \t]+\\$', lambda m: ' \\', text, flags=re.M)   # zwiń szerokie wyrównanie `\` w makrach
    return dict(title=title, source='codotaku_vulkan_tutorial · src/%s (MIT)' % file, text=text)


def raw(relpath, title, source=None):
    """Cały plik z tools/vendor/codotaku (np. CMakeLists.txt)."""
    path = os.path.join(os.path.dirname(VENDOR), relpath)
    return dict(title=title, source=source or 'codotaku_vulkan_tutorial · %s (MIT)' % relpath,
                text=open(path, encoding='utf-8').read().rstrip() + '\n')


# ---- tłumaczenia angielskie (overlay) ----
EN = {}
QEN = []


def en(id, title, summary, body=None, points=None, notes=None, figures=None, code=None):
    """Angielskie teksty pojęcia. Listy muszą mieć tyle samo elementów co polski oryginał
    (build_data.py to sprawdza). code = lista tytułów fragmentów kodu."""
    EN[id] = dict(title=title, summary=summary, body=body or [], points=points or [],
                  notes=notes or [], figures=figures or [], code=code or [])


def qen(concept, q, opts, why):
    """Angielska wersja pytania; kolejność wywołań musi być taka jak quiz() po polsku."""
    QEN.append(dict(concept=concept, q=q, opts=opts, why=why))
