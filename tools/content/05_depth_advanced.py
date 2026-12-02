from vk import concept, note, fig, quiz, code, fn, snippet, raw

TUT = 'adaptacja z Vulkan Tutorial (C++ → C)'

# ============================================================ GŁĘBIA I MODELE
concept('depth3d', 'vulkan', 'Głębia i modele 3D', 3,
    'Prawdziwa trójwymiarowa scena: poprawna kolejność rysowania i wczytane modele.',
    ['Gdy geometria ma trzeci wymiar, kolejność rysowania trójkątów przestaje wystarczać: bliższe powinny zasłaniać dalsze niezależnie od kolejności. Tu wchodzi bufor głębi. Do tego dochodzi wczytywanie gotowych modeli zamiast ręcznie wpisanych wierzchołków.'],
    figures=[fig('geometry-3d', 'Dwa prostokąty na różnych głębokościach, czyli klasyczny test bufora głębi.')],
    links=['index-buffer'])

concept('depth-buffer', 'depth3d', 'Bufor głębi', 3,
    'Dodatkowy załącznik, który dla każdego piksela pamięta najbliższą głębię i odrzuca fragmenty ukryte za nią.',
    ['Bez bufora głębi trójkąty zasłaniają się w kolejności rysowania, więc dalszy może przykryć bliższy. Bufor głębi przechowuje dla każdego piksela głębię (0.0 = blisko, 1.0 = daleko). Fragment, który jest dalej niż zapisana wartość, jest odrzucany.',
     'W Vulkanie to osobny obraz (`VkImage` z `DEPTH_STENCIL_ATTACHMENT`) w formacie głębi, np. `VK_FORMAT_D32_SFLOAT` (trzeba sprawdzić wsparcie funkcją `vkGetPhysicalDeviceFormatProperties`). Wystarczy jeden na wszystkie klatki, bo renderowane są po kolei. Obraz potrzebuje widoku z aspektem `DEPTH`.',
     'Wymaga zmian w kilku miejscach: **render pass** dostaje drugi załącznik (głębia, `storeOp = DONT_CARE`, `finalLayout = DEPTH_STENCIL_ATTACHMENT_OPTIMAL`) i `pDepthStencilAttachment` w subpassie; zależność subpassu rozszerzasz o etapy `EARLY_FRAGMENT_TESTS`. **Framebuffer** ma dwa widoki (kolor + głębia). **Potok** włącza test głębi. **Clear values** mają teraz dwie pozycje: kolor i głębia = 1.0. Obraz głębi trzeba odtworzyć przy zmianie rozmiaru okna.'],
    figures=[fig('depth-result', 'Efekt: bliższy prostokąt zasłania dalszy, niezależnie od kolejności rysowania.')],
    code=[code('Format głębi, stan potoku i clear values', '''
        // 1. Wybór formatu wspieranego jako załącznik głębi
        VkFormat findDepthFormat(VkPhysicalDevice pd) {
            VkFormat candidates[] = { VK_FORMAT_D32_SFLOAT, VK_FORMAT_D32_SFLOAT_S8_UINT, VK_FORMAT_D24_UNORM_S8_UINT };
            for (int i = 0; i < 3; ++i) {
                VkFormatProperties props;
                vkGetPhysicalDeviceFormatProperties(pd, candidates[i], &props);
                if (props.optimalTilingFeatures & VK_FORMAT_FEATURE_DEPTH_STENCIL_ATTACHMENT_BIT)
                    return candidates[i];
            }
            EXPECT(1, "Couldn't find a supported depth format")
            return VK_FORMAT_UNDEFINED;
        }
        // 2. Obraz: usage = VK_IMAGE_USAGE_DEPTH_STENCIL_ATTACHMENT_BIT, tiling OPTIMAL,
        //    widok z .aspectMask = VK_IMAGE_ASPECT_DEPTH_BIT

        // 3. Render pass: drugi załącznik + odwołanie w subpassie
        VkAttachmentDescription depthAttachment = {
            .format = depthFormat,
            .samples = VK_SAMPLE_COUNT_1_BIT,
            .loadOp = VK_ATTACHMENT_LOAD_OP_CLEAR,
            .storeOp = VK_ATTACHMENT_STORE_OP_DONT_CARE,
            .stencilLoadOp = VK_ATTACHMENT_LOAD_OP_DONT_CARE,
            .stencilStoreOp = VK_ATTACHMENT_STORE_OP_DONT_CARE,
            .initialLayout = VK_IMAGE_LAYOUT_UNDEFINED,
            .finalLayout = VK_IMAGE_LAYOUT_DEPTH_STENCIL_ATTACHMENT_OPTIMAL,
        };
        VkAttachmentReference depthRef = { .attachment = 1, .layout = VK_IMAGE_LAYOUT_DEPTH_STENCIL_ATTACHMENT_OPTIMAL };
        // subpass: .pDepthStencilAttachment = &depthRef
        // dependency: stageMask |= EARLY_FRAGMENT_TESTS (src i dst),
        //             dstAccessMask |= VK_ACCESS_DEPTH_STENCIL_ATTACHMENT_WRITE_BIT

        // 4. Potok: test głębi
        VkPipelineDepthStencilStateCreateInfo depthStencil = {
            .sType = VK_STRUCTURE_TYPE_PIPELINE_DEPTH_STENCIL_STATE_CREATE_INFO,
            .depthTestEnable = VK_TRUE,
            .depthWriteEnable = VK_TRUE,
            .depthCompareOp = VK_COMPARE_OP_LESS,   // mniejsza głębia = bliżej
        };

        // 5. Czyszczenie: kolor + głębia (1.0 = najdalej)
        VkClearValue clearValues[2] = {
            { .color = {{ 0.0f, 0.0f, 0.0f, 1.0f }} },
            { .depthStencil = { 1.0f, 0 } },
        };
        ''', source=TUT)],
    links=['render-pass', 'framebuffer', 'rasterizer', 'fixed-functions', 'swapchain-recreation', 'multisampling'], keywords=['z-buffer', 'depth stencil', 'd32_sfloat', 'test głębi'])
quiz('depth-buffer', 'Jaką wartością czyścisz bufor głębi na początku klatki?',
     ['1.0 (najdalej)', '0.0 (najbliżej)', '−1.0', 'Wartością koloru tła'], 0,
     'Zakres głębi w Vulkanie to 0.0 (blisko) do 1.0 (daleko). Czyszczenie na 1.0 sprawia, że pierwszy narysowany fragment zawsze przejdzie test LESS.')
quiz('depth-buffer', 'Ile obrazów głębi zwykle potrzebujesz przy kilku obrazach w swap chainie?',
     ['Jeden, bo renderowanie jednej klatki odbywa się po kolei', 'Tyle, ile obrazów w swap chainie', 'Dwa na klatkę', 'Zero: wystarczy depth w pipeline'], 0,
     'Tylko jedna klatka jest renderowana naraz, więc jeden obraz głębi wystarcza (każdy framebuffer odwołuje się do niego).')

concept('model-loading', 'depth3d', 'Wczytywanie modeli', 2,
    'Odczyt siatki (wierzchołki + indeksy) z pliku OBJ i deduplikacja wierzchołków.',
    ['Prawdziwe modele to pliki (np. Wavefront **OBJ**), które wczytuje biblioteka (w C np. tinyobj_loader_c; tutorial w C++ używa tinyobjloader). Wynikiem są tablice pozycji, współrzędnych tekstury i ścian, w których każdy punkt ściany odwołuje się do **osobnych** indeksów pozycji i UV.',
     'Vulkan chce jednego indeksu na wierzchołek, więc trzeba je „spłaszczyć”: dla każdej unikalnej kombinacji (pozycja, UV) tworzysz jeden wierzchołek i zapamiętujesz jego indeks. Bez **deduplikacji** model ma wielokrotnie więcej wierzchołków (w przykładzie ok. 1,5 mln zamiast ok. 265 tys.). W C potrzebujesz do tego własnej mapy haszującej.',
     'Model i tekstura z przykładu („Viking room”, autor: nigelgoh, **CC BY 4.0**) wymagają podania autora. Dwie pułapki: OBJ ma początek współrzędnych tekstury w lewym dolnym rogu, a Vulkan w lewym górnym (odwróć `v = 1 − v`), a modele zwykle mają więcej niż 65 535 wierzchołków, więc bufor indeksów musi być `uint32_t` (`VK_INDEX_TYPE_UINT32`).'],
    figures=[fig('model-room', 'Model „Viking room” z teksturą wczytany z pliku OBJ. Model: „Viking room” autorstwa nigelgoh, CC BY 4.0 (źródło: Vulkan Tutorial).')],
    code=[code('Spłaszczanie indeksów OBJ z deduplikacją', '''
        // Nazwy pól jak w tinyobj_loader_c: attrib.vertices, attrib.texcoords, attrib.faces
        for (size_t i = 0; i < attrib.num_faces; ++i) {
            tinyobj_vertex_index_t idx = attrib.faces[i];      // po triangulacji: co 3 = jeden trójkąt

            Vertex v = {
                .pos = { attrib.vertices[3 * idx.v_idx + 0],
                         attrib.vertices[3 * idx.v_idx + 1],
                         attrib.vertices[3 * idx.v_idx + 2] },
                .texCoord = { attrib.texcoords[2 * idx.vt_idx + 0],
                              1.0f - attrib.texcoords[2 * idx.vt_idx + 1] },   // odwrócone V
                .color = { 1.0f, 1.0f, 1.0f },
            };

            uint32_t index;
            if (!vertexMapFind(&map, &v, &index)) {            // własna mapa Vertex -> indeks (np. stb_ds)
                index = vertexCount++;
                vertices[index] = v;
                vertexMapInsert(&map, &v, index);
            }
            indices[indexCount++] = index;
        }
        // rysowanie: vkCmdBindIndexBuffer(cmd, indexBuffer, 0, VK_INDEX_TYPE_UINT32);
        ''', source=TUT + ', API biblioteki tinyobj_loader_c')],
    links=['index-buffer', 'combined-image-sampler', 'depth-buffer'], keywords=['obj', 'tinyobj', 'mesh', 'siatka', 'deduplikacja'])
quiz('model-loading', 'Po co przy wczytywaniu modelu robi się deduplikację wierzchołków?',
     ['Żeby jeden unikalny wierzchołek był zapisany raz i używany przez wiele trójkątów (przez indeksy)', 'Żeby przyspieszyć wczytywanie pliku z dysku', 'Bo Vulkan nie przyjmuje powtórzonych wierzchołków', 'Żeby zmniejszyć rozdzielczość tekstury'], 0,
     'Dzięki temu bufor wierzchołków jest wielokrotnie mniejszy, a trójkąty odwołują się do wspólnych wierzchołków przez bufor indeksów.')

# ============================================================ ZAAWANSOWANE
concept('advanced', 'vulkan', 'Zaawansowane', 3,
    'Jakość obrazu (mipmapy, MSAA) i obliczenia ogólnego przeznaczenia (compute).',
    ['Gdy podstawy działają, warto dodać mipmapy (przy oddalaniu tekstur), multisampling (wygładzanie krawędzi) i compute shadery, czyli użycie GPU do obliczeń, nie tylko do rysowania.'])

concept('mipmaps', 'advanced', 'Mipmapy', 3,
    'Kolejne, coraz mniejsze wersje tekstury, które usuwają artefakty przy oddalaniu.',
    ['Gdy obiekt jest daleko, wiele pikseli tekstury przypada na jeden piksel ekranu, co daje migotanie i zniekształcenia. **Mipmapy** to łańcuch zmniejszanych kopii obrazu (każda dwa razy mniejsza), z których sampler wybiera właściwy poziom. Liczba poziomów to `floor(log2(max(szerokość, wysokość))) + 1`.',
     'Tutorial generuje je w czasie działania: po skopiowaniu poziomu 0 pętla zmniejsza obraz komendą `vkCmdBlitImage` (z filtrem liniowym) i dla każdego poziomu zmienia układ: poprzedni poziom `TRANSFER_DST → TRANSFER_SRC` (źródło blitu), a po blicie `→ SHADER_READ_ONLY`. Format musi wspierać liniowy blit (`SAMPLED_IMAGE_FILTER_LINEAR_BIT`), w przeciwnym razie mipmapy trzeba wczytać z pliku.',
     'W obrazie ustaw `mipLevels` i dodaj `TRANSFER_SRC` do `usage`, widok musi mieć `levelCount = mipLevels`, a sampler `maxLod` (np. `VK_LOD_CLAMP_NONE`) i `mipmapMode = LINEAR`.'],
    figures=[fig('mip-chain', 'Łańcuch mipmap: każdy poziom ma połowę wymiarów poprzedniego.'),
             fig('mip-compare', 'Bez mipmap (po lewej) i z mipmapami: gładsze, mniej migotania. Model: „Viking room” autorstwa nigelgoh, CC BY 4.0.')],
    code=[code('Generowanie mipmap przez blit', '''
        uint32_t mipLevels = (uint32_t) floor(log2(w > h ? w : h)) + 1;

        void generateMipmaps(State *state, VkImage image, VkFormat format, int32_t w, int32_t h, uint32_t mipLevels) {
            VkFormatProperties fp;
            vkGetPhysicalDeviceFormatProperties(state->context.physicalDevice, format, &fp);
            EXPECT(!(fp.optimalTilingFeatures & VK_FORMAT_FEATURE_SAMPLED_IMAGE_FILTER_LINEAR_BIT), "Format doesn't support linear blitting")

            VkCommandBuffer cmd = beginSingleTimeCommands(state);
            VkImageMemoryBarrier b = {
                .sType = VK_STRUCTURE_TYPE_IMAGE_MEMORY_BARRIER,
                .image = image,
                .srcQueueFamilyIndex = VK_QUEUE_FAMILY_IGNORED,
                .dstQueueFamilyIndex = VK_QUEUE_FAMILY_IGNORED,
                .subresourceRange = { VK_IMAGE_ASPECT_COLOR_BIT, 0, 1, 0, 1 },
            };

            int32_t mw = w, mh = h;
            for (uint32_t i = 1; i < mipLevels; ++i) {
                // poziom i-1 skończył się zapisywać -> teraz jest źródłem blitu
                b.subresourceRange.baseMipLevel = i - 1;
                b.oldLayout = VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL;
                b.newLayout = VK_IMAGE_LAYOUT_TRANSFER_SRC_OPTIMAL;
                b.srcAccessMask = VK_ACCESS_TRANSFER_WRITE_BIT;
                b.dstAccessMask = VK_ACCESS_TRANSFER_READ_BIT;
                vkCmdPipelineBarrier(cmd, VK_PIPELINE_STAGE_TRANSFER_BIT, VK_PIPELINE_STAGE_TRANSFER_BIT, 0, 0, NULL, 0, NULL, 1, &b);

                VkImageBlit blit = {
                    .srcOffsets = { {0, 0, 0}, {mw, mh, 1} },
                    .srcSubresource = { VK_IMAGE_ASPECT_COLOR_BIT, i - 1, 0, 1 },
                    .dstOffsets = { {0, 0, 0}, {mw > 1 ? mw / 2 : 1, mh > 1 ? mh / 2 : 1, 1} },
                    .dstSubresource = { VK_IMAGE_ASPECT_COLOR_BIT, i, 0, 1 },
                };
                vkCmdBlitImage(cmd, image, VK_IMAGE_LAYOUT_TRANSFER_SRC_OPTIMAL,
                                    image, VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL, 1, &blit, VK_FILTER_LINEAR);

                // poziom i-1 gotowy dla shadera
                b.oldLayout = VK_IMAGE_LAYOUT_TRANSFER_SRC_OPTIMAL;
                b.newLayout = VK_IMAGE_LAYOUT_SHADER_READ_ONLY_OPTIMAL;
                b.srcAccessMask = VK_ACCESS_TRANSFER_READ_BIT;
                b.dstAccessMask = VK_ACCESS_SHADER_READ_BIT;
                vkCmdPipelineBarrier(cmd, VK_PIPELINE_STAGE_TRANSFER_BIT, VK_PIPELINE_STAGE_FRAGMENT_SHADER_BIT, 0, 0, NULL, 0, NULL, 1, &b);

                if (mw > 1) mw /= 2;
                if (mh > 1) mh /= 2;
            }

            // ostatni poziom nie był źródłem blitu: TRANSFER_DST -> SHADER_READ_ONLY
            b.subresourceRange.baseMipLevel = mipLevels - 1;
            b.oldLayout = VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL;
            b.newLayout = VK_IMAGE_LAYOUT_SHADER_READ_ONLY_OPTIMAL;
            b.srcAccessMask = VK_ACCESS_TRANSFER_WRITE_BIT;
            b.dstAccessMask = VK_ACCESS_SHADER_READ_BIT;
            vkCmdPipelineBarrier(cmd, VK_PIPELINE_STAGE_TRANSFER_BIT, VK_PIPELINE_STAGE_FRAGMENT_SHADER_BIT, 0, 0, NULL, 0, NULL, 1, &b);

            endSingleTimeCommands(state, cmd);
        }
        ''', source=TUT)],
    links=['sampler', 'image', 'pipeline-barrier', 'image-view'], keywords=['mip', 'lod', 'vkcmdblitimage', 'levelcount'])
quiz('mipmaps', 'Ile poziomów mipmap ma tekstura 1024×512?',
     ['11 (floor(log2(1024)) + 1)', '10', '9', '5'], 0,
     'Liczba poziomów to floor(log2(max(w, h))) + 1 = 10 + 1 = 11, aż do rozmiaru 1×1.')

concept('multisampling', 'advanced', 'Multisampling (MSAA)', 3,
    'Wygładzanie krawędzi przez wiele próbek na piksel, z późniejszym uśrednieniem (resolve).',
    ['Krawędzie wielokątów mają „schodki”, bo piksel jest albo w całości w trójkącie, albo poza nim. MSAA pobiera wiele próbek na piksel (np. 4× lub 8×) i uśrednia wynik, więc brzegi dostają pośrednie kolory. Rasteryzator uruchamia fragment shader raz na piksel, a tylko pokrycie jest liczone na próbkę, więc jest tańszy niż renderowanie w wyższej rozdzielczości.',
     'Wymaga **obrazu wielopróbkowego** (z `samples > 1`, najlepiej `TRANSIENT_ATTACHMENT | COLOR_ATTACHMENT`), głębi o tej samej liczbie próbek oraz **załącznika resolve** (obraz ze swap chaina z `samples = 1`), do którego sterownik uśrednia wynik (`pResolveAttachments` w subpassie). Potok ustawia `rasterizationSamples` na tę samą wartość.',
     'Maksymalną liczbę próbek odczytujesz z `limits.framebufferColorSampleCounts & framebufferDepthSampleCounts`. Opcjonalnie włączysz `sampleShading` (funkcja urządzenia), by wygładzić też wnętrza tekstur, kosztem wydajności.'],
    figures=[fig('msaa-1', 'Bez MSAA: jedna próbka na piksel, schodkowe krawędzie.'),
             fig('msaa-2', 'MSAA ×4: cztery próbki na piksel, pośrednie wartości na krawędziach.'),
             fig('msaa-compare', 'Bez multisamplingu i z MSAA ×8. Model: „Viking room” autorstwa nigelgoh, CC BY 4.0.'),
             fig('sample-shading', 'Sample shading poprawia także ostrość wnętrz (wzór w kółka).')],
    code=[code('Liczba próbek i załączniki z resolve', '''
        VkSampleCountFlagBits getMaxUsableSampleCount(VkPhysicalDevice pd) {
            VkPhysicalDeviceProperties p;
            vkGetPhysicalDeviceProperties(pd, &p);
            VkSampleCountFlags counts = p.limits.framebufferColorSampleCounts & p.limits.framebufferDepthSampleCounts;
            VkSampleCountFlagBits order[] = { VK_SAMPLE_COUNT_64_BIT, VK_SAMPLE_COUNT_32_BIT, VK_SAMPLE_COUNT_16_BIT,
                                              VK_SAMPLE_COUNT_8_BIT,  VK_SAMPLE_COUNT_4_BIT,  VK_SAMPLE_COUNT_2_BIT };
            for (int i = 0; i < 6; ++i) if (counts & order[i]) return order[i];
            return VK_SAMPLE_COUNT_1_BIT;
        }

        // Obraz kolorowy z wieloma próbkami: .samples = msaaSamples,
        //   .usage = VK_IMAGE_USAGE_TRANSIENT_ATTACHMENT_BIT | VK_IMAGE_USAGE_COLOR_ATTACHMENT_BIT, mipLevels = 1

        // Render pass: załącznik 0 – kolor z próbkami, 1 – głębia z próbkami, 2 – resolve (obraz swap chaina)
        VkAttachmentDescription colorAttachment = {
            .format = swapchainFormat, .samples = msaaSamples,
            .loadOp = VK_ATTACHMENT_LOAD_OP_CLEAR, .storeOp = VK_ATTACHMENT_STORE_OP_STORE,
            .stencilLoadOp = VK_ATTACHMENT_LOAD_OP_DONT_CARE, .stencilStoreOp = VK_ATTACHMENT_STORE_OP_DONT_CARE,
            .initialLayout = VK_IMAGE_LAYOUT_UNDEFINED,
            .finalLayout = VK_IMAGE_LAYOUT_COLOR_ATTACHMENT_OPTIMAL,     // nie do prezentacji: zrobi to resolve
        };
        VkAttachmentDescription resolveAttachment = {
            .format = swapchainFormat, .samples = VK_SAMPLE_COUNT_1_BIT,
            .loadOp = VK_ATTACHMENT_LOAD_OP_DONT_CARE, .storeOp = VK_ATTACHMENT_STORE_OP_STORE,
            .stencilLoadOp = VK_ATTACHMENT_LOAD_OP_DONT_CARE, .stencilStoreOp = VK_ATTACHMENT_STORE_OP_DONT_CARE,
            .initialLayout = VK_IMAGE_LAYOUT_UNDEFINED,
            .finalLayout = VK_IMAGE_LAYOUT_PRESENT_SRC_KHR,
        };
        // subpass: .pColorAttachments = &colorRef (0), .pDepthStencilAttachment = &depthRef (1), .pResolveAttachments = &resolveRef (2)
        // framebuffer: { msaaColorView, depthView, swapchainImageView[i] }
        // potok: VkPipelineMultisampleStateCreateInfo { .rasterizationSamples = msaaSamples }
        ''', source=TUT)],
    links=['render-pass', 'rasterizer', 'depth-buffer', 'swapchain-recreation', 'sampler'], keywords=['msaa', 'antyaliasing', 'resolve', 'aliasing', 'sample shading'])
quiz('multisampling', 'Po co w MSAA jest załącznik resolve?',
     ['Do niego sterownik uśrednia próbki z obrazu wielopróbkowego do obrazu z jedną próbką na piksel', 'Przechowuje głębię', 'Służy do mipmap', 'Zawiera shadery'], 0,
     'Obraz wielopróbkowy nie może być prezentowany wprost. Sterownik uśrednia go do obrazu z jedną próbką, np. obrazu swap chaina.')

concept('compute-shader', 'advanced', 'Compute shader', 3,
    'Programy GPU do obliczeń ogólnych (np. symulacja cząsteczek), niezależne od potoku graficznego.',
    ['Karta graficzna to potężny procesor równoległy. Compute shader używa jej do dowolnych obliczeń, bez rysowania. Zalety: obliczenia nie obciążają CPU, dane zostają w pamięci GPU (nie trzeba ich przesyłać), a Vulkan łączy grafikę i compute w jednym API.',
     'Potok obliczeniowy jest dużo prostszy od graficznego: jedna faza (compute shader) i brak funkcji stałych. Tworzysz go przez `vkCreateComputePipelines`. Dane wchodzą i wychodzą przez deskryptory (uniformy, bufory storage, obrazy storage). Wywołujesz przez `vkCmdDispatch` w bufferze komend.'],
    figures=[fig('vulkan-pipeline-full', 'Pełny potok Vulkana: compute to osobna ścieżka obok potoku graficznego.'),
             fig('particles', 'Przykład z tutoriala: symulacja cząsteczek liczona w compute shaderze.')],
    code=[code('Compute shader i potok obliczeniowy', '''
        // --- GLSL (shader.comp): przesuwa cząsteczki ---
        // #version 450
        // layout(binding = 0) uniform ParameterUBO { float deltaTime; } ubo;
        // struct Particle { vec2 position; vec2 velocity; vec4 color; };
        // layout(std140, binding = 1) readonly buffer ParticlesIn  { Particle particlesIn[];  };
        // layout(std140, binding = 2)          buffer ParticlesOut { Particle particlesOut[]; };
        // layout(local_size_x = 256, local_size_y = 1, local_size_z = 1) in;   // rozmiar grupy roboczej
        // void main() {
        //     uint i = gl_GlobalInvocationID.x;
        //     particlesOut[i].position = particlesIn[i].position + particlesIn[i].velocity * ubo.deltaTime;
        //     particlesOut[i].velocity = particlesIn[i].velocity;
        // }

        // --- C: potok obliczeniowy ---
        EXPECT(vkCreateComputePipelines(device, VK_NULL_HANDLE, 1, &(VkComputePipelineCreateInfo) {
            .sType = VK_STRUCTURE_TYPE_COMPUTE_PIPELINE_CREATE_INFO,
            .layout = computePipelineLayout,
            .stage = {
                .sType = VK_STRUCTURE_TYPE_PIPELINE_SHADER_STAGE_CREATE_INFO,
                .stage = VK_SHADER_STAGE_COMPUTE_BIT,
                .module = computeShaderModule,
                .pName = "main",
            },
        }, NULL, &computePipeline), "Couldn't create compute pipeline")
        ''', source=TUT)],
    links=['ssbo', 'compute-dispatch', 'compute-sync', 'compute-queue', 'shader-modules', 'descriptor-set-layout'], keywords=['compute', 'gpgpu', 'cząsteczki', 'particles', 'dispatch'])
quiz('compute-shader', 'Które etapy ma potok obliczeniowy (compute pipeline)?',
     ['Tylko etap compute shadera, bez funkcji stałych', 'Wszystkie etapy jak potok graficzny', 'Vertex i fragment shader', 'Tylko rasteryzację'], 0,
     'Potok compute jest prosty: jeden shader i układ zasobów. Nie ma assemblera wejścia, rasteryzacji ani mieszania kolorów.')

concept('ssbo', 'compute-shader', 'Shader Storage Buffer (SSBO)', 3,
    'Duży bufor, z którego shader może czytać i do którego może zapisywać; „pamięć robocza” compute.',
    ['W przeciwieństwie do uniform buffera SSBO może być **zapisywany** przez shader i może być znacznie większy. W GLSL to `buffer` z tablicami o niezadanej długości, w Vulkanie `VK_BUFFER_USAGE_STORAGE_BUFFER_BIT` (często razem z `VERTEX_BUFFER`, by narysować wynik) i deskryptor `VK_DESCRIPTOR_TYPE_STORAGE_BUFFER`.',
     'W przykładzie z cząsteczkami używa się dwóch SSBO i **ping-pongu**: w klatce N czytamy z bufora A i piszemy do B, w N+1 odwrotnie. Ten sam bufor jest więc potem narysowany jako dane wierzchołków. Są też **obrazy storage** (`STORAGE_IMAGE`) do zapisu pikseli.'],
    figures=[fig('ssbo-pingpong', 'Ping-pong: odczyt i zapis zamieniają się buforami między klatkami.')],
    code=[code('Bufor storage i jego deskryptor', '''
        // usage: bufor czytany/zapisywany przez compute i rysowany jako wierzchołki
        VkBufferUsageFlags usage = VK_BUFFER_USAGE_STORAGE_BUFFER_BIT |
                                   VK_BUFFER_USAGE_VERTEX_BUFFER_BIT |
                                   VK_BUFFER_USAGE_TRANSFER_DST_BIT;   // wypełnienie przez staging

        VkDescriptorSetLayoutBinding ssboIn = {
            .binding = 1,
            .descriptorType = VK_DESCRIPTOR_TYPE_STORAGE_BUFFER,
            .descriptorCount = 1,
            .stageFlags = VK_SHADER_STAGE_COMPUTE_BIT,
        };
        ''', source=TUT)],
    links=['uniform-buffer', 'staging-buffer', 'compute-sync'], keywords=['storage buffer', 'ping-pong', 'ssbo'])
quiz('ssbo', 'Czym SSBO różni się od uniform buffera?',
     ['Shader może do niego zapisywać, a rozmiar bywa dużo większy', 'Jest tylko do odczytu', 'Można go użyć wyłącznie w fragment shaderze', 'Nie wymaga deskryptora'], 0,
     'Uniform buffer jest tylko do odczytu i niewielki. SSBO jest zapisywalny, co czyni go pamięcią roboczą compute.')

concept('compute-dispatch', 'compute-shader', 'Dispatch i grupy robocze', 3,
    'Jak pracę dzieli się na grupy robocze i wątki, i jak ją uruchomić `vkCmdDispatch`.',
    ['Przestrzeń obliczeń to trójwymiarowa siatka **grup roboczych** (work groups), z których każda ma `local_size_x × y × z` wywołań (wątków) zdefiniowanych w shaderze. `vkCmdDispatch(cmd, X, Y, Z)` uruchamia X·Y·Z grup. Wątki w grupie mogą dzielić pamięć i się synchronizować, między grupami nie.',
     'W shaderze identyfikujesz się przez wbudowane zmienne, np. `gl_GlobalInvocationID`. Dla 8192 cząsteczek i `local_size_x = 256` wywołujesz `vkCmdDispatch(cmd, 8192 / 256, 1, 1)`. Rozmiar grupy dobiera się do sprzętu (często wielokrotność 32 lub 64).'],
    figures=[fig('workgroups', 'Dispatch dzieli się na grupy robocze, a te na pojedyncze wywołania.')],
    code=[code('Uruchomienie compute w buforze komend', '''
        vkCmdBindPipeline(cmd, VK_PIPELINE_BIND_POINT_COMPUTE, computePipeline);
        vkCmdBindDescriptorSets(cmd, VK_PIPELINE_BIND_POINT_COMPUTE, computePipelineLayout,
                                0, 1, &computeDescriptorSets[currentFrame], 0, NULL);
        vkCmdDispatch(cmd, PARTICLE_COUNT / 256, 1, 1);
        ''', source=TUT)],
    links=['compute-shader', 'compute-sync'], keywords=['vkcmddispatch', 'work group', 'local size', 'gl_globalinvocationid'])
quiz('compute-dispatch', 'Dla 8192 cząsteczek i local_size_x = 256 ile grup roboczych uruchomisz w osi X?',
     ['32', '256', '8192', '2'], 0,
     '8192 / 256 = 32 grupy, a każda wykonuje 256 wywołań, więc łącznie 8192.')

concept('compute-queue', 'compute-shader', 'Kolejki compute', 2,
    'Compute potrzebuje rodziny kolejek z flagą COMPUTE; zwykle ta sama rodzina obsługuje też grafikę.',
    ['Do uruchamiania compute shaderów potrzebna jest rodzina kolejek z `VK_QUEUE_COMPUTE_BIT`. Specyfikacja gwarantuje, że jeśli urządzenie ma grafikę, to przynajmniej jedna rodzina obsługuje **jednocześnie** grafikę i compute. Wystarczy więc szukać rodziny z obiema flagami (`GRAPHICS | COMPUTE`), jak w przykładzie. Implementacje mogą też oferować osobne, dedykowane rodziny compute, które dają równoległość (async compute).'],
    code=[code('Warunek wyboru rodziny: grafika + compute', '''
        // w pętli po rodzinach kolejek (jak w queueFamilySelect z codotaku):
        VkQueueFlags wanted = VK_QUEUE_GRAPHICS_BIT | VK_QUEUE_COMPUTE_BIT;
        if ((properties.queueFlags & wanted) == wanted
            && glfwGetPhysicalDevicePresentationSupport(instance, physicalDevice, queueFamilyIndex)) {
            queueFamily = queueFamilyIndex;
            break;
        }
        ''', source='adaptacja codotaku_vulkan_tutorial · src/context.h (MIT) i Vulkan Tutorial')],
    links=['queue-families', 'compute-shader'], keywords=['async compute'])
quiz('compute-queue', 'Jak w prostym programie znajdziesz kolejkę nadającą się i do rysowania, i do compute?',
     ['Szukasz rodziny z obiema flagami: GRAPHICS i COMPUTE', 'Potrzebna jest druga karta graficzna', 'Wystarczy rodzina tylko z flagą TRANSFER', 'Compute działa wyłącznie na kolejce prezentacji'], 0,
     'Specyfikacja gwarantuje istnienie rodziny z obiema flagami, więc w prostym programie jedna kolejka obsłuży grafikę i compute.')

concept('compute-sync', 'compute-shader', 'Synchronizacja grafiki i compute', 3,
    'Rysowanie musi poczekać na wynik compute, a compute na dane z poprzedniej klatki.',
    ['Compute i grafika mogą pracować na tym samym buforze, więc potrzebna jest synchronizacja: compute w klatce N musi zakończyć zapis, zanim grafika zacznie czytać wynik jako dane wierzchołków, a następny compute nie może nadpisać bufora, który grafika jeszcze czyta.',
     'Praktyczny schemat: osobny bufor komend compute wysyłany **przed** grafiką, który sygnalizuje semafor `computeFinished`. Submit grafiki czeka na ten semafor na etapie `VERTEX_INPUT` (wtedy pierwszy etap grafiki, który używa danych) oraz na `imageAvailable` na etapie `COLOR_ATTACHMENT_OUTPUT`. Fence’e compute i grafiki pilnują, by CPU nie nadpisał zasobów w użyciu.'],
    code=[code('Dwa submity: compute, potem grafika', '''
        // 1. compute
        vkWaitForFences(device, 1, &computeInFlightFences[currentFrame], VK_TRUE, UINT64_MAX);
        vkResetFences(device, 1, &computeInFlightFences[currentFrame]);
        // ... nagraj compute (vkCmdDispatch) w computeCommandBuffers[currentFrame] ...
        vkQueueSubmit(computeQueue, 1, &(VkSubmitInfo) {
            .sType = VK_STRUCTURE_TYPE_SUBMIT_INFO,
            .commandBufferCount = 1, .pCommandBuffers = &computeCommandBuffers[currentFrame],
            .signalSemaphoreCount = 1, .pSignalSemaphores = &computeFinished[currentFrame],
        }, computeInFlightFences[currentFrame]);

        // 2. grafika czeka i na obraz, i na compute
        VkSemaphore waitSemaphores[] = { computeFinished[currentFrame], imageAvailable[currentFrame] };
        VkPipelineStageFlags waitStages[] = { VK_PIPELINE_STAGE_VERTEX_INPUT_BIT,
                                              VK_PIPELINE_STAGE_COLOR_ATTACHMENT_OUTPUT_BIT };
        vkQueueSubmit(graphicsQueue, 1, &(VkSubmitInfo) {
            .sType = VK_STRUCTURE_TYPE_SUBMIT_INFO,
            .waitSemaphoreCount = 2, .pWaitSemaphores = waitSemaphores, .pWaitDstStageMask = waitStages,
            .commandBufferCount = 1, .pCommandBuffers = &commandBuffers[currentFrame],
            .signalSemaphoreCount = 1, .pSignalSemaphores = &renderFinished[currentFrame],
        }, inFlightFences[currentFrame]);
        ''', source=TUT)],
    links=['semaphore', 'fence', 'frames-in-flight', 'ssbo', 'queue-submit'], keywords=['compute graphics sync', 'vertex input'])
quiz('compute-sync', 'Na jakim etapie potoku grafiki warto czekać na semafor z compute, jeśli wynik compute to dane wierzchołków?',
     ['VK_PIPELINE_STAGE_VERTEX_INPUT_BIT', 'VK_PIPELINE_STAGE_COLOR_ATTACHMENT_OUTPUT_BIT', 'VK_PIPELINE_STAGE_BOTTOM_OF_PIPE_BIT', 'VK_PIPELINE_STAGE_TRANSFER_BIT'], 0,
     'Dane wierzchołków są pobierane na etapie VERTEX_INPUT, więc tam trzeba poczekać na compute, a późniejsze etapy mogą już ruszyć.')
