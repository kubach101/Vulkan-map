from vk import concept, note, fig, quiz, code, fn, snippet, raw

TUT = 'adaptacja z Vulkan Tutorial (C++ → C)'

# ============================================================ BUFORY I PAMIĘĆ
concept('memory', 'vulkan', 'Bufory i pamięć', 2,
    'Dane wierzchołków, indeksy i uniformy trzeba samemu umieścić w pamięci GPU.',
    ['Dotąd wierzchołki były wpisane w shader. W prawdziwym programie dane przechowujesz w buforach w pamięci GPU i opisujesz potokowi ich układ. Vulkan nie zarządza pamięcią za Ciebie: tworzysz obiekt bufora, **osobno** alokujesz dla niego pamięć i je łączysz.'],
    links=['graphics-pipeline'])

concept('vertex-input', 'memory', 'Opis wejścia wierzchołków', 2,
    'Mówi potokowi, jak ułożone są dane wierzchołków w buforze: stride, offsety i formaty atrybutów.',
    ['Zamiast wpisywać współrzędne w shader, przekazujesz je z pamięci. Potrzebne są dwa opisy: **binding** (`VkVertexInputBindingDescription`: numer wiązania, krok między wierzchołkami `stride` i tryb `inputRate`: na wierzchołek lub na instancję) oraz **atrybuty** (`VkVertexInputAttributeDescription`: `location` w shaderze, `format` i `offset` w strukturze).',
     'Formaty atrybutów wyglądają jak formaty kolorów: `float` to `R32_SFLOAT`, `vec2` to `R32G32_SFLOAT`, `vec3` to `R32G32B32_SFLOAT`. W C `offsetof` daje poprawny offset pola. Opisy trafiają do `VkPipelineVertexInputStateCreateInfo`, a w vertex shaderze odpowiadają im zmienne `layout(location = N) in`.'],
    code=[code('Struktura wierzchołka i jej opis', '''
        typedef struct {
            float pos[2];     // location 0
            float color[3];   // location 1
        } Vertex;

        const Vertex vertices[] = {
            {{-0.5f, -0.5f}, {1.0f, 0.0f, 0.0f}},
            {{ 0.5f, -0.5f}, {0.0f, 1.0f, 0.0f}},
            {{ 0.5f,  0.5f}, {0.0f, 0.0f, 1.0f}},
            {{-0.5f,  0.5f}, {1.0f, 1.0f, 1.0f}},
        };

        VkVertexInputBindingDescription binding = {
            .binding = 0,
            .stride = sizeof(Vertex),
            .inputRate = VK_VERTEX_INPUT_RATE_VERTEX,
        };

        VkVertexInputAttributeDescription attributes[] = {
            { .location = 0, .binding = 0, .format = VK_FORMAT_R32G32_SFLOAT,    .offset = offsetof(Vertex, pos)   },
            { .location = 1, .binding = 0, .format = VK_FORMAT_R32G32B32_SFLOAT, .offset = offsetof(Vertex, color) },
        };

        VkPipelineVertexInputStateCreateInfo vertexInput = {
            .sType = VK_STRUCTURE_TYPE_PIPELINE_VERTEX_INPUT_STATE_CREATE_INFO,
            .vertexBindingDescriptionCount = 1,
            .pVertexBindingDescriptions = &binding,
            .vertexAttributeDescriptionCount = 2,
            .pVertexAttributeDescriptions = attributes,
        };
        // w shaderze: layout(location = 0) in vec2 inPosition;  layout(location = 1) in vec3 inColor;
        ''', source=TUT)],
    links=['graphics-pipeline', 'shader-modules', 'buffer'], keywords=['vertex attribute', 'binding description', 'stride', 'offsetof'])
quiz('vertex-input', 'Który format odpowiada atrybutowi vec3 złożonemu z trzech floatów?',
     ['VK_FORMAT_R32G32B32_SFLOAT', 'VK_FORMAT_R32_SFLOAT', 'VK_FORMAT_R8G8B8_UNORM', 'VK_FORMAT_R32G32_SFLOAT'], 0,
     'Formaty atrybutów nazywają się jak formaty kolorów: trzy 32-bitowe floaty to R32G32B32_SFLOAT.')

concept('buffer', 'memory', 'Bufor (VkBuffer)', 2,
    'Obiekt opisujący region danych: rozmiar i przeznaczenie, ale bez pamięci.',
    ['Bufor tworzysz przez `vkCreateBuffer` z `VkBufferCreateInfo`: `size`, `usage` (czemu służy: `VERTEX_BUFFER`, `INDEX_BUFFER`, `UNIFORM_BUFFER`, `TRANSFER_SRC/DST`…) i `sharingMode` (zwykle EXCLUSIVE: własność jednej rodziny kolejek).',
     'Samo utworzenie **nie** przydziela pamięci. Pytasz o wymagania (`vkGetBufferMemoryRequirements`: rozmiar, wyrównanie, dozwolone typy pamięci), alokujesz pamięć i wiążesz ją z buforem. Wszystko poniżej to kroki jednej, często opakowywanej w funkcję, procedury.'],
    code=[code('Pomocnik: bufor + pamięć', '''
        void createBuffer(State *state, VkDeviceSize size, VkBufferUsageFlags usage,
                          VkMemoryPropertyFlags properties, VkBuffer *buffer, VkDeviceMemory *memory) {
            VkDevice device = state->context.device;

            EXPECT(vkCreateBuffer(device, &(VkBufferCreateInfo) {
                .sType = VK_STRUCTURE_TYPE_BUFFER_CREATE_INFO,
                .size = size,
                .usage = usage,
                .sharingMode = VK_SHARING_MODE_EXCLUSIVE,
            }, state->config.allocator, buffer), "Couldn't create buffer")

            VkMemoryRequirements req;
            vkGetBufferMemoryRequirements(device, *buffer, &req);

            EXPECT(vkAllocateMemory(device, &(VkMemoryAllocateInfo) {
                .sType = VK_STRUCTURE_TYPE_MEMORY_ALLOCATE_INFO,
                .allocationSize = req.size,
                .memoryTypeIndex = findMemoryType(state, req.memoryTypeBits, properties),
            }, state->config.allocator, memory), "Couldn't allocate buffer memory")

            vkBindBufferMemory(device, *buffer, *memory, 0);
        }
        ''', source=TUT)],
    links=['memory-allocation', 'staging-buffer', 'vertex-input', 'index-buffer', 'uniform-buffer'], keywords=['vkcreatebuffer', 'usage', 'sharing mode'])
quiz('buffer', 'Co robi samo vkCreateBuffer?',
     ['Tworzy obiekt bufora, ale nie przydziela mu pamięci', 'Alokuje pamięć w VRAM', 'Kopiuje dane z CPU', 'Tworzy też widok bufora'], 0,
     'Pamięć trzeba osobno zaalokować (vkAllocateMemory) i powiązać z buforem (vkBindBufferMemory).')

concept('memory-allocation', 'memory', 'Alokacja pamięci', 3,
    'Dobór typu pamięci (host-visible, device-local), alokacja, wiązanie i mapowanie.',
    ['Karty graficzne oferują różne **typy pamięci** o różnych właściwościach. Z `VkMemoryRequirements` bierzesz maskę dozwolonych typów, a z `vkGetPhysicalDeviceMemoryProperties` listę typów, i wybierasz taki, który ma potrzebne flagi: `HOST_VISIBLE` (CPU może ją mapować i zapisywać), `HOST_COHERENT` (zapisy widoczne dla GPU bez ręcznego flushowania), `DEVICE_LOCAL` (najszybsza dla GPU).',
     'Dane z CPU zapisujesz przez `vkMapMemory` → `memcpy` → `vkUnmapMemory`. Pamięć zwalniasz `vkFreeMemory` po zniszczeniu bufora.',
     'Liczba pojedynczych alokacji jest ograniczona (`maxMemoryAllocationCount`, często ok. 4096), więc w prawdziwych programach alokuje się duże bloki i dzieli je między zasoby. Można to zrobić ręcznie z `offset`, albo użyć biblioteki Vulkan Memory Allocator (VMA).'],
    code=[code('Wybór typu pamięci i wpisanie danych', '''
        uint32_t findMemoryType(State *state, uint32_t typeBits, VkMemoryPropertyFlags wanted) {
            VkPhysicalDeviceMemoryProperties mem;
            vkGetPhysicalDeviceMemoryProperties(state->context.physicalDevice, &mem);

            for (uint32_t i = 0; i < mem.memoryTypeCount; ++i) {
                if ((typeBits & (1u << i)) && (mem.memoryTypes[i].propertyFlags & wanted) == wanted)
                    return i;
            }
            EXPECT(1, "Couldn't find a suitable memory type")
            return 0;
        }

        // zapis z CPU do pamięci HOST_VISIBLE | HOST_COHERENT
        void *data;
        vkMapMemory(device, memory, 0, size, 0, &data);
        memcpy(data, vertices, (size_t) size);
        vkUnmapMemory(device, memory);
        ''', source=TUT)],
    links=['buffer', 'staging-buffer', 'image'], keywords=['host visible', 'device local', 'host coherent', 'vma', 'vkallocatememory', 'vkmapmemory'])
quiz('memory-allocation', 'Którą pamięć wybierzesz, żeby CPU mógł ją zmapować i zapisać dane?',
     ['HOST_VISIBLE (zwykle z HOST_COHERENT)', 'DEVICE_LOCAL', 'LAZILY_ALLOCATED', 'PROTECTED'], 0,
     'HOST_VISIBLE pozwala mapować pamięć. HOST_COHERENT dodatkowo gwarantuje widoczność zapisów dla GPU bez ręcznego flushowania.')
quiz('memory-allocation', 'Dlaczego nie warto robić osobnego vkAllocateMemory dla każdego bufora w dużym programie?',
     ['Liczba alokacji jest ograniczona, więc lepiej alokować duże bloki', 'Bo vkAllocateMemory jest zabronione', 'Bo bufory nie potrzebują pamięci', 'Bo pamięć zwalnia się sama'], 0,
     'Limit maxMemoryAllocationCount bywa niski. Stąd podział dużych bloków lub biblioteka VMA.')

concept('staging-buffer', 'memory', 'Staging buffer', 3,
    'Tymczasowy bufor widoczny dla CPU, z którego kopiujesz dane do szybkiej pamięci GPU.',
    ['Pamięć `HOST_VISIBLE` jest wygodna, ale niekoniecznie najszybsza dla karty. Najlepsza dla GPU jest `DEVICE_LOCAL`, którą zwykle nie da się zmapować. Rozwiązanie: **staging buffer**. Zapisujesz dane do tymczasowego bufora `HOST_VISIBLE` (`TRANSFER_SRC`), a potem komendą `vkCmdCopyBuffer` kopiujesz je do docelowego bufora `DEVICE_LOCAL` (`TRANSFER_DST`).',
     'Kopiowanie to operacja transferowa, którą wykonujesz przez bufor komend. Zwykle jednorazowy (`ONE_TIME_SUBMIT`), który wysyłasz i czekasz na zakończenie. Rodziny kolejek z samym transferem mogą kopiować równolegle do grafiki.'],
    code=[code('Wierzchołki przez staging buffer', '''
        VkCommandBuffer beginSingleTimeCommands(State *state) {
            VkCommandBuffer cmd;
            vkAllocateCommandBuffers(state->context.device, &(VkCommandBufferAllocateInfo) {
                .sType = VK_STRUCTURE_TYPE_COMMAND_BUFFER_ALLOCATE_INFO,
                .level = VK_COMMAND_BUFFER_LEVEL_PRIMARY,
                .commandPool = state->renderer.commandPool,
                .commandBufferCount = 1,
            }, &cmd);
            vkBeginCommandBuffer(cmd, &(VkCommandBufferBeginInfo) {
                .sType = VK_STRUCTURE_TYPE_COMMAND_BUFFER_BEGIN_INFO,
                .flags = VK_COMMAND_BUFFER_USAGE_ONE_TIME_SUBMIT_BIT,
            });
            return cmd;
        }

        void endSingleTimeCommands(State *state, VkCommandBuffer cmd) {
            vkEndCommandBuffer(cmd);
            vkQueueSubmit(state->context.queue, 1, &(VkSubmitInfo) {
                .sType = VK_STRUCTURE_TYPE_SUBMIT_INFO,
                .commandBufferCount = 1,
                .pCommandBuffers = &cmd,
            }, VK_NULL_HANDLE);
            vkQueueWaitIdle(state->context.queue);   // prosto: czekamy aż kopia się skończy
            vkFreeCommandBuffers(state->context.device, state->renderer.commandPool, 1, &cmd);
        }

        void vertexBufferCreate(State *state, VkBuffer *vertexBuffer, VkDeviceMemory *vertexMemory) {
            VkDeviceSize size = sizeof(vertices);

            VkBuffer staging; VkDeviceMemory stagingMemory;
            createBuffer(state, size, VK_BUFFER_USAGE_TRANSFER_SRC_BIT,
                         VK_MEMORY_PROPERTY_HOST_VISIBLE_BIT | VK_MEMORY_PROPERTY_HOST_COHERENT_BIT,
                         &staging, &stagingMemory);

            void *data;
            vkMapMemory(state->context.device, stagingMemory, 0, size, 0, &data);
            memcpy(data, vertices, (size_t) size);
            vkUnmapMemory(state->context.device, stagingMemory);

            createBuffer(state, size, VK_BUFFER_USAGE_TRANSFER_DST_BIT | VK_BUFFER_USAGE_VERTEX_BUFFER_BIT,
                         VK_MEMORY_PROPERTY_DEVICE_LOCAL_BIT, vertexBuffer, vertexMemory);

            VkCommandBuffer cmd = beginSingleTimeCommands(state);
            vkCmdCopyBuffer(cmd, staging, *vertexBuffer, 1, &(VkBufferCopy) { .size = size });
            endSingleTimeCommands(state, cmd);

            vkDestroyBuffer(state->context.device, staging, state->config.allocator);
            vkFreeMemory(state->context.device, stagingMemory, state->config.allocator);
        }

        // przy nagrywaniu klatki (vertexBuffer: VkBuffer utworzony powyżej):
        VkDeviceSize offset = 0;
        vkCmdBindVertexBuffers(cmd, 0, 1, &vertexBuffer, &offset);
        vkCmdDraw(cmd, 4, 1, 0, 0);
        ''', source=TUT)],
    links=['buffer', 'memory-allocation', 'queue-families', 'image', 'buffer-to-image'], keywords=['vkcmdcopybuffer', 'transfer', 'device local'])
quiz('staging-buffer', 'Po co używa się staging buffera?',
     ['By zapisać dane z CPU, a potem skopiować je do szybszej pamięci DEVICE_LOCAL', 'By przyspieszyć kompilację shaderów', 'By ominąć synchronizację', 'By zmniejszyć rozmiar tekstur'], 0,
     'Pamięć DEVICE_LOCAL jest najszybsza dla GPU, ale zwykle nie da się jej zmapować. Dane idą więc najpierw do bufora HOST_VISIBLE.')

concept('index-buffer', 'memory', 'Bufor indeksów', 1,
    'Pozwala używać wierzchołków wielokrotnie, więc nie trzeba ich duplikować.',
    ['Prostokąt to dwa trójkąty, czyli 6 wierzchołków, z których 2 powtarzają się. Zamiast je duplikować, trzymasz 4 wierzchołki w buforze wierzchołków, a w **buforze indeksów** wypisujesz, które z nich tworzą kolejne trójkąty. Przy modelach 3D z setek tysięcy trójkątów oszczędność jest ogromna.',
     'Tworzysz go jak bufor wierzchołków (przez staging) z `VK_BUFFER_USAGE_INDEX_BUFFER_BIT`. Typ indeksu: `uint16_t` (`VK_INDEX_TYPE_UINT16`, do 65 535 wierzchołków) albo `uint32_t`. Rysujesz `vkCmdDrawIndexed` zamiast `vkCmdDraw`.'],
    figures=[fig('index-buffer', 'Bez indeksów prostokąt ma 6 wierzchołków (z duplikatami). Z indeksami wystarczą 4.'),
             fig('quad', 'Efekt: prostokąt narysowany z indeksami.')],
    code=[code('Rysowanie z indeksami', '''
        const uint16_t indices[] = { 0, 1, 2, 2, 3, 0 };
        // bufor tworzymy jak wierzchołkowy (staging), z usage:
        //   VK_BUFFER_USAGE_TRANSFER_DST_BIT | VK_BUFFER_USAGE_INDEX_BUFFER_BIT

        VkDeviceSize offset = 0;
        vkCmdBindVertexBuffers(cmd, 0, 1, &vertexBuffer, &offset);
        vkCmdBindIndexBuffer(cmd, indexBuffer, 0, VK_INDEX_TYPE_UINT16);
        vkCmdDrawIndexed(cmd, sizeof(indices) / sizeof(indices[0]), 1, 0, 0, 0);
        ''', source=TUT)],
    links=['staging-buffer', 'model-loading'], keywords=['vkcmddrawindexed', 'indeksy'])
quiz('index-buffer', 'Ile wierzchołków i indeksów potrzeba do narysowania prostokąta z użyciem bufora indeksów?',
     ['4 wierzchołki i 6 indeksów', '6 wierzchołków i 4 indeksy', '4 wierzchołki i 4 indeksy', '3 wierzchołki i 6 indeksów'], 0,
     'Dwa trójkąty to 6 indeksów, ale wierzchołki na przekątnej są wspólne, więc wystarczą 4.')

# ============================================================ DESKRYPTORY
concept('descriptors', 'vulkan', 'Deskryptory i uniformy', 3,
    'Sposób, w jaki shadery dostają dostęp do buforów i tekstur (zasobów spoza wierzchołków).',
    ['Do shaderów trzeba przekazywać nie tylko wierzchołki, ale też macierze transformacji, tekstury, parametry. Robi się to przez **deskryptory**: małe obiekty wskazujące zasób. Trzy elementy: **layout** (jakie bindingi), **pool** (skąd alokujesz) i **zestaw** (set) z konkretnymi zasobami.'],
    links=['pipeline-layout'])

concept('uniform-buffer', 'descriptors', 'Uniform buffer', 2,
    'Bufor ze stałymi dla całego wywołania rysowania (np. macierze model/widok/rzut), zmienianymi co klatkę.',
    ['Typowy przykład: macierze **model**, **view** i **projection** w jednej strukturze (`UniformBufferObject`), którą vertex shader mnoży przez pozycję. Dane zmieniają się w każdej klatce, np. obrót, więc kopiowanie ich przez staging buffer byłoby nieefektywne. Używa się bufora `UNIFORM_BUFFER` w pamięci `HOST_VISIBLE`, który **mapuje się raz na stałe** i co klatkę nadpisuje (persistent mapping).',
     'Skoro kilka klatek jest w locie, potrzeba jednego uniform buffera na każdą z nich, inaczej CPU nadpisałby dane, które GPU jeszcze czyta.',
     '**Wyrównanie.** Układ struktury w C musi zgadzać się z GLSL: skalar 4 bajty, `vec2` 8, `vec3`/`vec4` 16, zagnieżdżona struktura i `mat4` wyrównane do 16. Macierze `mat4` pasują do GLSL bez dodatkowych zabiegów, ale `vec3` po skalarze potrafi zepsuć układ, więc pilnuj kolejności pól i w razie potrzeby dodaj `alignas(16)`.',
     'Uwaga na układ współrzędnych: w Vulkanie oś Y obrazu jest odwrócona względem OpenGL, a głębia ma zakres 0 do 1. W macierzy rzutowania ustaw `proj[1][1] *= -1`, a cglm zdefiniuj z `CGLM_FORCE_DEPTH_ZERO_TO_ONE`.'],
    code=[code('Struktura uniformów, shader i aktualizacja', '''
        // --- C (cglm) ---
        typedef struct {
            mat4 model;
            mat4 view;
            mat4 proj;
        } UniformBufferObject;

        // bufor mapujemy raz: vkMapMemory(device, uniformMemory[i], 0, sizeof(ubo), 0, &uniformMapped[i]);

        void updateUniformBuffer(State *state, uint32_t frame, double time, float aspect) {
            UniformBufferObject ubo;
            glm_rotate_make(ubo.model, (float) time * glm_rad(90.0f), (vec3){0.0f, 0.0f, 1.0f});
            glm_lookat((vec3){2.0f, 2.0f, 2.0f}, (vec3){0.0f, 0.0f, 0.0f}, (vec3){0.0f, 0.0f, 1.0f}, ubo.view);
            glm_perspective(glm_rad(45.0f), aspect, 0.1f, 10.0f, ubo.proj);
            ubo.proj[1][1] *= -1;                      // Y odwrócone w Vulkanie
            memcpy(uniformMapped[frame], &ubo, sizeof(ubo));
        }

        // --- GLSL (vertex shader) ---
        // layout(binding = 0) uniform UniformBufferObject {
        //     mat4 model; mat4 view; mat4 proj;
        // } ubo;
        // void main() { gl_Position = ubo.proj * ubo.view * ubo.model * vec4(inPosition, 0.0, 1.0); }
        ''', source=TUT)],
    links=['descriptor-set-layout', 'descriptor-pool-sets', 'frames-in-flight', 'buffer'], keywords=['ubo', 'mvp', 'cglm', 'wyrównanie', 'alignment', 'macierze'])
quiz('uniform-buffer', 'Dlaczego uniform buffer zwykle ma osobną kopię dla każdej klatki w locie?',
     ['Żeby CPU nie nadpisał danych, które GPU właśnie czyta', 'Bo bufory są jednorazowe', 'Bo GPU nie umie czytać tego samego bufora dwa razy', 'Żeby zaoszczędzić pamięć'], 0,
     'Gdy GPU renderuje klatkę N, CPU może już aktualizować dane dla N+1. Wspólny bufor oznaczałby wyścig.')
quiz('uniform-buffer', 'Co zrobić z elementem proj[1][1] macierzy projekcji, gdy używasz biblioteki stworzonej dla OpenGL w Vulkanie?',
     ['Pomnożyć przez −1, bo oś Y obrazu jest odwrócona', 'Ustawić na 0', 'Nic, to samo co w OpenGL', 'Zamienić z proj[0][0]'], 0,
     'Vulkan ma odwróconą oś Y względem OpenGL, więc znak skali Y trzeba odwrócić (albo odwrócić viewport).')

concept('descriptor-set-layout', 'descriptors', 'Layout zestawu deskryptorów', 3,
    'Deklaruje, jakie zasoby (binding, typ, etapy shaderów) znajdą się w zestawie.',
    ['`VkDescriptorSetLayout` opisuje typy zasobów, które zostaną dowiązane: dla każdego **bindingu** podajesz numer (zgodny z `layout(binding = N)` w shaderze), typ (`UNIFORM_BUFFER`, `COMBINED_IMAGE_SAMPLER`, `STORAGE_BUFFER`…), liczbę elementów (tablica) i etapy shaderów, które go używają (`stageFlags`).',
     'Layout wchodzi do `VkPipelineLayout`, więc potok „wie”, czego się spodziewać. Później alokujesz zestaw o tym layoucie i wypełniasz go faktycznymi zasobami.'],
    code=[code('Layout z jednym uniform bufferem', '''
        VkDescriptorSetLayoutBinding uboBinding = {
            .binding = 0,
            .descriptorType = VK_DESCRIPTOR_TYPE_UNIFORM_BUFFER,
            .descriptorCount = 1,
            .stageFlags = VK_SHADER_STAGE_VERTEX_BIT,
        };

        EXPECT(vkCreateDescriptorSetLayout(device, &(VkDescriptorSetLayoutCreateInfo) {
            .sType = VK_STRUCTURE_TYPE_DESCRIPTOR_SET_LAYOUT_CREATE_INFO,
            .bindingCount = 1,
            .pBindings = &uboBinding,
        }, NULL, &descriptorSetLayout), "Couldn't create descriptor set layout")
        ''', source=TUT)],
    links=['pipeline-layout', 'descriptor-pool-sets', 'uniform-buffer', 'combined-image-sampler'], keywords=['binding', 'vkcreatedescriptorsetlayout'])
quiz('descriptor-set-layout', 'Co łączy binding w layoucie z shaderem?',
     ['Numer bindingu zgodny z layout(binding = N)', 'Nazwa zmiennej', 'Kolejność deklaracji w pliku', 'Rozmiar bufora'], 0,
     'Binding w VkDescriptorSetLayoutBinding odpowiada numerowi w deklaracji uniformu w GLSL.')

concept('descriptor-pool-sets', 'descriptors', 'Pula i zestawy deskryptorów', 3,
    'Zestawy wiążą konkretne zasoby z bindingami. Alokujesz je z puli, a potem wiążesz przy rysowaniu.',
    ['Zestawy deskryptorów (`VkDescriptorSet`) nie są tworzone bezpośrednio, tylko alokowane z **puli** (`VkDescriptorPool`), której rozmiary podajesz z góry (ile deskryptorów każdego typu i ile zestawów w sumie). Zestaw alokujesz zgodnie z layoutem, po czym **wypełniasz** go przez `vkUpdateDescriptorSets` (np. wskazując konkretny bufor).',
     'Przy rysowaniu wiążesz zestaw do potoku: `vkCmdBindDescriptorSets` (potrzebuje `VkPipelineLayout`). Pula niszczona jest razem z zestawami, więc ich nie zwalniasz osobno.'],
    code=[code('Pula, zestaw i wiązanie', '''
        // pula: miejsce na MAX_FRAMES_IN_FLIGHT zestawów z jednym uniform bufferem każdy
        VkDescriptorPoolSize poolSize = {
            .type = VK_DESCRIPTOR_TYPE_UNIFORM_BUFFER,
            .descriptorCount = MAX_FRAMES_IN_FLIGHT,
        };
        vkCreateDescriptorPool(device, &(VkDescriptorPoolCreateInfo) {
            .sType = VK_STRUCTURE_TYPE_DESCRIPTOR_POOL_CREATE_INFO,
            .poolSizeCount = 1, .pPoolSizes = &poolSize,
            .maxSets = MAX_FRAMES_IN_FLIGHT,
        }, NULL, &descriptorPool);

        // alokacja zestawów (po jednym na klatkę, ten sam layout)
        VkDescriptorSetLayout layouts[MAX_FRAMES_IN_FLIGHT] = { descriptorSetLayout, descriptorSetLayout };
        vkAllocateDescriptorSets(device, &(VkDescriptorSetAllocateInfo) {
            .sType = VK_STRUCTURE_TYPE_DESCRIPTOR_SET_ALLOCATE_INFO,
            .descriptorPool = descriptorPool,
            .descriptorSetCount = MAX_FRAMES_IN_FLIGHT,
            .pSetLayouts = layouts,
        }, descriptorSets);

        // wypełnienie: set[i] <- uniformBuffer[i]
        for (uint32_t i = 0; i < MAX_FRAMES_IN_FLIGHT; ++i) {
            VkDescriptorBufferInfo bufferInfo = { .buffer = uniformBuffers[i], .offset = 0, .range = sizeof(UniformBufferObject) };
            vkUpdateDescriptorSets(device, 1, &(VkWriteDescriptorSet) {
                .sType = VK_STRUCTURE_TYPE_WRITE_DESCRIPTOR_SET,
                .dstSet = descriptorSets[i], .dstBinding = 0, .dstArrayElement = 0,
                .descriptorType = VK_DESCRIPTOR_TYPE_UNIFORM_BUFFER,
                .descriptorCount = 1, .pBufferInfo = &bufferInfo,
            }, 0, NULL);
        }

        // przy nagrywaniu:
        vkCmdBindDescriptorSets(cmd, VK_PIPELINE_BIND_POINT_GRAPHICS, pipelineLayout, 0, 1, &descriptorSets[currentFrame], 0, NULL);
        ''', source=TUT)],
    links=['descriptor-set-layout', 'uniform-buffer', 'pipeline-layout', 'recording'], keywords=['vkallocatedescriptorsets', 'vkupdatedescriptorsets', 'descriptor pool'])
quiz('descriptor-pool-sets', 'Jak „wypełniasz” zestaw deskryptorów konkretnym buforem?',
     ['Funkcją vkUpdateDescriptorSets z VkWriteDescriptorSet', 'Przez vkBindBufferMemory', 'Przez vkCmdCopyBuffer', 'Samo alokowanie zestawu wystarczy'], 0,
     'Po alokacji zestaw jest pusty. Dopiero vkUpdateDescriptorSets wiąże do bindingu faktyczny bufor lub obraz.')

# ============================================================ TEKSTURY
concept('textures', 'vulkan', 'Tekstury', 3,
    'Obrazy próbkowane w shaderach: tworzenie obrazu, kopiowanie pikseli i dostęp przez sampler.',
    ['Dodanie tekstury to kilka kroków: wczytanie pikseli z pliku do staging buffera, utworzenie `VkImage` w pamięci GPU, skopiowanie danych z odpowiednimi przejściami układu, utworzenie widoku i samplera oraz wskazanie ich shaderom przez deskryptor.'],
    figures=[fig('texture-statue', 'Przykładowa tekstura używana w tutorialu.')],
    links=['image', 'sampler'])

concept('image', 'textures', 'Obraz (VkImage)', 3,
    'Dwuwymiarowa (lub 1D/3D) tablica pikseli z formatem, układem i użyciem, z własną pamięcią.',
    ['Obrazy tworzysz podobnie jak bufory: `VkImageCreateInfo` (typ, wymiary, format, liczba mipmap i warstw, `tiling`, `usage`, liczba próbek) → wymagania pamięci → alokacja → powiązanie. Ważne decyzje: `format` (zwykle `VK_FORMAT_R8G8B8A8_SRGB`), `tiling` (**OPTIMAL**: piksele układane najlepiej dla GPU, ale nie da się ich czytać wprost z CPU; LINEAR: czytelne dla CPU), `usage` (np. `TRANSFER_DST | SAMPLED` dla tekstury) oraz `initialLayout` (`UNDEFINED`).',
     'Piksele wczytujesz np. biblioteką stb_image (`stbi_load` z wymuszeniem 4 kanałów RGBA), kopiujesz do staging buffera, a stamtąd do obrazu. Do próbkowania w shaderze potrzebujesz jeszcze `VkImageView` (i samplera).'],
    code=[code('Tekstura: wczytanie i utworzenie obrazu', '''
        int w, h, channels;
        stbi_uc *pixels = stbi_load("textures/texture.jpg", &w, &h, &channels, STBI_rgb_alpha);
        VkDeviceSize imageSize = (VkDeviceSize) w * h * 4;
        // ... staging buffer (TRANSFER_SRC) i memcpy(pixels) jak przy wierzchołkach ...
        stbi_image_free(pixels);

        EXPECT(vkCreateImage(device, &(VkImageCreateInfo) {
            .sType = VK_STRUCTURE_TYPE_IMAGE_CREATE_INFO,
            .imageType = VK_IMAGE_TYPE_2D,
            .extent = { (uint32_t) w, (uint32_t) h, 1 },
            .mipLevels = 1,
            .arrayLayers = 1,
            .format = VK_FORMAT_R8G8B8A8_SRGB,
            .tiling = VK_IMAGE_TILING_OPTIMAL,
            .initialLayout = VK_IMAGE_LAYOUT_UNDEFINED,
            .usage = VK_IMAGE_USAGE_TRANSFER_DST_BIT | VK_IMAGE_USAGE_SAMPLED_BIT,
            .sharingMode = VK_SHARING_MODE_EXCLUSIVE,
            .samples = VK_SAMPLE_COUNT_1_BIT,
        }, NULL, &textureImage), "Couldn't create image")

        VkMemoryRequirements req;
        vkGetImageMemoryRequirements(device, textureImage, &req);
        vkAllocateMemory(device, &(VkMemoryAllocateInfo) {
            .sType = VK_STRUCTURE_TYPE_MEMORY_ALLOCATE_INFO,
            .allocationSize = req.size,
            .memoryTypeIndex = findMemoryType(state, req.memoryTypeBits, VK_MEMORY_PROPERTY_DEVICE_LOCAL_BIT),
        }, NULL, &textureMemory);
        vkBindImageMemory(device, textureImage, textureMemory, 0);
        ''', source=TUT)],
    links=['buffer-to-image', 'pipeline-barrier', 'image-view', 'staging-buffer', 'memory-allocation'], keywords=['vkcreateimage', 'tiling', 'stb_image', 'format'])
quiz('image', 'Który tiling wybierzesz dla tekstury, z której GPU czyta najwydajniej?',
     ['VK_IMAGE_TILING_OPTIMAL', 'VK_IMAGE_TILING_LINEAR', 'VK_IMAGE_TILING_NONE', 'VK_IMAGE_TILING_HOST'], 0,
     'OPTIMAL układa piksele po swojemu dla GPU (bez bezpośredniego dostępu z CPU). LINEAR jest czytelny dla CPU, ale wolniejszy.')

concept('buffer-to-image', 'textures', 'Kopiowanie bufora do obrazu', 3,
    'Dane pikseli lecą ze staging buffera do obrazu, z przejściami układu przed i po.',
    ['Kopiowanie opisuje `VkBufferImageCopy`: offset w buforze, długość wiersza i wysokość obrazu w buforze (0 oznacza „ciasno upakowane”), region obrazu i poziom mipmap. Komenda to `vkCmdCopyBufferToImage` i wymaga, by obraz był w układzie `TRANSFER_DST_OPTIMAL`.',
     'Sekwencja: `UNDEFINED → TRANSFER_DST_OPTIMAL` → kopiowanie → `TRANSFER_DST_OPTIMAL → SHADER_READ_ONLY_OPTIMAL`, żeby shader mógł z obrazu czytać. Wszystko w jednorazowym buforze komend.'],
    code=[code('Kopiowanie pikseli do obrazu', '''
        VkCommandBuffer cmd = beginSingleTimeCommands(state);

        transitionImageLayout(cmd, textureImage, VK_IMAGE_LAYOUT_UNDEFINED, VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL);

        VkBufferImageCopy region = {
            .bufferOffset = 0,
            .bufferRowLength = 0,        // 0 = ciasno upakowane
            .bufferImageHeight = 0,
            .imageSubresource = { VK_IMAGE_ASPECT_COLOR_BIT, 0, 0, 1 },
            .imageOffset = { 0, 0, 0 },
            .imageExtent = { (uint32_t) w, (uint32_t) h, 1 },
        };
        vkCmdCopyBufferToImage(cmd, stagingBuffer, textureImage,
                               VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL, 1, &region);

        transitionImageLayout(cmd, textureImage, VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL,
                                                VK_IMAGE_LAYOUT_SHADER_READ_ONLY_OPTIMAL);
        endSingleTimeCommands(state, cmd);
        ''', source=TUT)],
    links=['staging-buffer', 'image', 'pipeline-barrier'], keywords=['vkcmdcopybuffertoimage', 'bufferimagecopy'])
quiz('buffer-to-image', 'W jakim układzie musi być obraz docelowy w vkCmdCopyBufferToImage?',
     ['VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL', 'VK_IMAGE_LAYOUT_UNDEFINED', 'VK_IMAGE_LAYOUT_PRESENT_SRC_KHR', 'VK_IMAGE_LAYOUT_SHADER_READ_ONLY_OPTIMAL'], 0,
     'Przed kopią przejście UNDEFINED→TRANSFER_DST_OPTIMAL, po kopii TRANSFER_DST_OPTIMAL→SHADER_READ_ONLY_OPTIMAL.')

concept('sampler', 'textures', 'Sampler', 2,
    'Obiekt określający, jak shader odczytuje teksturę: filtrowanie, powtarzanie, anizotropia.',
    ['Shader zwykle nie czyta pikseli tekstury wprost, ale przez **sampler**, który zajmuje się filtrowaniem i transformacjami. Tworzysz go z `VkSamplerCreateInfo`: filtry powiększania i pomniejszania (`magFilter`/`minFilter`: NEAREST lub LINEAR (dwuliniowe)), tryb adresowania poza zakresem 0–1 (`addressModeU/V/W`: REPEAT, MIRRORED_REPEAT, CLAMP_TO_EDGE, CLAMP_TO_BORDER) oraz **filtrowanie anizotropowe** (`anisotropyEnable`, `maxAnisotropy`), które poprawia teksturę oglądaną pod ostrym kątem.',
     'Sampler nie jest związany z konkretnym obrazem, jeden można użyć do wielu tekstur. Anizotropia to funkcja urządzenia, którą trzeba **włączyć przy tworzeniu urządzenia logicznego** (`samplerAnisotropy`), inaczej walidacja zgłosi błąd.'],
    figures=[fig('filtering', 'Bez filtrowania vs filtrowanie dwuliniowe.'),
             fig('anisotropy', 'Bez anizotropii vs 16× (kratka z dużej odległości).'),
             fig('address-modes', 'Tryby adresowania: repeat, mirrored repeat, clamp to edge, clamp to border.')],
    code=[code('Sampler z filtrowaniem anizotropowym', '''
        // przy tworzeniu urządzenia: VkPhysicalDeviceFeatures f = { .samplerAnisotropy = VK_TRUE };  deviceInfo.pEnabledFeatures = &f;

        VkPhysicalDeviceProperties props;
        vkGetPhysicalDeviceProperties(physicalDevice, &props);

        EXPECT(vkCreateSampler(device, &(VkSamplerCreateInfo) {
            .sType = VK_STRUCTURE_TYPE_SAMPLER_CREATE_INFO,
            .magFilter = VK_FILTER_LINEAR,
            .minFilter = VK_FILTER_LINEAR,
            .addressModeU = VK_SAMPLER_ADDRESS_MODE_REPEAT,
            .addressModeV = VK_SAMPLER_ADDRESS_MODE_REPEAT,
            .addressModeW = VK_SAMPLER_ADDRESS_MODE_REPEAT,
            .anisotropyEnable = VK_TRUE,
            .maxAnisotropy = props.limits.maxSamplerAnisotropy,
            .borderColor = VK_BORDER_COLOR_INT_OPAQUE_BLACK,
            .unnormalizedCoordinates = VK_FALSE,
            .compareEnable = VK_FALSE,
            .compareOp = VK_COMPARE_OP_ALWAYS,
            .mipmapMode = VK_SAMPLER_MIPMAP_MODE_LINEAR,
        }, NULL, &textureSampler), "Couldn't create sampler")
        ''', source=TUT)],
    links=['combined-image-sampler', 'mipmaps', 'logical-device'], keywords=['filtrowanie', 'anizotropia', 'anisotropy', 'address mode', 'repeat', 'bilinear'])
quiz('sampler', 'Co trzeba zrobić, by użyć filtrowania anizotropowego?',
     ['Włączyć funkcję samplerAnisotropy przy tworzeniu urządzenia logicznego', 'Zmienić tryb present', 'Dodać drugą kolejkę', 'Wyłączyć mipmapy'], 0,
     'Anizotropia to opcjonalna funkcja urządzenia. Bez jej włączenia warstwy walidacji zgłoszą błąd przy tworzeniu samplera.')

concept('combined-image-sampler', 'textures', 'Połączony sampler obrazu', 3,
    'Deskryptor łączący widok obrazu i sampler, dostępny w shaderze jako `sampler2D`.',
    ['Teksturę udostępniasz fragment shaderowi przez deskryptor typu `VK_DESCRIPTOR_TYPE_COMBINED_IMAGE_SAMPLER`. Dodajesz binding do layoutu (`stageFlags = FRAGMENT`), zwiększasz rozmiar puli i zapisujesz do zestawu `VkDescriptorImageInfo` (sampler + widok + układ `SHADER_READ_ONLY_OPTIMAL`).',
     'Aby w ogóle wiedzieć, *gdzie* czytać, wierzchołki dostają **współrzędne tekstury** (UV: (0,0) to lewy górny róg, (1,1) prawy dolny), które potok interpoluje na fragmenty. Fragment shader wywołuje `texture(texSampler, fragTexCoord)`.'],
    figures=[fig('textured-quad', 'Prostokąt z teksturą (bez mnożenia przez kolor wierzchołków).')],
    code=[code('Tekstura w shaderze i deskryptorze', '''
        // GLSL (fragment shader)
        // layout(binding = 1) uniform sampler2D texSampler;
        // layout(location = 0) in vec3 fragColor;
        // layout(location = 1) in vec2 fragTexCoord;
        // layout(location = 0) out vec4 outColor;
        // void main() { outColor = texture(texSampler, fragTexCoord); }

        // layout: drugi binding
        VkDescriptorSetLayoutBinding samplerBinding = {
            .binding = 1,
            .descriptorType = VK_DESCRIPTOR_TYPE_COMBINED_IMAGE_SAMPLER,
            .descriptorCount = 1,
            .stageFlags = VK_SHADER_STAGE_FRAGMENT_BIT,
        };

        // zapis do zestawu
        VkDescriptorImageInfo imageInfo = {
            .imageLayout = VK_IMAGE_LAYOUT_SHADER_READ_ONLY_OPTIMAL,
            .imageView = textureImageView,
            .sampler = textureSampler,
        };
        vkUpdateDescriptorSets(device, 1, &(VkWriteDescriptorSet) {
            .sType = VK_STRUCTURE_TYPE_WRITE_DESCRIPTOR_SET,
            .dstSet = descriptorSets[i], .dstBinding = 1, .dstArrayElement = 0,
            .descriptorType = VK_DESCRIPTOR_TYPE_COMBINED_IMAGE_SAMPLER,
            .descriptorCount = 1, .pImageInfo = &imageInfo,
        }, 0, NULL);
        // pula: dodaj VkDescriptorPoolSize { COMBINED_IMAGE_SAMPLER, MAX_FRAMES_IN_FLIGHT }
        ''', source=TUT)],
    links=['sampler', 'image-view', 'descriptor-set-layout', 'descriptor-pool-sets', 'vertex-input'], keywords=['sampler2d', 'uv', 'współrzędne tekstury', 'texture coordinates'])
quiz('combined-image-sampler', 'Jakiego typu deskryptora używasz, by w fragment shaderze mieć sampler2D?',
     ['VK_DESCRIPTOR_TYPE_COMBINED_IMAGE_SAMPLER', 'VK_DESCRIPTOR_TYPE_UNIFORM_BUFFER', 'VK_DESCRIPTOR_TYPE_STORAGE_BUFFER', 'VK_DESCRIPTOR_TYPE_INPUT_ATTACHMENT'], 0,
     'Łączy widok obrazu i sampler w jednym deskryptorze, więc w GLSL czytasz funkcją texture(sampler2D, uv).')
