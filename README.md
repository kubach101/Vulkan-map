# Vulkan w C — interaktywna mapa pojęć

Minimalistyczna strona do nauki Vulkana: graf powiązanych pojęć, który rozwija się po kliknięciu.
Każde pojęcie ma **opis, grafiki z oryginalnego tutoriala, przykład w C i wskaźnik trudności** (podstawowy / średni / zaawansowany).
Strona jest **dwujęzyczna (PL / EN)**: przycisk w prawym górnym rogu przełącza język (domyślnie wg przeglądarki, wybór jest zapamiętywany; `?lang=en` wymusza język) i jest **dostosowana do telefonów i tabletów** (panel opisu jako wysuwany arkusz, obsługa dotyku i szczypania, układ poziomy).
Do tego: **quiz** (69 pytań, losowy, z wyjaśnieniami), **tryb jasny/ciemny**, wyszukiwarka (`/`), zapamiętywanie opanowanych pojęć i nawigacja klawiaturą.

Strona jest czystym HTML/CSS/JS, bez bibliotek i bez kroku budowania, więc działa na GitHub Pages od razu.

## Uruchomienie lokalnie

```sh
python3 -m http.server -d docs 8000   # http://localhost:8000
```

(Strona działa też po otwarciu `docs/index.html` bezpośrednio z dysku.)

## GitHub Pages

Do publikacji służy katalog **`docs/`**, więc PDF, markdown i narzędzia nie trafiają na stronę.

1. Wypchnij repozytorium na GitHuba.
2. *Settings → Pages → Build and deployment → Source: „Deploy from a branch”*.
3. Wybierz gałąź (np. `main`) i folder **`/docs`**, a potem *Save*.

Wszystkie ścieżki w stronie są względne, więc działa pod `https://<użytkownik>.github.io/<repo>/`. Plik `docs/.nojekyll` wyłącza przetwarzanie Jekyllem.
Deep linki: `#/swapchain`, `#/quiz`, `#/about`.

## Struktura

```
docs/                     <- to jest publikowane
  index.html
  css/style.css
  js/graph.js             graf SVG (układ, animacje, pan/zoom, klawiatura)
  js/app.js               panel opisu, wyszukiwarka, motyw, postęp
  js/quiz.js              quiz
  js/highlight.js         kolorowanie składni C/GLSL
  js/i18n.js              teksty interfejsu PL/EN, wybór języka, scalanie danych
  js/data.js              GENEROWANE: pojęcia + pytania (PL)
  js/data.en.js           GENEROWANE: angielskie tłumaczenia (overlay)
  assets/img/*.webp       grafiki wyciągnięte z PDF
tools/
  content/0*.py           TREŚĆ po polsku (pojęcia, kod, quiz) — tu edytujesz
  content_en/0*.py        tłumaczenia angielskie (te same id, te same długości list)
  i18n_en.py              tłumaczenia komentarzy w kodzie i opisów źródeł
  build_data.py           waliduje treść i generuje docs/js/data.js
  vk.py                   pomocnicze funkcje do definiowania treści
  vendor/codotaku/        kopia kodu codotaku (MIT), z której wycinane są przykłady
  qa.py, selftest.js      testy w headless Firefoksie (opcjonalne)
tutorial_converted.md, vulkan_tutorial_en.pdf, prompt.txt   <- materiały źródłowe (poza `docs/`)
```

## Edycja treści

Treść siedzi w `tools/content/*.py`. Pojęcie to wywołanie `concept(id, rodzic, tytuł, trudność, …)`, pytanie to `quiz(…)`.
Każde pojęcie i pytanie musi mieć odpowiednik w `content_en/` (kolejność pytań taka sama); `build_data.py` sprawdza komplet i zgłasza brakujące lub niepasujące elementy oraz polskie znaki w angielskim tekście.
Fragmenty kodu z codotaku są **wycinane z oryginalnych plików** (`fn('renderer.h', 'framebuffersCreate')`), a nie przepisywane.

```sh
python3 tools/build_data.py     # walidacja (rodzice, linki, grafiki, odpowiedzi w quizie) + docs/js/data.js
python3 tools/qa.py             # (opcjonalnie) test w przeglądarce w PL i EN, układ w 12 rozmiarach ekranu (telefony, tablety, laptop, monitor; pion i poziom) + zrzuty; wymaga Firefoksa
```

## Skąd pochodzi treść

- **Opisy i grafiki**: [Vulkan Tutorial](https://vulkan-tutorial.com) (Alexander Overvoorde), licencja **CC BY-SA 4.0**. Teksty są przetłumaczone na polski i skrócone, grafiki pochodzą z PDF. Przerobiona treść tej strony (poza kodem) jest więc również na CC BY-SA 4.0. Listingi z oryginalnego tutoriala są na CC0. Model „Viking room” widoczny na kilku grafikach: autor **nigelgoh**, **CC BY 4.0** (jest to zaznaczone w podpisach grafik i w sekcji „o projekcie”). Tekstura posągu użyta w przykładach: CC0.
- **Kod w C**: [CodesOtakuYT/codotaku_vulkan_tutorial](https://github.com/CodesOtakuYT/codotaku_vulkan_tutorial), © 2022 Codotaku, licencja **MIT** (pełny tekst: `tools/vendor/codotaku/LICENSE`).
- Tam, gdzie codotaku nie ma kodu (walidacja, bufory, deskryptory, tekstury, głębia, mipmapy, MSAA, compute, odtwarzanie swap chaina), przykłady są **adaptacją listingów z Vulkan Tutorial z C++ na C** i są tak oznaczone przy każdym fragmencie.

### Uwagi o przykładach

- W `renderpassCreate` z codotaku brakuje `.dependencyCount = 1` obok `.pDependencies` (zależność byłaby ignorowana). Na stronie pokazana jest wersja poprawiona i oznaczona.
- Kod codotaku ma jedną klatkę w locie (czeka na fence po każdym present). Strona pokazuje to i wersję z dwiema klatkami.
- Tutorial jest z 2016 r. i używa render passów/framebufferów. Nowsze Vulkany mają *dynamic rendering*, o czym jest wzmianka przy render passie.
