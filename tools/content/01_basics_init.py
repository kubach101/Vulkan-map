from vk import concept, note, fig, quiz, code, fn, snippet, raw

# ============================================================ KORZEŃ
concept('vulkan', None, 'Vulkan', 1,
    'Niskopoziomowe, wieloplatformowe API do grafiki 3D i obliczeń na GPU.',
    ['Ta mapa układa pojęcia w kolejności, w jakiej spotkasz je pisząc pierwszy program: od instancji, przez okno i swap chain, potok graficzny, komendy i synchronizację, po bufory, tekstury, głębię i funkcje zaawansowane.'])

# ============================================================ PODSTAWY
concept('basics', 'vulkan', 'Podstawy', 1,
    'Czym jest Vulkan i jak wygląda praca z jego API, zanim napiszesz pierwszą linię kodu.',
    ['Vulkan wymaga od programisty jawnego opisania wszystkiego: urządzenia, pamięci, stanu potoku i synchronizacji. W zamian dostajesz przewidywalną wydajność i pełną kontrolę. Tę gałąź warto przeczytać jako pierwszą.'])

concept('what-is-vulkan', 'basics', 'Czym jest Vulkan', 1,
    'API zaprojektowane od zera dla nowoczesnych GPU: jawne, rozwlekłe, z minimum domysłów po stronie sterownika.',
    ['Starsze API (OpenGL, Direct3D 11) powstały, gdy karty graficzne miały głównie funkcje stałe. Nowe możliwości doklejano do istniejących abstrakcji, więc sterownik musiał zgadywać intencje programisty. Stąd tyle aktualizacji sterowników „pod gry” i różnice między producentami, np. w akceptowanej składni shaderów.',
     'Vulkan rozwiązuje te problemy: intencje opisujesz jawnie (bardziej rozbudowane API, mniej pracy dla sterownika), komendy można tworzyć i wysyłać z wielu wątków naraz, shadery to jeden standardowy bytecode (SPIR-V) zamiast kompilatorów w każdym sterowniku, a grafika i obliczenia (compute) są w jednym API.',
     'Cena? Wszystko ustawiasz od zera: bufor klatki, pamięć buforów i tekstur, synchronizację. Sterownik robi znacznie mniej „za Ciebie”, więc błędy rzadko kończą się czytelnym wyjątkiem.'],
    points=['Wieloplatformowość: Windows, Linux, Android (oraz macOS/iOS przez warstwę MoltenVK).',
            'Jawność zamiast domysłów sterownika: dużo kodu, ale przewidywalna wydajność.',
            'Nie dla każdego. Jeśli interesuje Cię tworzenie gier, a nie sama grafika, rozważ silnik (Unreal, Unity) albo OpenGL.'],
    code=[fn('main.c', 'main', title='Szkielet programu: konfiguracja → init → loop → cleanup', replace=[('(VkComponentMapping) {}', '(VkComponentMapping) {0}')])],
    notes=[note('Tutorial, z którego pochodzą opisy, powstał w 2016 r. i sam autor zaznacza, że nie pokazuje dziś najlepszych praktyk (np. render passy zastąpiło dynamic rendering). Aktualne materiały: vulkan.org/learn.', 'warn')],
    keywords=['wstęp', 'opengl', 'direct3d', 'wprowadzenie'])
quiz('what-is-vulkan', 'Co z poniższych jest głównym celem projektowym Vulkana w porównaniu z OpenGL?',
     ['Jawne opisanie intencji, by sterownik nie musiał zgadywać', 'Automatyczne zarządzanie pamięcią GPU', 'Działanie wyłącznie na kartach jednego producenta', 'Zastąpienie shaderów funkcjami stałymi'], 0,
     'Vulkan jest bardziej rozwlekły właśnie po to, by zmniejszyć narzut sterownika i uczynić wydajność przewidywalną. Pamięć i synchronizację zarządzasz sam.')
quiz('what-is-vulkan', 'W jakim formacie Vulkan przyjmuje shadery?',
     ['SPIR-V (bytecode)', 'Zwykły tekst GLSL', 'HLSL wyłącznie na Windows', 'Pliki .cubin'], 0,
     'Standardowy bytecode SPIR-V zmniejsza różnice między sterownikami, bo nie każdy sterownik musi implementować własny kompilator GLSL.')

concept('big-picture', 'basics', 'Trójkąt w 8 krokach', 1,
    'Przegląd wszystkich składników potrzebnych do narysowania pierwszego trójkąta.',
    ['Każde pojęcie z tej mapy to jeden z poniższych kroków albo jego rozwinięcie. Gdy zgubisz się w szczegółach, wróć tutaj, żeby zobaczyć, gdzie jesteś w całym obrazie.',
     'Osobliwość Vulkana: prawie cała konfiguracja potoku graficznego musi być znana z góry. Zmiana shadera albo układu wierzchołków oznacza utworzenie nowego obiektu potoku. Za to sterownik może zoptymalizować wszystko z wyprzedzeniem, a duże zmiany stanu są jawne.'],
    points=['**1.** `VkInstance` i wybór karty graficznej (`VkPhysicalDevice`).',
            '**2.** Urządzenie logiczne `VkDevice` i kolejka `VkQueue`.',
            '**3.** Okno, `VkSurfaceKHR` i swap chain (`VkSwapchainKHR`).',
            '**4.** Widoki obrazów (`VkImageView`) i framebuffery (`VkFramebuffer`).',
            '**5.** Render pass: jakie obrazy i jak ich używamy.',
            '**6.** Potok graficzny (`VkPipeline`): shadery i stan karty.',
            '**7.** Pula komend i bufor komend (`VkCommandBuffer`) z komendami rysowania.',
            '**8.** Pętla główna: pobierz obraz → wyślij komendy → pokaż obraz, z semaforami pilnującymi kolejności.'],
    code=[fn('application.h', 'init', 'cleanup', title='Kroki z listy w kodzie: init i cleanup (odwrotna kolejność)')],
    links=['instance', 'physical-device', 'logical-device', 'swapchain', 'image-view', 'framebuffer', 'render-pass', 'graphics-pipeline', 'command-buffer', 'semaphore'],
    keywords=['pierwszy trójkąt', 'przegląd', 'overview', 'hello triangle'])
quiz('big-picture', 'Który obiekt opisuje, jakiego typu obrazy są używane w renderowaniu i jak traktować ich zawartość (np. wyczyścić przed rysowaniem)?',
     ['Render pass', 'Command pool', 'Semafor', 'Warstwa walidacji'], 0,
     'Render pass opisuje typ załączników i ich użycie, a framebuffer wiąże konkretne obrazy z tymi „slotami”.')
quiz('big-picture', 'Dlaczego w Vulkanie zmiana shadera zwykle oznacza utworzenie nowego VkPipeline?',
     ['Prawie cały stan potoku jest ustalany z góry, a nie zmieniany dynamicznie', 'Bo shadery są kompilowane przy każdej klatce', 'Bo potok jest przypisany do jednego okna', 'Bo Vulkan nie pozwala na więcej niż jeden shader'], 0,
     'To odpowiednik kompilacji „ahead of time”: więcej pracy z góry, za to lepsze optymalizacje i przewidywalność. Dynamicznie można zmieniać tylko kilka rzeczy, np. viewport.')

concept('api-conventions', 'basics', 'Konwencje API', 1,
    'Jak wyglądają nazwy, struktury `CreateInfo`, `sType`, `pNext` i kody błędów `VkResult`.',
    ['Funkcje mają prefiks `vk`, typy (struktury i enumy) `Vk`, a stałe `VK_`. Parametry do większości funkcji przekazujesz w strukturach, np. obiekty tworzysz wzorcem `Vk…CreateInfo` + `vkCreate…`. W C bardzo pomagają inicjalizatory wskazywane (`.pole = …`) i literały złożone `&(VkX){…}`.',
     'Wiele struktur wymaga wpisania własnego typu w pole `sType`, a `pNext` może wskazywać strukturę rozszerzenia (zwykle NULL). Funkcje tworzące i niszczące obiekty przyjmują też `VkAllocationCallbacks*`, czyli własny alokator pamięci sterownika (zwykle NULL).',
     'Prawie każda funkcja zwraca `VkResult`: `VK_SUCCESS` albo kod błędu. Warto sprawdzać każdy wynik, np. makrem jak `EXPECT` poniżej.'],
    points=['Każdemu `vkCreate…` odpowiada `vkDestroy…`; zasoby niszcz w odwrotnej kolejności niż powstawały.',
            'Wzorzec „dwóch wywołań”: najpierw pytasz o liczbę elementów (`NULL` jako wyjście), potem o same elementy.'],
    code=[snippet('utils.h', '#define EXPECT', '\n}\n', 'Makro sprawdzające VkResult', replace=[]),
          fn('renderer.h', 'syncObjectsCreate', title='Typowy wzorzec: CreateInfo jako literał złożony')],
    keywords=['vkresult', 'stype', 'pnext', 'createinfo', 'makro'])
quiz('api-conventions', 'Do czego służy pole sType w strukturach Vulkana?',
     ['Informuje, jakiego typu jest dana struktura (potrzebne m.in. dla pNext)', 'Wybiera typ karty graficznej', 'Określa typ shadera', 'Ustala liczbę wątków'], 0,
     'Sterownik odczytuje sType, by rozpoznać strukturę, zwłaszcza w łańcuchach rozszerzeń przez pNext.')

concept('validation-layers', 'basics', 'Warstwy walidacji', 2,
    'Opcjonalne warstwy, które sprawdzają użycie API i raportują błędy. Bez nich Vulkan zwykle po prostu się wywala.',
    ['Vulkan ma minimalny narzut i prawie nie sprawdza błędów, a pomyłka w parametrze kończy się niezdefiniowanym zachowaniem. Dlatego istnieją warstwy walidacji (`VK_LAYER_KHRONOS_validation` z Vulkan SDK), które „wpinają się” między aplikację a sterownik i sprawdzają parametry, wycieki obiektów oraz zależności między wątkami.',
     'Włączasz je przy tworzeniu instancji (`ppEnabledLayerNames`). Komunikaty trafiają do funkcji zwrotnej, którą rejestrujesz przez rozszerzenie `VK_EXT_debug_utils` (obiekt `VkDebugUtilsMessengerEXT`). Warstwy włączaj tylko w wersji debug, bo kosztują wydajność.',
     'Warto dołączyć strukturę komunikatora do `pNext` w `VkInstanceCreateInfo`, żeby łapać błędy także z samego `vkCreateInstance` i `vkDestroyInstance`.'],
    points=['Zawsze rozwijaj z włączonymi warstwami walidacji.',
            'Rozszerzenie `VK_EXT_debug_utils` trzeba dopisać do listy rozszerzeń instancji.',
            'Funkcje rozszerzeń pobierasz przez `vkGetInstanceProcAddr`.'],
    code=[code('Włączenie warstwy i komunikatora debug', '''
        const char *layers[] = { "VK_LAYER_KHRONOS_validation" };
        const char *exts[]   = { VK_EXT_DEBUG_UTILS_EXTENSION_NAME /* + rozszerzenia z GLFW */ };

        static VKAPI_ATTR VkBool32 VKAPI_CALL debugCallback(
                VkDebugUtilsMessageSeverityFlagBitsEXT severity,
                VkDebugUtilsMessageTypeFlagsEXT type,
                const VkDebugUtilsMessengerCallbackDataEXT *data, void *user) {
            fprintf(stderr, "validation: %s\\n", data->pMessage);
            return VK_FALSE; // VK_TRUE przerwałoby wywołanie, które wywołało komunikat
        }

        VkDebugUtilsMessengerCreateInfoEXT dbg = {
            .sType = VK_STRUCTURE_TYPE_DEBUG_UTILS_MESSENGER_CREATE_INFO_EXT,
            .messageSeverity = VK_DEBUG_UTILS_MESSAGE_SEVERITY_WARNING_BIT_EXT |
                               VK_DEBUG_UTILS_MESSAGE_SEVERITY_ERROR_BIT_EXT,
            .messageType = VK_DEBUG_UTILS_MESSAGE_TYPE_GENERAL_BIT_EXT |
                           VK_DEBUG_UTILS_MESSAGE_TYPE_VALIDATION_BIT_EXT |
                           VK_DEBUG_UTILS_MESSAGE_TYPE_PERFORMANCE_BIT_EXT,
            .pfnUserCallback = debugCallback,
        };

        VkInstanceCreateInfo info = {
            .sType = VK_STRUCTURE_TYPE_INSTANCE_CREATE_INFO,
            .pNext = &dbg,                       // błędy z create/destroy instance
            .enabledLayerCount = 1,
            .ppEnabledLayerNames = layers,
            .enabledExtensionCount = 1,
            .ppEnabledExtensionNames = exts,
            /* .pApplicationInfo = ... */
        };

        // Sam komunikator: funkcję rozszerzenia trzeba pobrać ręcznie
        PFN_vkCreateDebugUtilsMessengerEXT create =
            (PFN_vkCreateDebugUtilsMessengerEXT) vkGetInstanceProcAddr(instance, "vkCreateDebugUtilsMessengerEXT");
        VkDebugUtilsMessengerEXT messenger;
        create(instance, &dbg, NULL, &messenger);
        ''')],
    links=['instance'], keywords=['debug', 'błędy', 'walidacja', 'debug utils'])
quiz('validation-layers', 'Jak w kodzie włączasz warstwy walidacji?',
     ['Podając ich nazwy w VkInstanceCreateInfo (ppEnabledLayerNames)', 'Wywołując vkEnableValidation()', 'Kompilując shadery z flagą -g', 'Przez zmianę trybu present'], 0,
     'Warstwy włącza się przy tworzeniu instancji. Komunikaty odbiera funkcja zwrotna zarejestrowana przez VK_EXT_debug_utils.')

concept('dev-environment', 'basics', 'Środowisko pracy', 1,
    'Vulkan SDK, biblioteka okna (GLFW), kompilator shaderów (glslc) i system budowania.',
    ['Potrzebujesz karty i sterownika z obsługą Vulkana oraz **Vulkan SDK** od LunarG: nagłówki, loader, warstwy walidacji i narzędzia. Okno i powierzchnię renderowania zapewnia **GLFW**. Matematykę (macierze) w C możesz robić np. biblioteką cglm; tutorial dla C++ używa GLM.',
     'Shadery pisze się w GLSL i kompiluje do SPIR-V programem `glslc` (z Google shaderc) albo `glslangValidator`. Na Fedorze: `sudo dnf install glslc`. Kod przykładów zbudujesz CMakiem, linkując biblioteki `glfw` i `vulkan`.'],
    points=['Sprawdź instalację: `vulkaninfo` pokaże urządzenia, a `glslc` bez argumentów powinien zgłosić brak plików wejściowych.',
            'Kompilacja shaderów: `glslc shader.vert -o vert.spv` oraz `glslc shader.frag -o frag.spv`.'],
    code=[raw('CMakeLists.txt', 'CMake dla projektu w C (GLFW + Vulkan)')],
    keywords=['sdk', 'glfw', 'cmake', 'glslc', 'instalacja', 'linux', 'windows'])
quiz('dev-environment', 'Którym narzędziem kompiluje się shadery GLSL do bytecode’u SPIR-V?',
     ['glslc (lub glslangValidator)', 'vulkaninfo', 'cmake', 'gdb'], 0,
     'glslc i glslangValidator zamieniają GLSL w SPIR-V, który dopiero wczytuje się do VkShaderModule.')

# ============================================================ INICJALIZACJA
concept('init', 'vulkan', 'Inicjalizacja', 1,
    'Pierwsze trzy obiekty każdego programu: instancja, karta graficzna i urządzenie logiczne z kolejką.',
    ['Zanim cokolwiek narysujesz, musisz „przywitać się” z Vulkanem: utworzyć instancję, wybrać fizyczne urządzenie (GPU), zdecydować, z których rodzin kolejek skorzystasz, i stworzyć urządzenie logiczne, przez które pójdą wszystkie dalsze polecenia.'],
    links=['surface'])

concept('instance', 'init', 'Instancja (VkInstance)', 1,
    'Połączenie aplikacji z biblioteką Vulkan; punkt wyjścia do wszystkiego.',
    ['Aplikację Vulkana zaczynasz od `VkInstance`. Tworzysz ją, opisując swoją aplikację (`VkApplicationInfo`: nazwa, nazwa silnika, żądana wersja API) oraz rozszerzenia, których będziesz używać. Rozszerzenia wymagane do okna podpowiada GLFW funkcją `glfwGetRequiredInstanceExtensions`.',
     'Dopiero z instancji możesz zapytać o dostępny sprzęt. Na końcu zniszczysz ją jako ostatni obiekt (po urządzeniu logicznym).'],
    points=['`apiVersion` wybiera minimalną wersję Vulkana (np. `VK_API_VERSION_1_3`).',
            'Rozszerzenia (np. powierzchni okna) i warstwy (walidacja) włączasz właśnie tutaj.',
            'Instancja jest globalna, a urządzenia logiczne są od niej zależne.'],
    code=[fn('context.h', 'instanceCreate', 'contextDestroy', title='Tworzenie i niszczenie instancji')],
    links=['validation-layers', 'physical-device', 'surface'], keywords=['vkcreateinstance', 'applicationinfo', 'rozszerzenia'])
quiz('instance', 'Skąd w tym przykładzie bierze się lista rozszerzeń instancji potrzebnych do okna?',
     ['Z glfwGetRequiredInstanceExtensions', 'Z pliku konfiguracyjnego sterownika', 'Z vkGetPhysicalDeviceFeatures', 'Z nazwy aplikacji'], 0,
     'GLFW wie, jakich rozszerzeń WSI wymaga dana platforma, więc podpowiada je funkcją glfwGetRequiredInstanceExtensions.')

concept('physical-device', 'init', 'Urządzenie fizyczne (GPU)', 2,
    'Reprezentacja konkretnej karty graficznej, którą odpytujesz o możliwości i wybierasz do pracy.',
    ['Po utworzeniu instancji wyliczasz karty zgodne z Vulkanem funkcją `vkEnumeratePhysicalDevices` (wzorzec „dwóch wywołań”: najpierw liczba, potem lista). Każdy `VkPhysicalDevice` możesz zapytać o właściwości (nazwa, typ, limity, wielkość VRAM) i wspierane funkcje (`VkPhysicalDeviceFeatures`).',
     'Można wybrać urządzenie według wymagań, np. preferować kartę dedykowaną, albo wymagać wsparcia dla danej rodziny kolejek lub funkcji (jak anizotropia). Urządzenie fizyczne jest tylko opisem sprzętu. Samo nie wykonuje poleceń, to robi dopiero urządzenie logiczne.'],
    points=['Obiektu `VkPhysicalDevice` nie niszczysz: należy do instancji.',
            'Kryteria wyboru: typ GPU (dyskretne/zintegrowane), limity, funkcje, rozszerzenia, rodziny kolejek.'],
    notes=[note('Przykład z codotaku bierze pierwszą napotkaną kartę. Dla prostoty to wystarczy, ale w realnym programie warto ocenić urządzenia.', 'warn')],
    code=[fn('context.h', 'physicalDeviceSelect', title='Pobranie pierwszego urządzenia')],
    links=['queue-families', 'logical-device'], keywords=['gpu', 'karta graficzna', 'vkenumeratephysicaldevices'])
quiz('physical-device', 'Czym jest VkPhysicalDevice?',
     ['Uchwytem opisującym konkretną kartę graficzną, którego sam nie niszczysz', 'Obiektem do wykonywania komend rysowania', 'Kolejką komend', 'Kopią pamięci VRAM'], 0,
     'To opis sprzętu powiązany z instancją. Komendy wykonuje dopiero VkDevice (urządzenie logiczne).')

concept('queue-families', 'init', 'Rodziny kolejek', 2,
    'Zbiory kolejek obsługujące określone rodzaje operacji: grafika, compute, transfer, prezentacja.',
    ['Prawie wszystko w Vulkanie (rysowanie, kopiowanie pamięci) wykonuje się asynchronicznie, wysyłając komendy do kolejki. Kolejki pochodzą z **rodzin kolejek**, a każda rodzina obsługuje określony zestaw operacji (`VK_QUEUE_GRAPHICS_BIT`, `COMPUTE`, `TRANSFER`…). Mogą istnieć np. osobne rodziny dla grafiki, obliczeń i kopiowania.',
     'Szukasz rodziny, która potrafi rysować i prezentować obraz w Twoim oknie. Prezentację sprawdzasz funkcją specyficzną dla platformy; tutaj użyto `glfwGetPhysicalDevicePresentationSupport`, a w czystym Vulkanie robi się to przez `vkGetPhysicalDeviceSurfaceSupportKHR`.'],
    points=['Rodzin pytasz przez `vkGetPhysicalDeviceQueueFamilyProperties`.',
            'Dostępność rodzin bywa też kryterium wyboru urządzenia fizycznego.',
            'Wiele rodzin = potencjalna równoległość (np. transfer w tle).'],
    code=[fn('context.h', 'queueFamilySelect', title='Szukanie rodziny z grafiką i prezentacją')],
    links=['logical-device', 'queue', 'command-pool', 'compute-queue'], keywords=['queue family', 'transfer', 'graphics bit'])
quiz('queue-families', 'Co oznacza flaga VK_QUEUE_GRAPHICS_BIT w właściwościach rodziny kolejek?',
     ['Kolejki tej rodziny przyjmują komendy graficzne', 'Kolejka działa tylko na CPU', 'Rodzina obsługuje wyłącznie kopiowanie pamięci', 'Rodzina jest zarezerwowana dla sterownika'], 0,
     'Każda rodzina wspiera określone operacje. Do rysowania potrzebujesz rodziny z bitem graficznym.')

concept('logical-device', 'init', 'Urządzenie logiczne (VkDevice)', 2,
    'Główny obiekt, przez który tworzysz zasoby i wysyłasz komendy; opisuje używane funkcje i kolejki.',
    ['`VkDevice` tworzysz z wybranego `VkPhysicalDevice`. W `VkDeviceCreateInfo` podajesz: które kolejki chcesz (`VkDeviceQueueCreateInfo`: indeks rodziny, liczba, priorytet 0.0–1.0), które funkcje urządzenia włączasz (`VkPhysicalDeviceFeatures`) oraz które rozszerzenia urządzenia (np. `VK_KHR_swapchain`).',
     'Prawie każdy późniejszy obiekt (swap chain, bufory, potok, semafory…) tworzysz funkcją przyjmującą `VkDevice`. To właśnie ono „jest” Twoim kontekstem pracy z GPU.'],
    points=['`VK_KHR_swapchain` musi być włączone, by prezentować obraz w oknie.',
            'Funkcje (features) włączasz tylko te, których naprawdę używasz.',
            'Niszczysz je przed instancją.'],
    code=[fn('context.h', 'deviceCreate', title='Urządzenie z jedną kolejką i swap chainem')],
    links=['physical-device', 'queue-families', 'swapchain'], keywords=['vkcreatedevice', 'features', 'rozszerzenia urządzenia'])
quiz('logical-device', 'Które rozszerzenie urządzenia trzeba włączyć, aby pokazywać obraz w oknie?',
     ['VK_KHR_swapchain', 'VK_EXT_debug_utils', 'VK_KHR_compute', 'VK_KHR_window'], 0,
     'Swap chain to rozszerzenie (KHR). Włączasz je w VkDeviceCreateInfo przy tworzeniu urządzenia logicznego.')

concept('queue', 'init', 'Kolejka (VkQueue)', 1,
    'Miejsce, do którego wysyłasz komendy; wykonuje je asynchronicznie na GPU.',
    ['Kolejki powstają razem z urządzeniem logicznym, a uchwyt do nich pobierasz funkcją `vkGetDeviceQueue(device, rodzina, indeks, &queue)`. Nie niszczysz ich osobno, bo znikają razem z `VkDevice`.',
     'Do kolejki wysyłasz bufory komend (`vkQueueSubmit`) i prosisz o prezentację obrazów (`vkQueuePresentKHR`). Wykonanie jest asynchroniczne, więc o kolejności pilnują semafory i fence’y.'],
    code=[fn('context.h', 'queueGet', 'contextCreate', title='Pobranie kolejki i cały etap inicjalizacji')],
    links=['queue-families', 'queue-submit', 'present'], keywords=['vkgetdevicequeue', 'submit'])
quiz('queue', 'Kiedy zwalniasz (niszczysz) obiekt VkQueue?',
     ['Nigdy ręcznie: znika razem z VkDevice', 'Po każdej klatce', 'Zanim zniszczysz instancję, osobnym vkDestroyQueue', 'Zaraz po vkQueueSubmit'], 0,
     'Kolejki są tworzone razem z urządzeniem logicznym i zwalniane razem z nim; nie ma funkcji vkDestroyQueue.')
