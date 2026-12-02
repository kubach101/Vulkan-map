from vk import en, qen

en('vulkan', 'Vulkan',
   'A low-level, cross-platform API for 3D graphics and general GPU computing.',
   ['This map arranges concepts in the order you meet them when writing your first program: from the instance, through the window and swap chain, the graphics pipeline, commands and synchronization, to buffers, textures, depth and advanced features.'])

en('basics', 'Basics',
   'What Vulkan is and how working with its API looks, before you write the first line of code.',
   ['Vulkan requires you to describe everything explicitly: the device, memory, pipeline state and synchronization. In return you get predictable performance and full control. Read this branch first.'])

en('what-is-vulkan', 'What Vulkan is',
   'An API designed from scratch for modern GPUs: explicit, verbose, with as little guesswork in the driver as possible.',
   ['Older APIs (OpenGL, Direct3D 11) appeared when graphics cards were mostly fixed-function. New features were bolted onto existing abstractions, so the driver had to guess the programmer\'s intent. Hence the many "game-ready" driver updates and the differences between vendors, e.g. in the shader syntax they accept.',
    'Vulkan fixes this: you describe your intent explicitly (a more verbose API, less work for the driver), commands can be created and submitted from many threads at once, shaders use one standard bytecode (SPIR-V) instead of a compiler in every driver, and graphics and compute live in a single API.',
    'The price? You set everything up from scratch: the frame buffer, buffer and texture memory, synchronization. The driver does far less for you, so mistakes rarely end in a readable exception.'],
   ['Cross-platform: Windows, Linux, Android (and macOS/iOS through the MoltenVK layer).',
    'Explicitness instead of driver guesswork: a lot of code, but predictable performance.',
    'It is not for everyone. If you are interested in making games rather than graphics itself, consider an engine (Unreal, Unity) or OpenGL.'],
   ['The tutorial these descriptions come from was written in 2016 and its author notes that it no longer shows best practice (e.g. dynamic rendering has replaced render passes). Up-to-date material: vulkan.org/learn.'],
   code=['Program skeleton: configuration → init → loop → cleanup'])
qen('what-is-vulkan', 'Which of the following is the main design goal of Vulkan compared to OpenGL?',
    ['Describing intent explicitly so the driver does not have to guess', 'Automatic GPU memory management', 'Running only on one vendor\'s cards', 'Replacing shaders with fixed-function state'],
    'Vulkan is more verbose precisely to cut driver overhead and make performance predictable. You manage memory and synchronization yourself.')
qen('what-is-vulkan', 'In what format does Vulkan accept shaders?',
    ['SPIR-V (bytecode)', 'Plain-text GLSL', 'HLSL on Windows only', '.cubin files'],
    'The standard SPIR-V bytecode reduces differences between drivers, because not every driver has to implement its own GLSL compiler.')

en('big-picture', 'A triangle in 8 steps',
   'An overview of every component needed to draw the first triangle.',
   ['Every concept on this map is one of the steps below or an elaboration of it. When you get lost in details, come back here to see where you are in the big picture.',
    'A peculiarity of Vulkan: almost all graphics pipeline configuration has to be known up front. Changing the shader or the vertex layout means creating a new pipeline object. In return the driver can optimize everything ahead of time, and large state changes are explicit.'],
   ['**1.** `VkInstance` and choosing a graphics card (`VkPhysicalDevice`).',
    '**2.** The logical device `VkDevice` and a queue `VkQueue`.',
    '**3.** A window, `VkSurfaceKHR` and a swap chain (`VkSwapchainKHR`).',
    '**4.** Image views (`VkImageView`) and framebuffers (`VkFramebuffer`).',
    '**5.** A render pass: which images we use and how.',
    '**6.** The graphics pipeline (`VkPipeline`): shaders and GPU state.',
    '**7.** A command pool and command buffer (`VkCommandBuffer`) with the draw commands.',
    '**8.** The main loop: acquire an image → submit commands → present, with semaphores enforcing order.'],
   code=['The steps from the list in code: init and cleanup (reverse order)'])
qen('big-picture', 'Which object describes what kind of images are used in rendering and how to treat their contents (e.g. clear them before drawing)?',
    ['Render pass', 'Command pool', 'Semaphore', 'Validation layer'],
    'A render pass describes the attachment types and their usage, while a framebuffer binds concrete images to those "slots".')
qen('big-picture', 'Why does changing a shader in Vulkan usually mean creating a new VkPipeline?',
    ['Almost all pipeline state is fixed up front rather than changed dynamically', 'Because shaders are compiled every frame', 'Because a pipeline is tied to a single window', 'Because Vulkan does not allow more than one shader'],
    'It is the equivalent of ahead-of-time compilation: more work up front, but better optimization and predictability. Only a few things, such as the viewport, can change dynamically.')

en('api-conventions', 'API conventions',
   'What the names, `CreateInfo` structs, `sType`, `pNext` and `VkResult` error codes look like.',
   ['Functions have a `vk` prefix, types (structs and enums) a `Vk` prefix and constants `VK_`. You pass parameters to most functions in structs, e.g. you create objects with the `Vk…CreateInfo` + `vkCreate…` pattern. In C, designated initializers (`.field = …`) and compound literals `&(VkX){…}` help a lot.',
    'Many structs require you to write their own type into the `sType` field, and `pNext` can point to an extension struct (usually NULL). Functions that create and destroy objects also take a `VkAllocationCallbacks*`, i.e. a custom driver-memory allocator (usually NULL).',
    'Almost every function returns a `VkResult`: `VK_SUCCESS` or an error code. It is worth checking every result, e.g. with a macro like `EXPECT` below.'],
   ['Every `vkCreate…` has a matching `vkDestroy…`; destroy resources in the reverse order of creation.',
    'The "two calls" pattern: first ask for the number of elements (`NULL` as output), then for the elements themselves.'],
   code=['A macro that checks VkResult', 'The typical pattern: CreateInfo as a compound literal'])
qen('api-conventions', 'What is the sType field in Vulkan structs for?',
    ['It tells which type the struct is (needed e.g. for pNext)', 'It selects the type of graphics card', 'It defines the shader type', 'It sets the number of threads'],
    'The driver reads sType to recognize the struct, especially in extension chains through pNext.')

en('validation-layers', 'Validation layers',
   'Optional layers that check API usage and report errors. Without them Vulkan usually just crashes.',
   ['Vulkan has minimal overhead and hardly checks for errors; a wrong parameter ends in undefined behavior. That is why validation layers exist (`VK_LAYER_KHRONOS_validation` from the Vulkan SDK): they hook in between the application and the driver and check parameters, object leaks and dependencies between threads.',
    'You enable them when creating the instance (`ppEnabledLayerNames`). Messages go to a callback you register through the `VK_EXT_debug_utils` extension (a `VkDebugUtilsMessengerEXT` object). Enable the layers only in debug builds, because they cost performance.',
    'It is worth chaining the messenger struct into `pNext` of `VkInstanceCreateInfo`, so you also catch errors from `vkCreateInstance` and `vkDestroyInstance` themselves.'],
   ['Always develop with validation layers on.',
    'The `VK_EXT_debug_utils` extension has to be added to the instance extension list.',
    'You fetch extension functions through `vkGetInstanceProcAddr`.'],
   code=['Enabling the layer and the debug messenger'])
qen('validation-layers', 'How do you enable validation layers in code?',
    ['By giving their names in VkInstanceCreateInfo (ppEnabledLayerNames)', 'By calling vkEnableValidation()', 'By compiling shaders with the -g flag', 'By changing the present mode'],
    'Layers are enabled when creating the instance. Messages are received by a callback registered via VK_EXT_debug_utils.')

en('dev-environment', 'Development environment',
   'The Vulkan SDK, a window library (GLFW), a shader compiler (glslc) and a build system.',
   ['You need a card and driver with Vulkan support and the **Vulkan SDK** from LunarG: headers, the loader, validation layers and tools. The window and rendering surface come from **GLFW**. For matrix math in C you can use a library like cglm; the C++ tutorial uses GLM.',
    'Shaders are written in GLSL and compiled to SPIR-V with `glslc` (from Google shaderc) or `glslangValidator`. On Fedora: `sudo dnf install glslc`. You build the example code with CMake, linking the `glfw` and `vulkan` libraries.'],
   ['Check the installation: `vulkaninfo` lists devices, and `glslc` with no arguments should complain about missing input files.',
    'Compiling shaders: `glslc shader.vert -o vert.spv` and `glslc shader.frag -o frag.spv`.'],
   code=['CMake for a C project (GLFW + Vulkan)'])
qen('dev-environment', 'Which tool compiles GLSL shaders to SPIR-V bytecode?',
    ['glslc (or glslangValidator)', 'vulkaninfo', 'cmake', 'gdb'],
    'glslc and glslangValidator turn GLSL into SPIR-V, which is only then loaded into a VkShaderModule.')

en('init', 'Initialization',
   'The first three objects of every program: an instance, a graphics card and a logical device with a queue.',
   ['Before you draw anything you have to "say hello" to Vulkan: create an instance, pick a physical device (GPU), decide which queue families you will use and create the logical device that all further commands go through.'])

en('instance', 'Instance (VkInstance)',
   'The connection between your application and the Vulkan library; the starting point for everything.',
   ['A Vulkan application starts with a `VkInstance`. You create it by describing your application (`VkApplicationInfo`: name, engine name, requested API version) and the extensions you will use. GLFW tells you which extensions are needed for a window via `glfwGetRequiredInstanceExtensions`.',
    'Only from the instance can you query the available hardware. At the end you destroy it as the very last object (after the logical device).'],
   ['`apiVersion` selects the minimum Vulkan version (e.g. `VK_API_VERSION_1_3`).',
    'Extensions (e.g. for the window surface) and layers (validation) are enabled right here.',
    'The instance is global, and logical devices depend on it.'],
   code=['Creating and destroying the instance'])
qen('instance', 'Where does the list of instance extensions needed for the window come from in this example?',
    ['From glfwGetRequiredInstanceExtensions', 'From a driver configuration file', 'From vkGetPhysicalDeviceFeatures', 'From the application name'],
    'GLFW knows which WSI extensions the platform needs, so it suggests them through glfwGetRequiredInstanceExtensions.')

en('physical-device', 'Physical device (GPU)',
   'A representation of a specific graphics card that you query for capabilities and choose to work with.',
   ['After creating the instance you enumerate Vulkan-compatible cards with `vkEnumeratePhysicalDevices` (the "two calls" pattern: first the count, then the list). You can query each `VkPhysicalDevice` for properties (name, type, limits, VRAM size) and supported features (`VkPhysicalDeviceFeatures`).',
    'You can pick a device by requirements, e.g. prefer a discrete card, or require support for a certain queue family or feature (like anisotropy). A physical device is only a description of hardware. It does not execute commands itself; the logical device does.'],
   ['You never destroy a `VkPhysicalDevice`: it belongs to the instance.',
    'Selection criteria: GPU type (discrete/integrated), limits, features, extensions, queue families.'],
   ['The codotaku example takes the first card it finds. That is enough for simplicity, but a real program should rate the devices.'],
   code=['Getting the first device'])
qen('physical-device', 'What is a VkPhysicalDevice?',
    ['A handle describing a specific graphics card that you do not destroy yourself', 'An object that executes draw commands', 'A command queue', 'A copy of VRAM'],
    'It is a description of hardware tied to the instance. Commands are executed by a VkDevice (the logical device).')

en('queue-families', 'Queue families',
   'Groups of queues that handle specific kinds of operations: graphics, compute, transfer, presentation.',
   ['Almost everything in Vulkan (drawing, memory copies) runs asynchronously by submitting commands to a queue. Queues come from **queue families**, and each family supports a set of operations (`VK_QUEUE_GRAPHICS_BIT`, `COMPUTE`, `TRANSFER`…). There may be, say, separate families for graphics, compute and copying.',
    'You look for a family that can both draw and present to your window. You check presentation with a platform-specific function; here `glfwGetPhysicalDevicePresentationSupport` is used, while in plain Vulkan you do it with `vkGetPhysicalDeviceSurfaceSupportKHR`.'],
   ['You query families with `vkGetPhysicalDeviceQueueFamilyProperties`.',
    'The availability of families is also a criterion for choosing a physical device.',
    'Many families = potential parallelism (e.g. transfers in the background).'],
   code=['Looking for a family with graphics and presentation'])
qen('queue-families', 'What does the VK_QUEUE_GRAPHICS_BIT flag in queue family properties mean?',
    ['Queues of this family accept graphics commands', 'The queue runs on the CPU only', 'The family handles only memory copies', 'The family is reserved for the driver'],
    'Every family supports particular operations. For drawing you need a family with the graphics bit.')

en('logical-device', 'Logical device (VkDevice)',
   'The main object through which you create resources and submit commands; it describes the features and queues used.',
   ['You create a `VkDevice` from the chosen `VkPhysicalDevice`. In `VkDeviceCreateInfo` you give: which queues you want (`VkDeviceQueueCreateInfo`: family index, count, priority 0.0–1.0), which device features to enable (`VkPhysicalDeviceFeatures`) and which device extensions (e.g. `VK_KHR_swapchain`).',
    'Almost every later object (swap chain, buffers, pipeline, semaphores…) is created with a function that takes a `VkDevice`. This is your working context with the GPU.'],
   ['`VK_KHR_swapchain` has to be enabled to present images in a window.',
    'Enable only the features you really use.',
    'You destroy it before the instance.'],
   code=['A device with one queue and a swap chain'])
qen('logical-device', 'Which device extension must be enabled to show an image in a window?',
    ['VK_KHR_swapchain', 'VK_EXT_debug_utils', 'VK_KHR_compute', 'VK_KHR_window'],
    'The swap chain is an extension (KHR). You enable it in VkDeviceCreateInfo when creating the logical device.')

en('queue', 'Queue (VkQueue)',
   'The place where you submit commands; it executes them asynchronously on the GPU.',
   ['Queues are created together with the logical device, and you get a handle to them with `vkGetDeviceQueue(device, family, index, &queue)`. You do not destroy them separately because they go away with the `VkDevice`.',
    'You submit command buffers (`vkQueueSubmit`) and request image presentation (`vkQueuePresentKHR`) on a queue. Execution is asynchronous, so semaphores and fences enforce order.'],
   code=['Getting the queue and the whole initialization stage'])
qen('queue', 'When do you release (destroy) a VkQueue object?',
    ['Never manually: it goes away with the VkDevice', 'After every frame', 'Before destroying the instance, with a separate vkDestroyQueue', 'Right after vkQueueSubmit'],
    'Queues are created with the logical device and released with it; there is no vkDestroyQueue function.')
