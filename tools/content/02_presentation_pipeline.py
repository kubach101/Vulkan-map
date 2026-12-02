from vk import concept, note, fig, quiz, code, fn, snippet, raw

# ============================================================ PREZENTACJA
concept('presentation', 'vulkan', 'Prezentacja obrazu', 2,
    'Jak wynik renderowania trafia na ekran: powierzchnia okna, swap chain i widoki obrazów.',
    ['Vulkan sam w sobie nie zna okien. Do pokazania obrazu potrzebujesz rozszerzeń WSI (Window System Interface): **powierzchni** (`VkSurfaceKHR`) reprezentującej okno oraz **swap chaina** (`VkSwapchainKHR`), czyli kolejki obrazów do rysowania i wyświetlania.'],
    links=['logical-device', 'queue-families'])

concept('surface', 'presentation', 'Powierzchnia okna (VkSurfaceKHR)', 1,
    'Wieloplatformowa abstrakcja okna, na którym Vulkan może pokazywać obraz.',
    ['API Vulkana jest niezależne od platformy, więc do rozmowy z menedżerem okien potrzebuje rozszerzenia WSI. `VkSurfaceKHR` to abstrakcja okna, zwykle tworzona z natywnego uchwytu (np. `HWND` na Windows). Biblioteka GLFW ma funkcję `glfwCreateWindowSurface`, która robi to za Ciebie na każdej platformie.',
     'Okno tworzysz z podpowiedzią `GLFW_CLIENT_API = GLFW_NO_API`, żeby GLFW nie zakładało kontekstu OpenGL. Powierzchnię trzeba utworzyć po instancji i **przed** wyborem urządzenia, bo wsparcie prezentacji bywa kryterium wyboru rodziny kolejek. Niszczysz ją przed instancją.'],
    points=['Rozszerzenia instancji potrzebne do powierzchni zwraca `glfwGetRequiredInstanceExtensions`.',
            'Prezentacja to osobna zdolność kolejki, a nie każda rodzina kolejek ją ma.',
            'Bez okna (offscreen) obie te rzeczy w ogóle nie są potrzebne.'],
    code=[fn('window.h', 'surfaceCreate', 'surfaceDestroy', title='Tworzenie i niszczenie powierzchni'),
          snippet('window.h', '    glfwWindowHint(GLFW_CLIENT_API', 'state->config.windowTitle, monitor, NULL);', 'Okno GLFW bez kontekstu OpenGL')],
    links=['instance', 'queue-families', 'swapchain'], keywords=['okno', 'glfw', 'wsi', 'hwnd'])
quiz('surface', 'Dlaczego okno GLFW tworzy się z GLFW_CLIENT_API ustawionym na GLFW_NO_API?',
     ['Żeby GLFW nie tworzył kontekstu OpenGL, bo renderujemy Vulkanem', 'Żeby wyłączyć wyświetlanie okna', 'Żeby wymusić tryb pełnoekranowy', 'Żeby włączyć warstwy walidacji'], 0,
     'GLFW domyślnie tworzy kontekst OpenGL. Dla Vulkana nie jest on potrzebny, więc wyłączamy go podpowiedzią NO_API.')

concept('swapchain', 'presentation', 'Swap chain (VkSwapchainKHR)', 3,
    'Kolejka obrazów: jeden rysujemy, inny jest właśnie na ekranie, więc widać tylko kompletne klatki.',
    ['Swap chain to zbiór celów renderowania. Jego zadaniem jest zadbać, by obraz, na który teraz rysujesz, był inny niż ten aktualnie wyświetlany; dzięki temu na ekran trafiają tylko gotowe klatki. Przed każdą klatką prosisz swap chain o obraz (`vkAcquireNextImageKHR`), a po narysowaniu oddajesz go do wyświetlenia (`vkQueuePresentKHR`).',
     'Przy tworzeniu wybierasz trzy rzeczy: **format powierzchni** (głębia kolorów), **tryb prezentacji** (warunki wymiany obrazów) i **rozmiar obrazów** (extent). Do tego liczba obrazów, ich użycie (`COLOR_ATTACHMENT`), transformacja i przezroczystość okna. Możliwości okna odczytujesz z `VkSurfaceCapabilitiesKHR`.',
     'Obrazy (`VkImage`) są własnością swap chaina. Pobierasz je przez `vkGetSwapchainImagesKHR`, a żeby na nich rysować, owijasz je w widoki i framebuffery.'],
    points=['Wymaga rozszerzenia urządzenia `VK_KHR_swapchain`.',
            'Liczba obrazów: zwykle `minImageCount + 1` lub 3 (potrójne buforowanie), z przycięciem do `maxImageCount`.',
            'Przy zmianie rozmiaru okna swap chain trzeba utworzyć od nowa.'],
    code=[fn('window.h', 'swapchainCreate', 'swapchainDestroy', title='Tworzenie swap chaina')],
    links=['logical-device', 'surface', 'image-view', 'acquire-image', 'swapchain-recreation', 'semaphore'], keywords=['vkcreateswapchainkhr', 'buforowanie', 'double buffering', 'triple buffering'])
quiz('swapchain', 'Jaka jest główna rola swap chaina?',
     ['Zapewnia, że obraz, na który rysujemy, jest inny niż wyświetlany teraz na ekranie', 'Kompiluje shadery', 'Przechowuje bufory wierzchołków', 'Łączy aplikację z biblioteką Vulkan'], 0,
     'Dzięki temu na ekranie zawsze widać kompletną klatkę, a nie obraz „w połowie narysowany”.')
quiz('swapchain', 'Jak z swap chaina pobierasz obraz do rysowania w bieżącej klatce?',
     ['vkAcquireNextImageKHR', 'vkCreateImage', 'vkGetDeviceQueue', 'vkQueueSubmit'], 0,
     'vkAcquireNextImageKHR zwraca indeks wolnego obrazu i sygnalizuje semafor, gdy obraz jest gotowy do użycia.')

concept('surface-format', 'swapchain', 'Format i przestrzeń kolorów', 2,
    'Wybór formatu pikseli (np. `B8G8R8A8_SRGB`) i przestrzeni kolorów obrazów swap chaina.',
    ['`VkSurfaceFormatKHR` ma dwa pola: `format` (kanały i typ, np. `VK_FORMAT_B8G8R8A8_SRGB`: 8 bitów na kanał B, G, R, A) oraz `colorSpace` (czy obsługiwana jest przestrzeń sRGB). Listę obsługiwanych par pobierasz z `vkGetPhysicalDeviceSurfaceFormatsKHR`.',
     'Najczęściej szukamy `B8G8R8A8_SRGB` z `VK_COLOR_SPACE_SRGB_NONLINEAR_KHR`: sRGB daje dokładniejsze, zgodne z percepcją kolory. Jeśli nie ma takiej pary, zwykle bierze się po prostu pierwszą z listy.'],
    code=[fn('window.h', 'surfaceFormatsSelect', title='Wybór formatu (z zapasowym pierwszym z listy)')],
    keywords=['srgb', 'b8g8r8a8', 'colorspace'])
quiz('surface-format', 'Co zawiera VkSurfaceFormatKHR?',
     ['Format pikseli oraz przestrzeń kolorów', 'Tryb prezentacji i rozmiar', 'Liczbę obrazów i ich użycie', 'Nazwę karty graficznej'], 0,
     'Pole format opisuje kanały i typ, a colorSpace sprawdza, czy powierzchnia wspiera np. sRGB.')

concept('present-mode', 'swapchain', 'Tryb prezentacji', 2,
    'Reguły, kiedy gotowy obraz trafia na ekran: tearing, vsync, triple buffering.',
    ['To prawdopodobnie najważniejsze ustawienie swap chaina, bo decyduje o warunkach wymiany obrazów. Dostępne są cztery tryby:'],
    points=['`VK_PRESENT_MODE_IMMEDIATE_KHR`: obraz trafia na ekran od razu. Możliwe rozerwania (tearing).',
            '`VK_PRESENT_MODE_FIFO_KHR`: kolejka; ekran bierze obraz z jej początku przy odświeżaniu (vsync), a gdy kolejka jest pełna, program czeka. To odpowiednik vsync z gier i jedyny tryb **gwarantowany** przez specyfikację.',
            '`VK_PRESENT_MODE_FIFO_RELAXED_KHR`: jak FIFO, ale gdy aplikacja się spóźni, obraz idzie na ekran od razu (możliwy tearing).',
            '`VK_PRESENT_MODE_MAILBOX_KHR`: wariant FIFO, który zamiast blokować pełną kolejkę, **podmienia** czekające obrazy na nowsze. To „potrójne buforowanie”: małe opóźnienie bez tearingu, ale większe zużycie energii (nie dla urządzeń mobilnych).'],
    notes=[note('Wybór trybu: sprawdź listę z `vkGetPhysicalDeviceSurfacePresentModesKHR`, wybierz MAILBOX jeśli jest, w przeciwnym razie FIFO.')],
    code=[fn('window.h', 'surfacePresentModesSelect', title='Preferuj MAILBOX, w ostateczności FIFO')],
    links=['present'], keywords=['vsync', 'mailbox', 'fifo', 'immediate', 'tearing'])
quiz('present-mode', 'Który tryb prezentacji jest zawsze dostępny?',
     ['VK_PRESENT_MODE_FIFO_KHR', 'VK_PRESENT_MODE_MAILBOX_KHR', 'VK_PRESENT_MODE_IMMEDIATE_KHR', 'VK_PRESENT_MODE_FIFO_RELAXED_KHR'], 0,
     'Tylko FIFO (vsync) jest gwarantowany przez specyfikację, dlatego jest bezpiecznym wyborem zapasowym.')
quiz('present-mode', 'Czym MAILBOX różni się od FIFO?',
     ['Gdy kolejka jest pełna, zastępuje czekające obrazy nowszymi zamiast blokować program', 'Nie używa semaforów', 'Pokazuje obraz zawsze od razu, z tearingiem', 'Wymaga dwóch kart graficznych'], 0,
     'MAILBOX daje małe opóźnienie bez tearingu (potrójne buforowanie), kosztem energii.')

concept('swap-extent', 'swapchain', 'Rozmiar obrazów (extent)', 2,
    'Rozdzielczość obrazów swap chaina, zwykle równa rozdzielczości okna w pikselach.',
    ['Rozdzielczość swap chaina prawie zawsze równa się rozdzielczości okna w **pikselach** (nie we współrzędnych ekranowych: na wyświetlaczach HiDPI to nie to samo). Zakres dozwolonych rozmiarów jest w `VkSurfaceCapabilitiesKHR` (`minImageExtent`, `maxImageExtent`).',
     'Jeśli system pozwala wybrać dowolny rozmiar, `currentExtent.width` ma wartość specjalną `UINT32_MAX`. Wtedy rozmiar pobierasz z `glfwGetFramebufferSize` i przycinasz do zakresu. Jeśli nie, używasz po prostu `currentExtent`.'],
    notes=[note('Przykład codotaku zakłada stały rozmiar (`GLFW_RESIZABLE` wyłączone) i bierze `currentExtent`. Przy zmiennym rozmiarze (np. Wayland) trzeba obsłużyć wartość specjalną, jak niżej.', 'warn')],
    code=[code('Wybór extentu z uwzględnieniem wartości specjalnej', '''
        VkExtent2D chooseExtent(GLFWwindow *window, const VkSurfaceCapabilitiesKHR *cap) {
            if (cap->currentExtent.width != UINT32_MAX)
                return cap->currentExtent;          // system wymusza rozmiar

            int w, h;
            glfwGetFramebufferSize(window, &w, &h); // piksele, nie współrzędne ekranu
            VkExtent2D e = { (uint32_t) w, (uint32_t) h };
            e.width  = clamp(e.width,  cap->minImageExtent.width,  cap->maxImageExtent.width);
            e.height = clamp(e.height, cap->minImageExtent.height, cap->maxImageExtent.height);
            return e;
        }
        ''')],
    links=['swapchain-recreation'], keywords=['rozdzielczość', 'hidpi', 'framebuffer size'])
quiz('swap-extent', 'Co oznacza currentExtent.width == UINT32_MAX?',
     ['System pozwala wybrać rozmiar obrazów samodzielnie', 'Okno jest zminimalizowane', 'Błąd: brak powierzchni', 'Swap chain jest nieaktualny'], 0,
     'To wartość specjalna: wolno wybrać rozmiar z zakresu min/maxImageExtent, zwykle na podstawie glfwGetFramebufferSize.')

concept('image-view', 'presentation', 'Widok obrazu (VkImageView)', 2,
    'Opis tego, jak odczytywać obraz: jaki typ (2D…), format i która część (mipmapy, warstwy).',
    ['Żeby użyć dowolnego `VkImage` (także obrazu ze swap chaina) w potoku, potrzebujesz `VkImageView`. Widok „nakłada” interpretację na surowy obraz: czy to tekstura 2D, 3D, cube map, jakie ma kanały (można je mieszać przez `components`), oraz który zakres mipmap i warstw (`subresourceRange`) obejmuje.',
     'Dla swap chaina tworzysz po jednym widoku na każdy obraz: kolor (`VK_IMAGE_ASPECT_COLOR_BIT`), 1 poziom mipmap, 1 warstwa. Jeśli nie ma zastosowania w stereo 3D, tworzysz tylko jedną warstwę. Widoki trzeba zniszczyć przed swap chainem.'],
    code=[fn('window.h', 'swapchainImageViewsCreate', title='Widok dla każdego obrazu swap chaina')],
    links=['swapchain', 'framebuffer', 'image'], keywords=['vkcreateimageview', 'subresource range', 'components'])
quiz('image-view', 'Do czego służy VkImageView?',
     ['Opisuje, jak interpretować i która część VkImage jest używana', 'Przechowuje piksele obrazu', 'Zarządza pamięcią VRAM', 'Synchronizuje GPU z CPU'], 0,
     'Obraz to surowe dane. Widok określa typ (2D…), format i zakres mipmap/warstw, a dopiero widoków używają framebuffery i deskryptory.')

concept('swapchain-recreation', 'presentation', 'Odtwarzanie swap chaina', 3,
    'Co robić, gdy okno zmienia rozmiar i swap chain przestaje pasować do powierzchni.',
    ['Swap chain może stać się niezgodny z powierzchnią, najczęściej przy zmianie rozmiaru okna. Wtedy `vkAcquireNextImageKHR` i `vkQueuePresentKHR` zwracają `VK_ERROR_OUT_OF_DATE_KHR` (trzeba odtworzyć natychmiast) lub `VK_SUBOPTIMAL_KHR` (nadal działa, ale warto odtworzyć).',
     'Odtworzenie: poczekać aż GPU skończy pracę (`vkDeviceWaitIdle`), zniszczyć wszystko zależne od swap chaina (framebuffery, widoki obrazów, sam swap chain), po czym utworzyć je ponownie z nowym rozmiarem. Render pass i potok zwykle zostają, chyba że zmienił się format.',
     'Uwaga na dwa przypadki: po zgłoszeniu `OUT_OF_DATE` w `vkAcquireNextImageKHR` nie wolno kontynuować klatki, a fence trzeba zresetować dopiero, gdy na pewno wyślesz pracę (inaczej deadlock). Minimalizacja daje rozmiar 0×0: wtedy czekamy na zdarzenia (`glfwWaitEvents`), aż okno wróci.'],
    points=['Rozmiar okna jawnie śledź callbackiem `glfwSetFramebufferSizeCallback`; sterowniki nie zawsze zgłaszają `OUT_OF_DATE` same.',
            'Przy odtwarzaniu możesz przekazać stary swap chain w `oldSwapchain`, by zachować ciągłość.'],
    code=[code('Odtwarzanie swap chaina', '''
        void swapchainRecreate(State *state) {
            int w = 0, h = 0;
            glfwGetFramebufferSize(state->window.handle, &w, &h);
            while (w == 0 || h == 0) {            // okno zminimalizowane
                glfwGetFramebufferSize(state->window.handle, &w, &h);
                glfwWaitEvents();
            }
            vkDeviceWaitIdle(state->context.device);

            framebuffersDestroy(state);
            swapchainDestroy(state);              // widoki + swap chain

            swapchainCreate(state);               // nowy rozmiar
            framebuffersCreate(state);
        }

        // w pętli klatki:
        VkResult r = vkAcquireNextImageKHR(device, swapchain, UINT64_MAX, imageAvailable, NULL, &index);
        if (r == VK_ERROR_OUT_OF_DATE_KHR) { swapchainRecreate(state); return; }
        // ...
        r = vkQueuePresentKHR(queue, &presentInfo);
        if (r == VK_ERROR_OUT_OF_DATE_KHR || r == VK_SUBOPTIMAL_KHR || resized) {
            resized = false;
            swapchainRecreate(state);
        }
        ''', source='adaptacja z Vulkan Tutorial (C++ → C), nazwy funkcji z codotaku')],
    links=['swapchain', 'framebuffer', 'fence'], keywords=['resize', 'out of date', 'suboptimal', 'zmiana rozmiaru'])
quiz('swapchain-recreation', 'Co zwróci vkAcquireNextImageKHR, gdy swap chain jest niezgodny z powierzchnią i nie da się go używać?',
     ['VK_ERROR_OUT_OF_DATE_KHR', 'VK_SUCCESS', 'VK_ERROR_DEVICE_LOST', 'VK_NOT_READY'], 0,
     'Po OUT_OF_DATE trzeba natychmiast odtworzyć swap chain. VK_SUBOPTIMAL_KHR oznacza, że nadal działa, ale warto go odtworzyć.')

# ============================================================ POTOK GRAFICZNY
concept('gfx', 'vulkan', 'Potok graficzny', 3,
    'Konfiguracja karty graficznej do rysowania: shadery, stan stały i opis celów renderowania.',
    ['Rysowanie w Vulkanie wymaga trzech rzeczy zbudowanych z góry: **render passu** (jakie obrazy i co z nimi robić), **potoku** (`VkPipeline`: shadery + stan karty) i **framebufferów** (konkretne obrazy). Rysowanie to potem tylko wskazanie tych obiektów w bufferze komend.'],
    figures=[fig('pipeline-stages', 'Etapy potoku graficznego: zielone to funkcje stałe, pomarańczowe są programowalne (shadery).')],
    links=['command-buffer'])

concept('graphics-pipeline', 'gfx', 'Potok (VkPipeline)', 3,
    'Niezmienny obiekt łączący shadery, stan funkcji stałych, układ zasobów i render pass.',
    ['Potok graficzny to sekwencja operacji, która z wierzchołków i tekstur tworzy piksele w celach renderowania: **assembler wejścia** (składa trójkąty z wierzchołków), **vertex shader**, opcjonalna teselacja i geometry shader, **rasteryzacja** (zamiana trójkątów na fragmenty), **fragment shader**, na końcu **mieszanie kolorów** do bufora ramki.',
     'Część etapów jest programowalna (shadery), reszta to konfigurowalne funkcje stałe. W Vulkanie prawie cały stan ustawiasz z góry w `VkGraphicsPipelineCreateInfo` i potoku nie da się potem zmodyfikować. Inny shader albo inny układ wierzchołków oznacza nowy obiekt. Tworzy się więc od razu wiele potoków na różne kombinacje.',
     'Potok odwołuje się też do render passu (`renderPass`, indeks subpassu) oraz do układu zasobów (`VkPipelineLayout`). Tworzenie jest kosztowne, więc robi się je przy starcie, a w pętli tylko przełącza (`vkCmdBindPipeline`).'],
    points=['Duże zmiany stanu są jawne i tanie w czasie działania. Dzięki temu wydajność jest przewidywalna.',
            'Tylko niewielką część stanu można zmieniać dynamicznie (np. viewport).',
            'Wszystko musi być opisane jawnie: nie ma domyślnego stanu mieszania kolorów.'],
    figures=[fig('vulkan-pipeline-full', 'Pełny schemat potoku Vulkana (z etapami opcjonalnymi): funkcje stałe, shadery i zasoby.')],
    code=[snippet('renderer.h', '    EXPECT(vkCreateGraphicsPipelines', '"Couldn\'t create graphics pipeline")', 'Tworzenie potoku (cała konfiguracja w jednej strukturze)')],
    links=['shader-modules', 'fixed-functions', 'render-pass', 'pipeline-layout', 'vertex-input'], keywords=['vkcreategraphicspipelines', 'pipeline', 'stan'])
quiz('graphics-pipeline', 'Co dzieje się, gdy chcesz użyć innego fragment shadera w tym samym obiekcie potoku?',
     ['Musisz utworzyć nowy potok, bo stan potoku jest niezmienny', 'Wywołujesz vkCmdSetShader', 'Zmieniasz moduł shadera w działającym potoku', 'Restartujesz instancję'], 0,
     'Potok jest niezmienny; różne kombinacje shaderów i stanu wymagają osobnych obiektów, które tworzy się z góry.')
quiz('graphics-pipeline', 'Które etapy potoku graficznego są programowalne (shadery)?',
     ['Vertex shader i fragment shader', 'Rasteryzacja i mieszanie kolorów', 'Assembler wejścia i viewport', 'Test głębi i culling'], 0,
     'Programowalne są shadery. Rasteryzacja, mieszanie, assembler wejścia i viewport to funkcje stałe, które konfigurujesz.')

concept('shader-modules', 'gfx', 'Moduły shaderów (SPIR-V)', 2,
    'Shadery w formie bytecode’u SPIR-V opakowane w `VkShaderModule`.',
    ['Kod shaderów nie jest w Vulkanie zwykłym tekstem. Piszesz GLSL (lub HLSL) i kompilujesz do bytecode’u SPIR-V (`glslc shader.vert -o vert.spv`), po czym wczytujesz tablicę `uint32_t` do `VkShaderModule`. Moduł to tylko opakowanie: do potoku trafia razem z nazwą funkcji wejściowej (`pName`, zwykle `"main"`) w `VkPipelineShaderStageCreateInfo`, które mówi też, na którym etapie shader ma działać.',
     'Vertex shader dostaje pojedynczy wierzchołek i zwraca pozycję w przestrzeni przycięcia (`gl_Position`) oraz dane dla fragment shadera (np. kolor). Fragment shader dostaje interpolowane dane dla każdego fragmentu i zapisuje kolor wyjściowy. Wartości przekazuje się przez zmienne z `layout(location = N)`.',
     'Moduły są potrzebne tylko do czasu utworzenia potoku. Po tym możesz je zniszczyć (`vkDestroyShaderModule`).'],
    points=['W prostym trójkącie współrzędne można wpisać na sztywno w vertex shaderze i odczytać po `gl_VertexIndex`.',
            'Współrzędne znormalizowane w Vulkanie: x i y od −1 do 1, a oś Y wskazuje **w dół**.'],
    figures=[fig('coords', 'Współrzędne framebufferu a współrzędne urządzenia znormalizowanego (NDC).'),
             fig('triangle-gradient', 'Wynik: trójkąt z interpolowanym kolorem wierzchołków.')],
    code=[code('Vertex shader (GLSL) z wpisanym trójkątem', open('tools/vendor/codotaku/res/shaders/shader.vert', encoding='utf-8').read(), source='codotaku_vulkan_tutorial · res/shaders/shader.vert (MIT)'),
          code('Fragment shader (GLSL)', open('tools/vendor/codotaku/res/shaders/shader.frag', encoding='utf-8').read(), source='codotaku_vulkan_tutorial · res/shaders/shader.frag (MIT)'),
          code('Moduł z gotowego SPIR-V i etap potoku', '''
        // SPIR-V skompilowany z shader.vert (w codotaku wklejony jako tablica uint32_t)
        uint32_t shaderVertexCode[] = { 0x07230203, 0x00010000, 0x000d000a, /* ... */ 0x000100fd, 0x00010038 };

        VkShaderModule vertexShaderModule;
        EXPECT(vkCreateShaderModule(state->context.device, &(VkShaderModuleCreateInfo) {
            .sType = VK_STRUCTURE_TYPE_SHADER_MODULE_CREATE_INFO,
            .pCode = shaderVertexCode,
            .codeSize = sizeof(shaderVertexCode),   // rozmiar w BAJTACH
        }, state->config.allocator, &vertexShaderModule), "Couldn't create vertex shader module")

        VkPipelineShaderStageCreateInfo vertexStage = {
            .sType = VK_STRUCTURE_TYPE_PIPELINE_SHADER_STAGE_CREATE_INFO,
            .module = vertexShaderModule,
            .stage = VK_SHADER_STAGE_VERTEX_BIT,
            .pName = "main",
        };
        ''', source='codotaku_vulkan_tutorial · src/renderer.h (MIT), skrócone')],
    links=['graphics-pipeline', 'vertex-input'], keywords=['glsl', 'spirv', 'vertex shader', 'fragment shader', 'glslc'])
quiz('shader-modules', 'W jakiej formie przekazujesz kod shadera do vkCreateShaderModule?',
     ['Bytecode SPIR-V jako tablica słów 32-bitowych', 'Plik tekstowy GLSL', 'Obiekt .dll', 'Ciąg znaków HLSL'], 0,
     'Vulkan przyjmuje tylko SPIR-V. GLSL kompilujesz wcześniej, a codeSize podajesz w bajtach.')

concept('fixed-functions', 'gfx', 'Funkcje stałe', 2,
    'Konfigurowalne, niezmienne etapy potoku: wejście, viewport, rasteryzator, mieszanie.',
    ['W starszych API wiele stanu miało sensowne wartości domyślne. W Vulkanie opisujesz wszystko jawnie, struktura po strukturze w `VkGraphicsPipelineCreateInfo`:'],
    points=['**Vertex input** (`VkPipelineVertexInputStateCreateInfo`): jak wierzchołki są ułożone w pamięci. Dla trójkąta wpisanego w shader: puste.',
            '**Input assembly**: jaką bryłę składamy z wierzchołków (`VK_PRIMITIVE_TOPOLOGY_TRIANGLE_LIST`, `LINE_LIST`, `POINT_LIST`…) i czy włączyć „restart” prymitywów.',
            '**Viewport i scissor** oraz **rasteryzator**, **multisampling**, **mieszanie kolorów**.',
            '**Test głębi i szablonu** (`VkPipelineDepthStencilStateCreateInfo`) włączasz, gdy używasz bufora głębi.',
            '**Stan dynamiczny**: wybrane elementy, które można zmienić bez tworzenia potoku od nowa.',
            '**Układ potoku** (`VkPipelineLayout`): jakich zasobów (uniformy, push constants) używają shadery.'],
    code=[snippet('renderer.h', '.pInputAssemblyState', '.topology = VK_PRIMITIVE_TOPOLOGY_TRIANGLE_LIST,\n        },', 'Input assembly: lista trójkątów')],
    figures=[fig('triangle-red', 'Trójkąt narysowany potokiem z shaderem, który zwraca stały kolor.')],
    links=['viewport-scissor', 'rasterizer', 'color-blending', 'dynamic-state', 'pipeline-layout', 'depth-buffer', 'multisampling'], keywords=['input assembly', 'topology'])
quiz('fixed-functions', 'Jaką rolę pełni input assembly?',
     ['Składa z wierzchołków prymitywy, np. trójkąty z listy', 'Wykonuje shader fragmentów', 'Przycina obraz do okna', 'Miesza kolory z bufora ramki'], 0,
     'Wybierasz topologię (np. TRIANGLE_LIST: co trzy wierzchołki to jeden trójkąt), a assembler składa z nich prymitywy.')

concept('viewport-scissor', 'fixed-functions', 'Viewport i scissor', 2,
    'Viewport skaluje obraz do framebufferu, a scissor wycina obszar, który jest faktycznie rysowany.',
    ['**Viewport** opisuje transformację z przestrzeni znormalizowanej do framebufferu. Zwykle jest od (0, 0) do (szerokość, wysokość) i ma głębię od 0.0 do 1.0. Rozmiar swap chaina może się różnić od rozmiaru okna, więc użyj wymiarów swap chaina, nie okna.',
     '**Scissor** to prostokąt, poza którym piksele są odrzucane przez rasteryzator. Viewport rozciąga obraz, a scissor go przycina. Zwykle scissor obejmuje cały framebuffer, żeby nie ucinać niczego.',
     'Można je zdefiniować na stałe w potoku lub ustawić dynamicznie przy nagrywaniu komend (`vkCmdSetViewport`, `vkCmdSetScissor`), co jest zwykle wygodniejsze.'],
    figures=[fig('viewport-scissor', 'Viewport rozciąga obraz, scissor tylko ucina — te same wymiary, inny efekt.')],
    code=[snippet('renderer.h', '    VkExtent2D imageExtent', '            .extent = imageExtent,\n        }\n    };', 'Viewport i scissor na cały swap chain')],
    links=['dynamic-state', 'swap-extent'], keywords=['vkcmdsetviewport'])
quiz('viewport-scissor', 'Jaka jest różnica między viewportem a scissorem?',
     ['Viewport skaluje obraz, scissor odrzuca piksele poza prostokątem', 'Viewport przycina, a scissor skaluje', 'Są tym samym', 'Viewport dotyczy tylko głębi'], 0,
     'Viewport rozciąga renderowany obraz na obszar, a scissor działa jak maska: tylko piksele w nim są zapisywane.')

concept('rasterizer', 'fixed-functions', 'Rasteryzator', 2,
    'Zamienia trójkąty na fragmenty i decyduje o wypełnieniu, culling’u i kierunku ścian.',
    ['Rasteryzator bierze geometrię z vertex shadera i zamienia ją na **fragmenty** (kandydatów na piksele). Odrzuca fragmenty poza zakresem głębi, a ustawienia pozwalają sterować m.in.: trybem wypełnienia (`polygonMode`: FILL, LINE dla szkieletu, POINT), grubością linii (`lineWidth`), usuwaniem ścian tylnych (`cullMode`) i kierunkiem uznawanym za przód (`frontFace`: zgodnie lub przeciwnie do ruchu wskazówek zegara).',
     'Tryb LINE i grubość linii powyżej 1.0 wymagają włączenia odpowiednich funkcji urządzenia (`fillModeNonSolid`, `wideLines`). W Vulkanie oś Y jest odwrócona w stosunku do OpenGL, więc przy macierzach rzutowania trzeba to uwzględnić (kierunek przedniej ściany).'],
    code=[snippet('renderer.h', '.pRasterizationState = &(VkPipelineRasterizationStateCreateInfo) {', '.cullMode = VK_CULL_MODE_BACK_BIT,\n        },', 'Stan rasteryzatora (cull tylnych ścian)')],
    links=['multisampling', 'depth-buffer'], keywords=['culling', 'polygon mode', 'front face', 'wireframe'])
quiz('rasterizer', 'Co robi cullMode = VK_CULL_MODE_BACK_BIT?',
     ['Odrzuca trójkąty zwrócone tyłem do kamery', 'Wyłącza testy głębi', 'Rysuje tylko krawędzie', 'Wyłącza mieszanie kolorów'], 0,
     'Back-face culling pomija ściany, których kolejność wierzchołków wskazuje tył, więc nie tracisz czasu na niewidoczne trójkąty.')

concept('color-blending', 'fixed-functions', 'Mieszanie kolorów', 2,
    'Jak kolor z fragment shadera łączy się z kolorem już zapisanym w buforze ramki.',
    ['Gdy fragment shader zwróci kolor, trzeba go połączyć z tym, co jest już w buforze. Są dwie metody: mieszanie wartości (np. alfa-blending) albo łączenie operacjami bitowymi. Konfiguracja ma dwie części: `VkPipelineColorBlendAttachmentState` dla każdego załącznika oraz `VkPipelineColorBlendStateCreateInfo` globalnie.',
     'Najprostsze ustawienie: tylko `colorWriteMask` (które kanały R, G, B, A zapisujemy) bez mieszania. Klasyczny alfa-blending to `srcColorBlendFactor = SRC_ALPHA`, `dstColorBlendFactor = ONE_MINUS_SRC_ALPHA`, operacja ADD.'],
    code=[code('Przykład alfa-blendingu (adaptacja z tutoriala)', '''
        VkPipelineColorBlendAttachmentState blend = {
            .blendEnable = VK_TRUE,
            .srcColorBlendFactor = VK_BLEND_FACTOR_SRC_ALPHA,
            .dstColorBlendFactor = VK_BLEND_FACTOR_ONE_MINUS_SRC_ALPHA,
            .colorBlendOp = VK_BLEND_OP_ADD,
            .srcAlphaBlendFactor = VK_BLEND_FACTOR_ONE,
            .dstAlphaBlendFactor = VK_BLEND_FACTOR_ZERO,
            .alphaBlendOp = VK_BLEND_OP_ADD,
            .colorWriteMask = VK_COLOR_COMPONENT_R_BIT | VK_COLOR_COMPONENT_G_BIT |
                              VK_COLOR_COMPONENT_B_BIT | VK_COLOR_COMPONENT_A_BIT,
        };
        // codotaku zostawia blendEnable = false i ustawia tylko colorWriteMask
        ''')],
    keywords=['alpha blending', 'przezroczystość', 'blend'])
quiz('color-blending', 'Które ustawienie daje klasyczny alfa-blending?',
     ['src = SRC_ALPHA, dst = ONE_MINUS_SRC_ALPHA, op = ADD', 'src = ONE, dst = ONE, op = MAX', 'src = ZERO, dst = ZERO', 'blendEnable = VK_FALSE'], 0,
     'Wynik = alfa·kolor_nowy + (1−alfa)·kolor_stary. To najczęstsza konfiguracja dla przezroczystości.')

concept('dynamic-state', 'fixed-functions', 'Stan dynamiczny', 3,
    'Niewielka część stanu, którą wolno zmienić bez tworzenia potoku od nowa.',
    ['Choć potok jest niezmienny, wybrane elementy można zadeklarować jako dynamiczne w `VkPipelineDynamicStateCreateInfo`: viewport, scissor, szerokość linii, stałe mieszania i kilka innych. Wtedy w potoku podajesz tylko ich liczbę, a wartości ustawiasz każdorazowo w buforze komend (`vkCmdSetViewport`, `vkCmdSetScissor`…).',
     'To kompromis: dużo elastyczności, mało kosztu. Przy zmianie rozmiaru okna nie musisz odtwarzać potoku, bo viewport i scissor są ustawiane przy nagrywaniu.'],
    code=[code('Dynamiczny viewport i scissor', '''
        VkDynamicState dynamicStates[] = { VK_DYNAMIC_STATE_VIEWPORT, VK_DYNAMIC_STATE_SCISSOR };

        VkPipelineDynamicStateCreateInfo dynamicState = {
            .sType = VK_STRUCTURE_TYPE_PIPELINE_DYNAMIC_STATE_CREATE_INFO,
            .dynamicStateCount = 2,
            .pDynamicStates = dynamicStates,
        };
        // w pipeline: .pDynamicState = &dynamicState,
        // a przy nagrywaniu:
        vkCmdSetViewport(commandBuffer, 0, 1, &viewport);
        vkCmdSetScissor(commandBuffer, 0, 1, &scissor);
        ''')],
    links=['viewport-scissor', 'swapchain-recreation'], keywords=['dynamic state', 'vkcmdset'])
quiz('dynamic-state', 'Po co deklarować viewport jako stan dynamiczny?',
     ['Żeby zmieniać go w buforze komend bez tworzenia nowego potoku', 'Żeby przyspieszyć kompilację shaderów', 'Bo viewport jest niedozwolony jako stan stały', 'Żeby wyłączyć scissor'], 0,
     'Stan dynamiczny ustawia się w command bufferze, co upraszcza obsługę zmiany rozmiaru okna.')

concept('pipeline-layout', 'fixed-functions', 'Układ potoku (VkPipelineLayout)', 2,
    'Deklaracja zasobów (uniformy, tekstury, push constants), do których mają dostęp shadery.',
    ['Shadery mogą używać zasobów spoza wierzchołków: uniformów (np. macierzy transformacji), tekstur oraz stałych przekazywanych przez *push constants*. Ich układ opisuje `VkPipelineLayout`, który tworzysz z listy `VkDescriptorSetLayout` i zakresów push constants. Nawet gdy potok z niczego nie korzysta, obiekt layoutu jest wymagany. Wtedy jest pusty, jak w pierwszym trójkącie.',
     'Układ trzeba podać zarówno przy tworzeniu potoku, jak i przy wiązaniu zestawów deskryptorów (`vkCmdBindDescriptorSets`), więc zwykle żyje tak długo, jak potok. Niszczysz go po potoku.'],
    code=[snippet('renderer.h', '    EXPECT(vkCreatePipelineLayout', '"Couldn\'t create pipeline layout")', 'Pusty układ potoku (trójkąt bez zasobów)'),
          code('Układ z zestawem deskryptorów (adaptacja z tutoriala)', '''
        VkPipelineLayoutCreateInfo layoutInfo = {
            .sType = VK_STRUCTURE_TYPE_PIPELINE_LAYOUT_CREATE_INFO,
            .setLayoutCount = 1,
            .pSetLayouts = &descriptorSetLayout,
        };
        vkCreatePipelineLayout(device, &layoutInfo, NULL, &pipelineLayout);
        ''')],
    links=['descriptor-set-layout', 'graphics-pipeline'], keywords=['push constants', 'uniform'])
quiz('pipeline-layout', 'Czy VkPipelineLayout jest potrzebny, gdy shadery nie używają żadnych zasobów?',
     ['Tak, ale może być pusty', 'Nie, można podać NULL', 'Tylko dla compute shaderów', 'Tylko przy włączonym multisamplingu'], 0,
     'Layout jest wymagany przy tworzeniu potoku. Bez zasobów po prostu nie ma zestawów deskryptorów ani push constants.')

concept('render-pass', 'gfx', 'Render pass', 3,
    'Opisuje, jakie obrazy (załączniki) są używane w renderowaniu i jak traktować ich zawartość.',
    ['Render pass mówi sterownikowi, z jakich załączników będzie korzystać rysowanie: ile ich jest, jaki mają format i liczbę próbek (`VkAttachmentDescription`), co zrobić z zawartością na początku (`loadOp`: CLEAR, LOAD, DONT_CARE) i na końcu (`storeOp`: STORE, DONT_CARE), oraz w jakim układzie (`layout`) obraz ma być przed i po przejściu.',
     '**Podprzejścia** (subpasses) to kolejne fazy renderowania, które czytają zawartość poprzednich (np. postprocessing); każdy odwołuje się do załączników przez `VkAttachmentReference`. Prosty trójkąt ma jeden subpass i jeden załącznik kolorowy z układem `PRESENT_SRC_KHR` na końcu, bo obraz ma zostać pokazany.',
     'Render pass opisuje tylko *typ* obrazów. Konkretne obrazy wiąże dopiero framebuffer. Potok graficzny też jest związany z konkretnym render passem.'],
    points=['`initialLayout = UNDEFINED` pozwala wyrzucić starą zawartość (z `loadOp = CLEAR` to wystarczy).',
            '`finalLayout = PRESENT_SRC_KHR`: gotowy do prezentacji.',
            'Nowsze Vulkany oferują alternatywę: **dynamic rendering** (bez render passów i framebufferów).'],
    notes=[note('W kodzie codotaku z repozytorium brakuje `.dependencyCount = 1` obok `.pDependencies`, więc zależność jest ignorowana. Poniżej wersja poprawiona.', 'warn')],
    code=[fn('renderer.h', 'renderpassCreate', 'renderpassDestroy', title='Render pass z jednym załącznikiem kolorowym (poprawione)',
             replace=[('        .pDependencies = &(VkSubpassDependency) {', '        .dependencyCount = 1,   // brakowało w oryginale\n        .pDependencies = &(VkSubpassDependency) {')])],
    links=['graphics-pipeline', 'framebuffer', 'subpass-dependency', 'depth-buffer', 'multisampling'], keywords=['attachment', 'subpass', 'loadop', 'storeop', 'layout', 'vkcreaterenderpass'])
quiz('render-pass', 'Co robi loadOp = VK_ATTACHMENT_LOAD_OP_CLEAR?',
     ['Czyści załącznik do wartości clear na początku render passu', 'Wczytuje obraz z pliku', 'Zachowuje starą zawartość', 'Kasuje obiekt po zakończeniu'], 0,
     'CLEAR ustawia załącznik na zadaną wartość (np. kolor tła), LOAD zachowuje starą zawartość, a DONT_CARE zostawia niezdefiniowaną.')
quiz('render-pass', 'Który finalLayout ma obraz swap chaina po zakończeniu render passu, jeśli chcemy go pokazać na ekranie?',
     ['VK_IMAGE_LAYOUT_PRESENT_SRC_KHR', 'VK_IMAGE_LAYOUT_UNDEFINED', 'VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL', 'VK_IMAGE_LAYOUT_COLOR_ATTACHMENT_OPTIMAL'], 0,
     'PRESENT_SRC_KHR to układ wymagany do prezentacji, więc render pass przeprowadza w niego obraz po rysowaniu.')

concept('subpass-dependency', 'render-pass', 'Zależności podprzejść', 3,
    'Synchronizacja przejść układu obrazu: kto na kogo czeka i które operacje są widoczne.',
    ['Przejścia układu obrazów między podprzejściami obsługiwane są automatycznie, ale muszą wiedzieć, *kiedy* mają nastąpić. Robi to `VkSubpassDependency`: wskazujesz subpass źródłowy i docelowy (`VK_SUBPASS_EXTERNAL` to operacje przed/po render passie) oraz etapy potoku i rodzaje dostępu, które mają się zsynchronizować.',
     'W prostym trójkącie render pass automatycznie zmieniłby układ na początku, zanim obraz będzie gotowy (semafor `imageAvailable` czeka dopiero na etap wyjścia kolorów). Dlatego zależność czeka na `COLOR_ATTACHMENT_OUTPUT` w obu miejscach, a dostęp zapisu dopuszcza dopiero po tym etapie.'],
    code=[code('Zależność zewnętrzna → subpass 0', '''
        VkSubpassDependency dependency = {
            .srcSubpass = VK_SUBPASS_EXTERNAL,   // to, co było przed render passem
            .dstSubpass = 0,                     // nasz jedyny subpass

            .srcStageMask  = VK_PIPELINE_STAGE_COLOR_ATTACHMENT_OUTPUT_BIT,
            .srcAccessMask = 0,

            .dstStageMask  = VK_PIPELINE_STAGE_COLOR_ATTACHMENT_OUTPUT_BIT,
            .dstAccessMask = VK_ACCESS_COLOR_ATTACHMENT_WRITE_BIT,
        };
        // w VkRenderPassCreateInfo: .dependencyCount = 1, .pDependencies = &dependency
        ''', source='wartości z codotaku_vulkan_tutorial · src/renderer.h (MIT)')],
    links=['semaphore', 'acquire-image'], keywords=['subpass dependency', 'subpass external', 'pipeline stage'])
quiz('subpass-dependency', 'Co oznacza VK_SUBPASS_EXTERNAL w VkSubpassDependency?',
     ['Operacje poza render passem (przed lub po nim)', 'Ostatni subpass', 'Subpass na drugiej karcie', 'Subpass compute'], 0,
     'EXTERNAL wskazuje całą pracę poza render passem. Użyte jako src oznacza „to, co było wcześniej”, jako dst „to, co będzie potem”.')

concept('framebuffer', 'gfx', 'Framebuffer', 2,
    'Wiąże konkretne widoki obrazów z „slotami” (załącznikami) zadeklarowanymi w render passie.',
    ['`VkFramebuffer` odwołuje się do `VkImageView`, które pełnią rolę załączników (kolor, głębia, szablon) w danym render passie. Rozmiar framebufferu musi pasować do obrazów, `layers` to zwykle 1, a render pass musi być z nim zgodny (taka sama liczba i typy załączników).',
     'Obrazy ze swap chaina są różne w każdej klatce, więc tworzysz po jednym framebufferze na obraz. Przy rysowaniu wybierasz ten, którego indeks zwrócił `vkAcquireNextImageKHR`. Przy zmianie swap chaina framebuffery trzeba odtworzyć.'],
    code=[fn('renderer.h', 'framebuffersCreate', 'framebuffersDestroy', title='Framebuffer dla każdego obrazu swap chaina')],
    links=['render-pass', 'image-view', 'swapchain-recreation', 'swapchain'], keywords=['vkcreateframebuffer', 'attachment'])
quiz('framebuffer', 'Ile framebufferów tworzysz dla swap chaina z trzema obrazami?',
     ['Trzy: po jednym na obraz', 'Jeden wspólny', 'Sześć', 'Zero: swap chain ich nie wymaga'], 0,
     'Framebuffer odwołuje się do widoku konkretnego obrazu, więc potrzebny jest po jednym dla każdego obrazu swap chaina.')
