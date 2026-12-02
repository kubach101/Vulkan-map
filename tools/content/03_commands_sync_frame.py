from vk import concept, note, fig, quiz, code, fn, snippet, raw

# ============================================================ KOMENDY
concept('commands', 'vulkan', 'Komendy', 1,
    'Vulkan nie wykonuje wywołań rysowania od razu: nagrywasz je do bufora komend i wysyłasz do kolejki.',
    ['Operacje takie jak rysowanie czy kopiowanie pamięci nie są wykonywane bezpośrednio przez funkcje. Najpierw **nagrywasz** je w `VkCommandBuffer`, który pochodzi z `VkCommandPool`, a dopiero potem **wysyłasz** do kolejki. Dzięki temu pracę można przygotować z wyprzedzeniem i z wielu wątków naraz.'],
    links=['queue'])

concept('command-pool', 'commands', 'Pula komend (VkCommandPool)', 1,
    'Menedżer pamięci buforów komend, przypisany do jednej rodziny kolejek.',
    ['Bufory komend nie powstają z niczego: alokujesz je z puli. Pula jest związana z jedną rodziną kolejek, a bufory z niej mogą trafiać tylko do kolejek tej rodziny. Wątki powinny mieć własne pule, bo pula nie jest wątkowo bezpieczna.',
     'Dwie ważne flagi: `VK_COMMAND_POOL_CREATE_TRANSIENT_BIT` (bufory są krótkotrwałe, często przepisywane) oraz `VK_COMMAND_POOL_CREATE_RESET_COMMAND_BUFFER_BIT` (pozwala resetować i nagrywać pojedynczy bufor od nowa, jak w pętli klatek).'],
    code=[fn('renderer.h', 'commandPoolCreate', 'commandPoolDestroy', title='Pula z możliwością resetowania buforów')],
    links=['queue-families', 'command-buffer'], keywords=['vkcreatecommandpool'])
quiz('command-pool', 'Z jakim elementem jest związana pula komend?',
     ['Z jedną rodziną kolejek', 'Z jednym oknem', 'Z jednym potokiem', 'Z jednym shaderem'], 0,
     'Pula jest tworzona dla konkretnej rodziny kolejek, a bufory z niej wysyłasz do kolejek tej rodziny.')

concept('command-buffer', 'commands', 'Bufor komend (VkCommandBuffer)', 1,
    'Zapisana sekwencja poleceń GPU, którą wysyłasz do kolejki.',
    ['Bufor komend alokujesz z puli (`vkAllocateCommandBuffers`). Poziom **PRIMARY** można wysłać do kolejki, ale nie wywołuje innych buforów, a **SECONDARY** nie jest wysyłany bezpośrednio i jest wywoływany z głównych (do ponownego użycia wspólnych komend).',
     'Bufory zwalnia się razem z pulą, więc nie ma osobnego niszczenia. Jeśli pula ma flagę `RESET_COMMAND_BUFFER`, nagrywanie można zacząć od nowa przez `vkResetCommandBuffer`, co robi się zwykle co klatkę.'],
    code=[fn('renderer.h', 'commandBufferAllocate', title='Alokacja jednego bufora PRIMARY')],
    links=['command-pool', 'recording', 'queue-submit'], keywords=['primary', 'secondary', 'vkallocatecommandbuffers'])
quiz('command-buffer', 'Czym różni się bufor PRIMARY od SECONDARY?',
     ['PRIMARY wysyłasz do kolejki, SECONDARY wywołujesz z głównych buforów', 'PRIMARY działa tylko na CPU', 'SECONDARY jest szybszy zawsze', 'Nie ma różnicy'], 0,
     'Bufory wtórne nie są wysyłane do kolejki same, lecz wywoływane z głównych (vkCmdExecuteCommands).')

concept('recording', 'commands', 'Nagrywanie komend rysowania', 2,
    'Sekwencja `vkCmd…` między `vkBeginCommandBuffer` a `vkEndCommandBuffer`.',
    ['Nagrywanie zaczynasz `vkBeginCommandBuffer`, a kończysz `vkEndCommandBuffer`. W środku funkcje `vkCmd…` tylko zapisują polecenia, nie wykonują ich. Dla trójkąta: zacznij render pass (wskazując framebuffer dla pobranego obrazu i kolor czyszczenia), zwiąż potok graficzny, narysuj 3 wierzchołki, zakończ render pass.',
     '`vkCmdDraw(cmd, vertexCount, instanceCount, firstVertex, firstInstance)` — trójkąt rysujesz jako 3 wierzchołki w 1 instancji. Później dojdą `vkCmdBindVertexBuffers`, `vkCmdBindIndexBuffer` (`vkCmdDrawIndexed`) i `vkCmdBindDescriptorSets`.'],
    points=['Kolejność: begin → begin render pass → bind pipeline → (bind buffers/descriptors) → draw → end render pass → end.',
            'Framebuffer wybierasz według indeksu obrazu ze swap chaina.',
            'Wywołania `vkCmd…` nie zwracają `VkResult`; błąd wychodzi dopiero na `vkEndCommandBuffer`.'],
    code=[fn('renderer.h', 'commandBufferRecord', title='Nagranie klatki: czyszczenie + trójkąt')],
    links=['render-pass', 'framebuffer', 'graphics-pipeline', 'index-buffer', 'descriptor-pool-sets'], keywords=['vkcmddraw', 'vkcmdbeginrenderpass', 'vkbegincommandbuffer'])
quiz('recording', 'Co robi funkcja vkCmdDraw wywołana między vkBeginCommandBuffer i vkEndCommandBuffer?',
     ['Zapisuje polecenie rysowania do bufora, nie wykonuje go od razu', 'Natychmiast rysuje na ekranie', 'Tworzy potok', 'Wysyła bufor do kolejki'], 0,
     'Funkcje vkCmd… tylko nagrywają polecenia. Wykonanie następuje po vkQueueSubmit.')

# ============================================================ RYSOWANIE KLATKI
concept('frame', 'vulkan', 'Rysowanie klatki', 2,
    'Pętla główna: pobierz obraz, wyślij nagrane komendy, pokaż wynik.',
    ['Każda klatka to trzy kroki: **acquire** (poproś swap chain o wolny obraz), **submit** (wyślij bufor komend rysujący na ten obraz) i **present** (oddaj gotowy obraz do wyświetlenia). Wszystkie wywołania są asynchroniczne, więc o kolejności pilnuje synchronizacja.'],
    figures=[fig('triangle-result', 'Efekt: pierwszy trójkąt z kolorami interpolowanymi z wierzchołków.')],
    code=[fn('application.h', 'loop', title='Pętla główna klatki')],
    links=['semaphore', 'fence'])

concept('acquire-image', 'frame', 'Pobranie obrazu (acquire)', 2,
    'Prośba o indeks wolnego obrazu ze swap chaina.',
    ['`vkAcquireNextImageKHR(device, swapchain, timeout, semaphore, fence, &index)` zwraca indeks obrazu, na który wolno rysować. Funkcja wraca zwykle od razu, ale obraz może jeszcze być czytany przez wyświetlacz. Dlatego sygnalizuje podany semafor, gdy obraz jest naprawdę gotowy. Dalsze etapy (submit) mają na ten semafor czekać.',
     '`timeout` w nanosekundach; `UINT64_MAX` wyłącza limit czasu. Kody `VK_ERROR_OUT_OF_DATE_KHR` i `VK_SUBOPTIMAL_KHR` oznaczają kłopot z rozmiarem okna.'],
    code=[fn('window.h', 'swapchainImageAcquire', title='vkAcquireNextImageKHR')],
    links=['swapchain', 'semaphore', 'swapchain-recreation'], keywords=['vkacquirenextimagekhr'])
quiz('acquire-image', 'Co zwraca vkAcquireNextImageKHR?',
     ['Indeks obrazu swap chaina, na który wolno rysować', 'Uchwyt do bufora komend', 'Rozmiar okna', 'Kod błędu shadera'], 0,
     'Indeks wskazuje obraz (i framebuffer), a semafor podany w wywołaniu sygnalizuje, kiedy obraz jest naprawdę wolny.')

concept('queue-submit', 'frame', 'Wysłanie do kolejki (submit)', 2,
    'Przekazanie nagranych komend do wykonania z określonymi zależnościami semaforów i fence’em.',
    ['`vkQueueSubmit` wysyła bufory komend do kolejki. W `VkSubmitInfo` mówisz, na jakie semafory czekać przed startem (`pWaitSemaphores`) i na którym etapie potoku (`pWaitDstStageMask`), jakie bufory wykonać (`pCommandBuffers`) i jakie semafory zasygnalizować po zakończeniu (`pSignalSemaphores`). Opcjonalny fence zasygnalizuje CPU, że praca się skończyła.',
     'Typowa konfiguracja: czekaj na semafor „obraz dostępny” na etapie `COLOR_ATTACHMENT_OUTPUT` (vertex shader może ruszyć wcześniej) i zasygnalizuj semafor „rendering zakończony”.'],
    code=[fn('renderer.h', 'commandBufferSubmit', title='Submit: czeka na obraz, sygnalizuje koniec renderingu')],
    links=['semaphore', 'fence', 'queue', 'command-buffer'], keywords=['vkqueuesubmit', 'wait stage'])
quiz('queue-submit', 'Do czego służy pWaitDstStageMask w VkSubmitInfo?',
     ['Wskazuje etap potoku, na którym wykonanie ma poczekać na semafor', 'Ustawia maskę kanałów koloru', 'Wybiera kolejkę', 'Określa liczbę wątków'], 0,
     'Dzięki temu np. etapy przed zapisem kolorów mogą ruszyć, zanim obraz będzie gotowy.')

concept('present', 'frame', 'Prezentacja (present)', 2,
    'Zwrot gotowego obrazu do swap chaina, by trafił na ekran.',
    ['`vkQueuePresentKHR` oddaje obraz do wyświetlenia według trybu prezentacji. W `VkPresentInfoKHR` podajesz swap chain, indeks obrazu i semafory, na które trzeba poczekać (tu: renderowanie zakończone), żeby nie pokazać niedokończonej klatki.',
     'Funkcja może zwrócić `VK_ERROR_OUT_OF_DATE_KHR` albo `VK_SUBOPTIMAL_KHR`: to sygnał do odtworzenia swap chaina.'],
    code=[fn('window.h', 'swapchainImagePresent', title='Present (i czekanie na fence — jedna klatka w locie)')],
    links=['swapchain', 'present-mode', 'semaphore', 'swapchain-recreation'], keywords=['vkqueuepresentkhr'])
quiz('present', 'Na co powinien czekać vkQueuePresentKHR?',
     ['Na semafor sygnalizowany po zakończeniu renderowania', 'Na zakończenie kompilacji shaderów', 'Na zamknięcie okna', 'Na odświeżenie VRAM'], 0,
     'Semafor renderFinished gwarantuje, że obraz jest gotowy, zanim zostanie przekazany do wyświetlenia.')

concept('frames-in-flight', 'frame', 'Klatki w locie', 3,
    'Kilka klatek przygotowywanych naraz, by CPU nie czekał bezczynnie na GPU.',
    ['W najprostszej wersji CPU po każdej klatce czeka na GPU, co marnuje czas obu. Rozwiązanie: **kilka klatek w locie** (np. 2): każda ma własny bufor komend, semafory i fence. Gdy GPU liczy klatkę N, CPU może już nagrywać klatkę N+1. Zasoby, które klatki modyfikują (np. uniform buffery), też muszą być zduplikowane. Zwykle `MAX_FRAMES_IN_FLIGHT = 2`.',
     'Na początku klatki czekasz na fence tej klatki (`vkWaitForFences`), potem go resetujesz (dopiero gdy na pewno wyślesz pracę!). Fence tworzysz od razu **zasygnalizowany** (`VK_FENCE_CREATE_SIGNALED_BIT`), bo inaczej pierwsza klatka zawiesiłaby się na zawsze.'],
    notes=[note('Przykład z codotaku ma **jedną** klatkę w locie: po każdym presencie czeka na fence i go resetuje. To proste i poprawne, ale CPU i GPU nie pracują równolegle.', 'warn'),
           note('Nowsze warstwy walidacji sugerują też trzymać semafory „render finished” osobno **dla każdego obrazu swap chaina** (indeksowane indeksem obrazu), a nie dla klatki w locie. Semafor przekazany do present bywa zajęty dłużej niż fence klatki.', 'warn')],
    code=[code('Dwie klatki w locie', '''
        #define MAX_FRAMES_IN_FLIGHT 2

        typedef struct {
            VkCommandBuffer commandBuffer;
            VkSemaphore imageAvailable, renderFinished;
            VkFence inFlight;                       // tworzony z VK_FENCE_CREATE_SIGNALED_BIT
        } Frame;

        Frame frames[MAX_FRAMES_IN_FLIGHT];
        uint32_t currentFrame = 0;

        void drawFrame(State *state) {
            Frame *f = &frames[currentFrame];

            vkWaitForFences(device, 1, &f->inFlight, VK_TRUE, UINT64_MAX);   // poprzednie użycie tej klatki skończone?

            uint32_t index;
            VkResult r = vkAcquireNextImageKHR(device, swapchain, UINT64_MAX, f->imageAvailable, VK_NULL_HANDLE, &index);
            if (r == VK_ERROR_OUT_OF_DATE_KHR) { swapchainRecreate(state); return; }

            vkResetFences(device, 1, &f->inFlight);   // reset dopiero gdy na pewno wyślemy pracę

            vkResetCommandBuffer(f->commandBuffer, 0);
            recordCommandBuffer(f->commandBuffer, index);

            VkPipelineStageFlags waitStage = VK_PIPELINE_STAGE_COLOR_ATTACHMENT_OUTPUT_BIT;
            vkQueueSubmit(queue, 1, &(VkSubmitInfo) {
                .sType = VK_STRUCTURE_TYPE_SUBMIT_INFO,
                .waitSemaphoreCount = 1,   .pWaitSemaphores = &f->imageAvailable, .pWaitDstStageMask = &waitStage,
                .commandBufferCount = 1,   .pCommandBuffers = &f->commandBuffer,
                .signalSemaphoreCount = 1, .pSignalSemaphores = &f->renderFinished,
            }, f->inFlight);

            vkQueuePresentKHR(queue, &(VkPresentInfoKHR) {
                .sType = VK_STRUCTURE_TYPE_PRESENT_INFO_KHR,
                .waitSemaphoreCount = 1, .pWaitSemaphores = &f->renderFinished,
                .swapchainCount = 1, .pSwapchains = &swapchain, .pImageIndices = &index,
            });

            currentFrame = (currentFrame + 1) % MAX_FRAMES_IN_FLIGHT;
        }
        ''')],
    links=['fence', 'semaphore', 'uniform-buffer', 'swapchain-recreation'], keywords=['double buffering', 'frames in flight', 'cpu gpu'])
quiz('frames-in-flight', 'Po co tworzy się fence z flagą VK_FENCE_CREATE_SIGNALED_BIT?',
     ['Żeby pierwsze vkWaitForFences nie zawiesiło programu w pierwszej klatce', 'Żeby fence działał szybciej', 'Żeby GPU nie mogło go resetować', 'To wymaganie swap chaina'], 0,
     'Na początku klatki czekasz na fence poprzedniego użycia. Przy pierwszej klatce nic go jeszcze nie zasygnalizowało, więc musi startować jako zasygnalizowany.')
quiz('frames-in-flight', 'Jaki jest sens więcej niż jednej klatki w locie?',
     ['CPU może przygotowywać następną klatkę, gdy GPU renderuje poprzednią', 'GPU renderuje dwa razy szybciej', 'Zmniejsza zużycie pamięci', 'Pozwala pominąć semafory'], 0,
     'Pozwala nakładać pracę CPU i GPU. Zasoby modyfikowane w każdej klatce trzeba wtedy zduplikować.')

# ============================================================ SYNCHRONIZACJA
concept('sync', 'vulkan', 'Synchronizacja', 3,
    'Narzędzia, które pilnują kolejności asynchronicznych operacji na GPU i między GPU a CPU.',
    ['Większość wywołań Vulkana jest asynchroniczna: funkcja wraca zanim GPU skończy pracę, a polecenia mogą wykonywać się w innej kolejności niż zostały wysłane. Dlatego musisz jawnie ustawić zależności. Do wyboru: **semafory** (kolejka ↔ kolejka), **fence’e** (GPU → CPU) i **bariery** (wewnątrz bufora komend).'],
    points=['**Semafor**: porządkuje operacje między kolejkami lub w jednej kolejce; CPU go nie widzi.',
            '**Fence**: informuje CPU, że GPU skończyło pracę (`vkWaitForFences`).',
            '**Bariera**: porządek i przejścia układu obrazów wewnątrz komend.'],
    links=['frames-in-flight'])

concept('semaphore', 'sync', 'Semafor (VkSemaphore)', 3,
    'Porządkuje operacje GPU: jedna sygnalizuje, druga czeka. CPU nie bierze udziału.',
    ['Semafory służą do porządkowania operacji w kolejkach. Przykład z klatki: rysowanie ma poczekać, aż obraz ze swap chaina będzie wolny (sygnalizuje go `vkAcquireNextImageKHR`), a prezentacja ma poczekać, aż skończy się rysowanie (sygnalizuje je submit). Wynika z tego, że potrzebne są dwa semafory: `imageAvailable` i `renderFinished`.',
     'To zależność typu „czekaj aż”: sygnał jest zużywany po zaczekaniu. Semafory nie blokują CPU: wątek idzie dalej, a GPU szereguje pracę. Aby zablokować CPU, użyj fence’a.'],
    code=[fn('renderer.h', 'syncObjectsCreate', 'syncObjectsDestroy', title='Dwa semafory i fence')],
    links=['acquire-image', 'queue-submit', 'present', 'fence'], keywords=['vkcreatesemaphore', 'binary semaphore'])
quiz('semaphore', 'Czym semafor różni się od fence’a?',
     ['Semafor porządkuje pracę GPU, fence informuje CPU o jej zakończeniu', 'Semafor blokuje wątek CPU', 'Fence działa tylko między kolejkami', 'Nie ma różnicy'], 0,
     'Semafory są dla zależności GPU↔GPU (kolejka-kolejka). Do czekania CPU na GPU używa się fence’ów.')

concept('fence', 'sync', 'Fence (VkFence)', 3,
    'Sygnał dla CPU, że GPU zakończyło wysłaną pracę.',
    ['Fence umożliwia CPU poczekać na GPU: przekazujesz go do `vkQueueSubmit`, a potem `vkWaitForFences` blokuje wątek do chwili zakończenia pracy. Po użyciu trzeba go ręcznie zresetować (`vkResetFences`).',
     'Typowy powód: nie wolno nadpisać bufora komend ani zasobów, które GPU jeszcze czyta. Bez fence’a nie wiesz, kiedy jest bezpiecznie. Czekanie można odłożyć na początek następnej klatki, żeby maksymalnie nakładać pracę CPU i GPU.'],
    code=[snippet('window.h', '    EXPECT(vkWaitForFences', 'Couldn\'t reset the fence")', 'Czekanie na fence i reset (z vkQueuePresent)'),
          fn('renderer.h', 'syncObjectsCreate', title='Utworzenie (tutaj bez flagi SIGNALED)')],
    links=['semaphore', 'frames-in-flight', 'queue-submit'], keywords=['vkwaitforfences', 'vkresetfences'])
quiz('fence', 'Kiedy fence staje się „zasygnalizowany”?',
     ['Gdy GPU zakończy pracę z vkQueueSubmit, w której go podano', 'Gdy CPU wywoła vkWaitForFences', 'Zaraz po vkCreateFence', 'Gdy zostanie wywołany present'], 0,
     'Podajesz fence w vkQueueSubmit, a GPU sygnalizuje go po zakończeniu wszystkich komend z tego submitu.')

concept('pipeline-barrier', 'sync', 'Bariery i przejścia układu', 3,
    'Synchronizacja i zmiana układu obrazu (layout) wewnątrz bufora komend.',
    ['Obrazy mają **układ** (layout) zależny od użycia: np. `TRANSFER_DST_OPTIMAL` do kopiowania do obrazu, `SHADER_READ_ONLY_OPTIMAL` do próbkowania w shaderze. Zmianę układu wykonujesz **barierą pamięci** (`vkCmdPipelineBarrier` z `VkImageMemoryBarrier`), która jednocześnie opisuje, które operacje muszą się skończyć (`srcStageMask`, `srcAccessMask`), a które mogą się zacząć (`dstStageMask`, `dstAccessMask`).',
     'Poprawne maski wynikają z tego, kto pisał, a kto będzie czytał. Np. przejście `UNDEFINED → TRANSFER_DST` nie musi na nic czekać (`srcAccess = 0`, etap `TOP_OF_PIPE`), a `TRANSFER_DST → SHADER_READ_ONLY` musi poczekać na zapis kopiowania, zanim fragment shader zacznie czytać.'],
    code=[code('Przejście układu obrazu (tekstura)', '''
        void transitionImageLayout(VkCommandBuffer cmd, VkImage image,
                                   VkImageLayout oldLayout, VkImageLayout newLayout) {
            VkImageMemoryBarrier barrier = {
                .sType = VK_STRUCTURE_TYPE_IMAGE_MEMORY_BARRIER,
                .oldLayout = oldLayout,
                .newLayout = newLayout,
                .srcQueueFamilyIndex = VK_QUEUE_FAMILY_IGNORED,
                .dstQueueFamilyIndex = VK_QUEUE_FAMILY_IGNORED,
                .image = image,
                .subresourceRange = { VK_IMAGE_ASPECT_COLOR_BIT, 0, 1, 0, 1 },
            };
            VkPipelineStageFlags src, dst;

            if (oldLayout == VK_IMAGE_LAYOUT_UNDEFINED && newLayout == VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL) {
                barrier.srcAccessMask = 0;
                barrier.dstAccessMask = VK_ACCESS_TRANSFER_WRITE_BIT;
                src = VK_PIPELINE_STAGE_TOP_OF_PIPE_BIT;
                dst = VK_PIPELINE_STAGE_TRANSFER_BIT;
            } else { // TRANSFER_DST_OPTIMAL -> SHADER_READ_ONLY_OPTIMAL
                barrier.srcAccessMask = VK_ACCESS_TRANSFER_WRITE_BIT;
                barrier.dstAccessMask = VK_ACCESS_SHADER_READ_BIT;
                src = VK_PIPELINE_STAGE_TRANSFER_BIT;
                dst = VK_PIPELINE_STAGE_FRAGMENT_SHADER_BIT;
            }
            vkCmdPipelineBarrier(cmd, src, dst, 0, 0, NULL, 0, NULL, 1, &barrier);
        }
        ''')],
    links=['image', 'buffer-to-image', 'subpass-dependency', 'mipmaps'], keywords=['layout transition', 'vkcmdpipelinebarrier', 'image memory barrier'])
quiz('pipeline-barrier', 'Jaki układ obrazu ustawisz, aby można było do niego kopiować dane z bufora?',
     ['VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL', 'VK_IMAGE_LAYOUT_PRESENT_SRC_KHR', 'VK_IMAGE_LAYOUT_SHADER_READ_ONLY_OPTIMAL', 'VK_IMAGE_LAYOUT_GENERAL tylko dla compute'], 0,
     'Obraz docelowy kopiowania musi być w TRANSFER_DST_OPTIMAL. Po kopiowaniu przeprowadzasz go w SHADER_READ_ONLY_OPTIMAL.')
