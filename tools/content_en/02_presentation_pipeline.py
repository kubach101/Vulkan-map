from vk import en, qen

en('presentation', 'Presenting the image', 'How the rendering result reaches the screen: the window surface, the swap chain and image views.',
   ['Vulkan itself knows nothing about windows. To show an image you need the WSI (Window System Interface) extensions: a **surface** (`VkSurfaceKHR`) representing the window and a **swap chain** (`VkSwapchainKHR`), a queue of images to draw to and display.'])

en('surface', 'Window surface (VkSurfaceKHR)', 'A cross-platform abstraction of a window that Vulkan can present images to.',
   ['The Vulkan API is platform-agnostic, so it needs the WSI extension to talk to the window manager. `VkSurfaceKHR` is an abstraction of a window, usually created from a native handle (e.g. `HWND` on Windows). The GLFW library has `glfwCreateWindowSurface`, which does this for you on every platform.',
    'You create the window with the hint `GLFW_CLIENT_API = GLFW_NO_API`, so GLFW does not assume an OpenGL context. The surface should be created after the instance and **before** choosing the device, because presentation support can be a criterion for the queue family. You destroy it before the instance.'],
   ['The instance extensions needed for a surface are returned by `glfwGetRequiredInstanceExtensions`.',
    'Presentation is a separate queue capability, and not every queue family has it.',
    'For offscreen rendering you need neither of the two.'],
   code=['Creating and destroying the surface', 'A GLFW window without an OpenGL context'])
qen('surface', 'Why is the GLFW window created with GLFW_CLIENT_API set to GLFW_NO_API?',
    ['So GLFW does not create an OpenGL context, because we render with Vulkan', 'To disable showing the window', 'To force fullscreen mode', 'To enable validation layers'],
    'By default GLFW creates an OpenGL context. It is not needed for Vulkan, so we turn it off with the NO_API hint.')

en('swapchain', 'Swap chain (VkSwapchainKHR)', 'A queue of images: we draw to one while another is on screen, so only complete frames are shown.',
   ['A swap chain is a collection of render targets. Its job is to make sure that the image we are currently rendering to is different from the one currently on screen; this way only finished frames reach the display. Before every frame you ask the swap chain for an image (`vkAcquireNextImageKHR`), and after drawing you hand it back for display (`vkQueuePresentKHR`).',
    'When creating it you choose three things: the **surface format** (color depth), the **present mode** (conditions for swapping images) and the **image size** (extent). Plus the image count, their usage (`COLOR_ATTACHMENT`), the transform and window transparency. You read the window capabilities from `VkSurfaceCapabilitiesKHR`.',
    'The images (`VkImage`) are owned by the swap chain. You get them with `vkGetSwapchainImagesKHR`, and to draw on them you wrap them in views and framebuffers.'],
   ['Requires the device extension `VK_KHR_swapchain`.',
    'Image count: usually `minImageCount + 1` or 3 (triple buffering), clamped to `maxImageCount`.',
    'When the window is resized the swap chain has to be created anew.'],
   code=['Creating the swap chain'])
qen('swapchain', 'What is the main role of a swap chain?',
    ['It ensures the image we draw to differs from the one currently on screen', 'It compiles shaders', 'It stores vertex buffers', 'It connects the application to the Vulkan library'],
    'This way the screen always shows a complete frame, not one that is half drawn.')
qen('swapchain', 'How do you get an image to draw to in the current frame from the swap chain?',
    ['vkAcquireNextImageKHR', 'vkCreateImage', 'vkGetDeviceQueue', 'vkQueueSubmit'],
    'vkAcquireNextImageKHR returns the index of a free image and signals a semaphore when the image is ready to use.')

en('surface-format', 'Format and color space', 'Choosing the pixel format (e.g. `B8G8R8A8_SRGB`) and the color space of the swap chain images.',
   ['`VkSurfaceFormatKHR` has two fields: `format` (channels and type, e.g. `VK_FORMAT_B8G8R8A8_SRGB`: 8 bits per B, G, R, A channel) and `colorSpace` (whether the sRGB color space is supported). You get the list of supported pairs from `vkGetPhysicalDeviceSurfaceFormatsKHR`.',
    'Most often we look for `B8G8R8A8_SRGB` with `VK_COLOR_SPACE_SRGB_NONLINEAR_KHR`: sRGB gives more accurate, perception-matching colors. If there is no such pair, you usually just take the first one on the list.'],
   code=['Choosing a format (falling back to the first on the list)'])
qen('surface-format', 'What does VkSurfaceFormatKHR contain?',
    ['A pixel format and a color space', 'A present mode and a size', 'An image count and their usage', 'The name of the graphics card'],
    'The format field describes channels and type, and colorSpace checks whether the surface supports e.g. sRGB.')

en('present-mode', 'Present mode', 'Rules for when a finished image reaches the screen: tearing, vsync, triple buffering.',
   ['This is probably the most important swap chain setting, because it decides the conditions for swapping images. There are four modes:'],
   ['`VK_PRESENT_MODE_IMMEDIATE_KHR`: the image goes to the screen right away. Tearing is possible.',
    '`VK_PRESENT_MODE_FIFO_KHR`: a queue; the display takes an image from its front on refresh (vsync), and when the queue is full the program waits. It is the equivalent of vsync in games and the only mode **guaranteed** by the specification.',
    '`VK_PRESENT_MODE_FIFO_RELAXED_KHR`: like FIFO, but if the application is late the image goes to the screen immediately (tearing possible).',
    '`VK_PRESENT_MODE_MAILBOX_KHR`: a FIFO variant that, instead of blocking on a full queue, **replaces** the waiting images with newer ones. This is "triple buffering": low latency without tearing, but higher energy use (not for mobile devices).'],
   ['Choosing a mode: check the list from `vkGetPhysicalDeviceSurfacePresentModesKHR`, pick MAILBOX if available, otherwise FIFO.'],
   code=['Prefer MAILBOX, fall back to FIFO'])
qen('present-mode', 'Which present mode is always available?',
    ['VK_PRESENT_MODE_FIFO_KHR', 'VK_PRESENT_MODE_MAILBOX_KHR', 'VK_PRESENT_MODE_IMMEDIATE_KHR', 'VK_PRESENT_MODE_FIFO_RELAXED_KHR'],
    'Only FIFO (vsync) is guaranteed by the specification, which is why it is a safe fallback.')
qen('present-mode', 'How does MAILBOX differ from FIFO?',
    ['When the queue is full, it replaces waiting images with newer ones instead of blocking the program', 'It does not use semaphores', 'It always shows the image immediately, with tearing', 'It requires two graphics cards'],
    'MAILBOX gives low latency without tearing (triple buffering), at the cost of energy.')

en('swap-extent', 'Image size (extent)', 'The resolution of the swap chain images, usually equal to the window resolution in pixels.',
   ['The swap chain resolution almost always equals the window resolution in **pixels** (not in screen coordinates: on HiDPI displays these differ). The range of allowed sizes is in `VkSurfaceCapabilitiesKHR` (`minImageExtent`, `maxImageExtent`).',
    'If the system lets you pick any size, `currentExtent.width` holds the special value `UINT32_MAX`. Then you take the size from `glfwGetFramebufferSize` and clamp it to the range. Otherwise you just use `currentExtent`.'],
   notes=['The codotaku example assumes a fixed size (`GLFW_RESIZABLE` off) and takes `currentExtent`. With a variable size (e.g. Wayland) you have to handle the special value, as below.'],
   code=['Choosing the extent with the special value handled'])
qen('swap-extent', 'What does currentExtent.width == UINT32_MAX mean?',
    ['The system lets you choose the image size yourself', 'The window is minimized', 'Error: no surface', 'The swap chain is out of date'],
    'It is a special value: you may choose a size within min/maxImageExtent, usually based on glfwGetFramebufferSize.')

en('image-view', 'Image view (VkImageView)', 'A description of how to read an image: its type (2D…), format and which part (mipmaps, layers).',
   ['To use any `VkImage` (including a swap chain image) in a pipeline you need a `VkImageView`. The view "lays" an interpretation over the raw image: is it a 2D texture, 3D, a cube map, which channels it has (you can swizzle them through `components`), and which range of mipmaps and layers (`subresourceRange`) it covers.',
    'For the swap chain you create one view per image: color (`VK_IMAGE_ASPECT_COLOR_BIT`), 1 mip level, 1 layer. Unless you do stereoscopic 3D, you create only one layer. Views have to be destroyed before the swap chain.'],
   code=['A view for every swap chain image'])
qen('image-view', 'What is VkImageView for?',
    ['It describes how to interpret a VkImage and which part of it is used', 'It stores the image pixels', 'It manages VRAM', 'It synchronizes the GPU with the CPU'],
    'An image is raw data. The view defines type (2D…), format and the mip/layer range, and only views are used by framebuffers and descriptors.')

en('swapchain-recreation', 'Recreating the swap chain', 'What to do when the window is resized and the swap chain no longer matches the surface.',
   ['A swap chain can become incompatible with the surface, most often when the window is resized. Then `vkAcquireNextImageKHR` and `vkQueuePresentKHR` return `VK_ERROR_OUT_OF_DATE_KHR` (recreate immediately) or `VK_SUBOPTIMAL_KHR` (still works, but it is worth recreating).',
    'Recreation: wait until the GPU finishes its work (`vkDeviceWaitIdle`), destroy everything that depends on the swap chain (framebuffers, image views, the swap chain itself), then create them again with the new size. The render pass and pipeline usually stay, unless the format changed.',
    'Watch out for two cases: after `OUT_OF_DATE` from `vkAcquireNextImageKHR` you must not continue the frame, and the fence should be reset only when you are sure to submit work (otherwise a deadlock). Minimizing gives a 0×0 size: then we wait for events (`glfwWaitEvents`) until the window returns.'],
   ['Track the window size explicitly with `glfwSetFramebufferSizeCallback`; drivers do not always report `OUT_OF_DATE` on their own.',
    'When recreating you can pass the old swap chain in `oldSwapchain` to keep continuity.'],
   code=['Recreating the swap chain'])
qen('swapchain-recreation', 'What does vkAcquireNextImageKHR return when the swap chain is incompatible with the surface and cannot be used?',
    ['VK_ERROR_OUT_OF_DATE_KHR', 'VK_SUCCESS', 'VK_ERROR_DEVICE_LOST', 'VK_NOT_READY'],
    'After OUT_OF_DATE you must recreate the swap chain immediately. VK_SUBOPTIMAL_KHR means it still works but is worth recreating.')

en('gfx', 'Graphics pipeline', 'Configuring the graphics card for drawing: shaders, fixed state and a description of the render targets.',
   ['Drawing in Vulkan needs three things built up front: a **render pass** (which images and what to do with them), a **pipeline** (`VkPipeline`: shaders + GPU state) and **framebuffers** (concrete images). Drawing is then just pointing at these objects in a command buffer.'],
   figures=['Graphics pipeline stages: green are fixed-function, orange are programmable (shaders).'])

en('graphics-pipeline', 'Pipeline (VkPipeline)', 'An immutable object combining shaders, fixed-function state, the resource layout and a render pass.',
   ['The graphics pipeline is a sequence of operations that turns vertices and textures into pixels in the render targets: the **input assembler** (builds triangles from vertices), the **vertex shader**, optional tessellation and geometry shaders, **rasterization** (turning triangles into fragments), the **fragment shader**, and finally **color blending** into the framebuffer.',
    'Some stages are programmable (shaders), the rest are configurable fixed functions. In Vulkan you set almost all state up front in `VkGraphicsPipelineCreateInfo` and the pipeline cannot be modified afterwards. A different shader or vertex layout means a new object. So you create many pipelines right away for the different combinations.',
    'The pipeline also refers to a render pass (`renderPass`, subpass index) and to the resource layout (`VkPipelineLayout`). Creation is expensive, so it is done at startup, and the loop only switches between pipelines (`vkCmdBindPipeline`).'],
   ['Large state changes are explicit and cheap at runtime. This makes performance predictable.',
    'Only a small part of the state can be changed dynamically (e.g. the viewport).',
    'Everything has to be described explicitly: there is no default color blend state.'],
   figures=['The full Vulkan pipeline diagram (with optional stages): fixed functions, shaders and resources.'],
   code=['Creating the pipeline (the whole configuration in one structure)'])
qen('graphics-pipeline', 'What happens when you want to use a different fragment shader in the same pipeline object?',
    ['You have to create a new pipeline, because pipeline state is immutable', 'You call vkCmdSetShader', 'You swap the shader module in the running pipeline', 'You restart the instance'],
    'A pipeline is immutable; different combinations of shaders and state need separate objects, created up front.')
qen('graphics-pipeline', 'Which graphics pipeline stages are programmable (shaders)?',
    ['The vertex shader and fragment shader', 'Rasterization and color blending', 'The input assembler and viewport', 'Depth testing and culling'],
    'Shaders are programmable. Rasterization, blending, the input assembler and the viewport are fixed functions you configure.')

en('shader-modules', 'Shader modules (SPIR-V)', 'Shaders as SPIR-V bytecode wrapped in a `VkShaderModule`.',
   ['Shader code in Vulkan is not plain text. You write GLSL (or HLSL), compile it to SPIR-V bytecode (`glslc shader.vert -o vert.spv`), and then load the `uint32_t` array into a `VkShaderModule`. A module is only a wrapper: it goes into the pipeline together with the entry function name (`pName`, usually `"main"`) in `VkPipelineShaderStageCreateInfo`, which also says which stage the shader runs at.',
    'The vertex shader receives a single vertex and returns a position in clip space (`gl_Position`) plus data for the fragment shader (e.g. a color). The fragment shader receives interpolated data for every fragment and writes the output color. Values are passed through variables with `layout(location = N)`.',
    'Modules are only needed until the pipeline is created. After that you can destroy them (`vkDestroyShaderModule`).'],
   ['In a simple triangle the coordinates can be hard-coded in the vertex shader and read by `gl_VertexIndex`.',
    'Normalized coordinates in Vulkan: x and y from −1 to 1, and the Y axis points **down**.'],
   figures=['Framebuffer coordinates versus normalized device coordinates (NDC).', 'Result: a triangle with interpolated vertex colors.'],
   code=['Vertex shader (GLSL) with a hard-coded triangle', 'Fragment shader (GLSL)', 'A module from ready SPIR-V and a pipeline stage'])
qen('shader-modules', 'In what form do you pass shader code to vkCreateShaderModule?',
    ['SPIR-V bytecode as an array of 32-bit words', 'A GLSL text file', 'A .dll object', 'An HLSL string'],
    'Vulkan accepts only SPIR-V. You compile GLSL beforehand, and codeSize is given in bytes.')

en('fixed-functions', 'Fixed functions', 'Configurable, immutable pipeline stages: input, viewport, rasterizer, blending.',
   ['In older APIs much of the state had sensible defaults. In Vulkan you describe everything explicitly, struct by struct, in `VkGraphicsPipelineCreateInfo`:'],
   ['**Vertex input** (`VkPipelineVertexInputStateCreateInfo`): how vertices are laid out in memory. For a triangle hard-coded in the shader: empty.',
    '**Input assembly**: which shape we build from vertices (`VK_PRIMITIVE_TOPOLOGY_TRIANGLE_LIST`, `LINE_LIST`, `POINT_LIST`…) and whether to enable primitive restart.',
    '**Viewport and scissor**, plus the **rasterizer**, **multisampling** and **color blending**.',
    '**Depth and stencil test** (`VkPipelineDepthStencilStateCreateInfo`) is enabled when you use a depth buffer.',
    '**Dynamic state**: selected elements that can be changed without recreating the pipeline.',
    '**Pipeline layout** (`VkPipelineLayout`): which resources (uniforms, push constants) the shaders use.'],
   figures=['A triangle drawn by a pipeline with a shader that returns a constant color.'],
   code=['Input assembly: a triangle list'])
qen('fixed-functions', 'What role does input assembly play?',
    ['It builds primitives from vertices, e.g. triangles from a list', 'It runs the fragment shader', 'It clips the image to the window', 'It blends colors from the framebuffer'],
    'You choose a topology (e.g. TRIANGLE_LIST: every three vertices make one triangle), and the assembler builds primitives from them.')

en('viewport-scissor', 'Viewport and scissor', 'The viewport scales the image to the framebuffer, and the scissor cuts out the area that is actually drawn.',
   ['The **viewport** describes the transformation from normalized space to the framebuffer. It usually goes from (0, 0) to (width, height) and has depth from 0.0 to 1.0. The swap chain size may differ from the window size, so use the swap chain dimensions, not the window\'s.',
    'The **scissor** is a rectangle outside which pixels are discarded by the rasterizer. The viewport stretches the image, and the scissor crops it. The scissor usually covers the whole framebuffer so nothing is cut off.',
    'You can define them statically in the pipeline or set them dynamically while recording commands (`vkCmdSetViewport`, `vkCmdSetScissor`), which is usually more convenient.'],
   figures=['The viewport stretches the image, the scissor only crops it: same dimensions, different effect.'],
   code=['Viewport and scissor covering the whole swap chain'])
qen('viewport-scissor', 'What is the difference between the viewport and the scissor?',
    ['The viewport scales the image, the scissor discards pixels outside a rectangle', 'The viewport crops and the scissor scales', 'They are the same thing', 'The viewport only concerns depth'],
    'The viewport stretches the rendered image over an area, and the scissor acts as a mask: only pixels inside it are written.')

en('rasterizer', 'Rasterizer', 'Turns triangles into fragments and decides on fill, culling and face direction.',
   ['The rasterizer takes geometry from the vertex shader and turns it into **fragments** (candidate pixels). It discards fragments outside the depth range, and its settings control, among other things: the fill mode (`polygonMode`: FILL, LINE for wireframe, POINT), line width (`lineWidth`), back-face culling (`cullMode`) and which direction counts as the front (`frontFace`: clockwise or counter-clockwise).',
    'The LINE mode and a line width above 1.0 require enabling the relevant device features (`fillModeNonSolid`, `wideLines`). In Vulkan the Y axis is flipped relative to OpenGL, so projection matrices have to account for it (and the front face direction).'],
   code=['Rasterizer state (culling back faces)'])
qen('rasterizer', 'What does cullMode = VK_CULL_MODE_BACK_BIT do?',
    ['It discards triangles facing away from the camera', 'It disables depth testing', 'It draws only edges', 'It disables color blending'],
    'Back-face culling skips faces whose vertex order says they point away, so you do not waste time on invisible triangles.')

en('color-blending', 'Color blending', 'How the color from the fragment shader combines with the color already stored in the framebuffer.',
   ['When the fragment shader returns a color, it has to be combined with what is already in the buffer. There are two methods: mixing values (e.g. alpha blending) or combining with bitwise operations. The configuration has two parts: a `VkPipelineColorBlendAttachmentState` for each attachment and a global `VkPipelineColorBlendStateCreateInfo`.',
    'The simplest setup: only `colorWriteMask` (which R, G, B, A channels we write) with no blending. Classic alpha blending is `srcColorBlendFactor = SRC_ALPHA`, `dstColorBlendFactor = ONE_MINUS_SRC_ALPHA`, operation ADD.'],
   code=['An alpha blending example (adapted from the tutorial)'])
qen('color-blending', 'Which setting gives classic alpha blending?',
    ['src = SRC_ALPHA, dst = ONE_MINUS_SRC_ALPHA, op = ADD', 'src = ONE, dst = ONE, op = MAX', 'src = ZERO, dst = ZERO', 'blendEnable = VK_FALSE'],
    'Result = alpha·new_color + (1−alpha)·old_color. It is the most common configuration for transparency.')

en('dynamic-state', 'Dynamic state', 'A small part of the state that may be changed without recreating the pipeline.',
   ['Although the pipeline is immutable, selected elements can be declared dynamic in `VkPipelineDynamicStateCreateInfo`: viewport, scissor, line width, blend constants and a few others. Then in the pipeline you give only their count, and set the values each time in the command buffer (`vkCmdSetViewport`, `vkCmdSetScissor`…).',
    'It is a compromise: lots of flexibility, little cost. When the window is resized you do not need to recreate the pipeline, because the viewport and scissor are set while recording.'],
   code=['A dynamic viewport and scissor'])
qen('dynamic-state', 'Why declare the viewport as dynamic state?',
    ['To change it in the command buffer without creating a new pipeline', 'To speed up shader compilation', 'Because a viewport is not allowed as static state', 'To disable the scissor'],
    'Dynamic state is set in the command buffer, which simplifies handling window resizes.')

en('pipeline-layout', 'Pipeline layout (VkPipelineLayout)', 'A declaration of the resources (uniforms, textures, push constants) the shaders can access.',
   ['Shaders can use resources other than vertices: uniforms (e.g. transformation matrices), textures and constants passed through *push constants*. Their layout is described by a `VkPipelineLayout`, created from a list of `VkDescriptorSetLayout` and push constant ranges. Even when the pipeline uses nothing, the layout object is required. Then it is empty, as in the first triangle.',
    'The layout has to be given both when creating the pipeline and when binding descriptor sets (`vkCmdBindDescriptorSets`), so it usually lives as long as the pipeline. You destroy it after the pipeline.'],
   code=['An empty pipeline layout (a triangle without resources)', 'A layout with a descriptor set (adapted from the tutorial)'])
qen('pipeline-layout', 'Is a VkPipelineLayout needed when the shaders use no resources?',
    ['Yes, but it can be empty', 'No, you can pass NULL', 'Only for compute shaders', 'Only with multisampling enabled'],
    'The layout is required when creating a pipeline. With no resources there are simply no descriptor sets or push constants.')

en('render-pass', 'Render pass', 'Describes which images (attachments) are used in rendering and how to treat their contents.',
   ['A render pass tells the driver which attachments drawing will use: how many there are, their format and sample count (`VkAttachmentDescription`), what to do with the contents at the start (`loadOp`: CLEAR, LOAD, DONT_CARE) and at the end (`storeOp`: STORE, DONT_CARE), and what layout (`layout`) the image should be in before and after the pass.',
    '**Subpasses** are consecutive rendering phases that read the results of earlier ones (e.g. post-processing); each refers to attachments through `VkAttachmentReference`. A simple triangle has one subpass and one color attachment with the `PRESENT_SRC_KHR` layout at the end, because the image is to be displayed.',
    'A render pass describes only the *type* of images. Concrete images are bound by the framebuffer. The graphics pipeline is also tied to a specific render pass.'],
   ['`initialLayout = UNDEFINED` lets you throw away old contents (with `loadOp = CLEAR` that is enough).',
    '`finalLayout = PRESENT_SRC_KHR`: ready for presentation.',
    'Newer Vulkan versions offer an alternative: **dynamic rendering** (no render passes or framebuffers).'],
   ['The codotaku code in the repository lacks `.dependencyCount = 1` next to `.pDependencies`, so the dependency is ignored. Below is the corrected version.'],
   code=['A render pass with one color attachment (corrected)'])
qen('render-pass', 'What does loadOp = VK_ATTACHMENT_LOAD_OP_CLEAR do?',
    ['It clears the attachment to the clear value at the start of the render pass', 'It loads an image from a file', 'It keeps the old contents', 'It deletes the object afterwards'],
    'CLEAR sets the attachment to a given value (e.g. the background color), LOAD keeps the old contents, and DONT_CARE leaves them undefined.')
qen('render-pass', 'Which finalLayout does a swap chain image have after the render pass if we want to show it on screen?',
    ['VK_IMAGE_LAYOUT_PRESENT_SRC_KHR', 'VK_IMAGE_LAYOUT_UNDEFINED', 'VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL', 'VK_IMAGE_LAYOUT_COLOR_ATTACHMENT_OPTIMAL'],
    'PRESENT_SRC_KHR is the layout required for presentation, so the render pass moves the image into it after drawing.')

en('subpass-dependency', 'Subpass dependencies', 'Synchronizing image layout transitions: who waits for whom and which operations are visible.',
   ['Image layout transitions between subpasses are handled automatically, but they have to know *when* to happen. That is what `VkSubpassDependency` does: you name the source and destination subpass (`VK_SUBPASS_EXTERNAL` stands for operations before/after the render pass) and the pipeline stages and access types to synchronize.',
    'In a simple triangle the render pass would automatically transition the layout at the start, before the image is ready (the `imageAvailable` semaphore waits only at the color output stage). So the dependency waits for `COLOR_ATTACHMENT_OUTPUT` in both places, and allows write access only after that stage.'],
   code=['An external → subpass 0 dependency'])
qen('subpass-dependency', 'What does VK_SUBPASS_EXTERNAL mean in VkSubpassDependency?',
    ['Operations outside the render pass (before or after it)', 'The last subpass', 'A subpass on a second card', 'A compute subpass'],
    'EXTERNAL means all work outside the render pass. Used as src it means "what came earlier", as dst "what comes next".')

en('framebuffer', 'Framebuffer', 'Binds concrete image views to the "slots" (attachments) declared in the render pass.',
   ['A `VkFramebuffer` refers to `VkImageView`s that play the role of attachments (color, depth, stencil) in a given render pass. The framebuffer size has to match the images, `layers` is usually 1, and the render pass must be compatible with it (the same number and types of attachments).',
    'Swap chain images differ from frame to frame, so you create one framebuffer per image. When drawing you choose the one whose index `vkAcquireNextImageKHR` returned. When the swap chain changes the framebuffers have to be recreated.'],
   code=['A framebuffer for every swap chain image'])
qen('framebuffer', 'How many framebuffers do you create for a swap chain with three images?',
    ['Three: one per image', 'One shared', 'Six', 'Zero: the swap chain does not need them'],
    'A framebuffer refers to the view of a specific image, so you need one for each swap chain image.')
