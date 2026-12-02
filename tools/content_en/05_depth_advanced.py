from vk import en, qen

en('depth3d', 'Depth and 3D models', 'A truly three-dimensional scene: correct draw order and loaded models.',
   ['When the geometry has a third dimension, the order of drawing triangles stops being enough: nearer ones should occlude farther ones regardless of order. This is where the depth buffer comes in. Add to that loading ready-made models instead of hand-written vertices.'],
   figures=['Two rectangles at different depths: the classic depth buffer test.'])

en('depth-buffer', 'Depth buffer', 'An extra attachment that remembers the nearest depth for every pixel and discards fragments hidden behind it.',
   ['Without a depth buffer, triangles occlude each other in drawing order, so a farther one can cover a nearer one. The depth buffer stores a depth for every pixel (0.0 = near, 1.0 = far). A fragment that is farther than the stored value is discarded.',
    'In Vulkan it is a separate image (a `VkImage` with `DEPTH_STENCIL_ATTACHMENT`) in a depth format, e.g. `VK_FORMAT_D32_SFLOAT` (you must check support with `vkGetPhysicalDeviceFormatProperties`). One image is enough for all frames, because they are rendered one after another. The image needs a view with the `DEPTH` aspect.',
    'It requires changes in several places: the **render pass** gets a second attachment (depth, `storeOp = DONT_CARE`, `finalLayout = DEPTH_STENCIL_ATTACHMENT_OPTIMAL`) and `pDepthStencilAttachment` in the subpass; you extend the subpass dependency with the `EARLY_FRAGMENT_TESTS` stages. The **framebuffer** has two views (color + depth). The **pipeline** enables the depth test. The **clear values** now have two entries: color and depth = 1.0. The depth image has to be recreated when the window is resized.'],
   figures=['Result: the nearer rectangle occludes the farther one regardless of draw order.'],
   code=['Depth format, pipeline state and clear values'])
qen('depth-buffer', 'What value do you clear the depth buffer to at the start of a frame?',
    ['1.0 (farthest)', '0.0 (nearest)', '−1.0', 'The background color value'],
    'The depth range in Vulkan is 0.0 (near) to 1.0 (far). Clearing to 1.0 makes the first drawn fragment always pass the LESS test.')
qen('depth-buffer', 'How many depth images do you usually need with several images in the swap chain?',
    ['One, because rendering of one frame happens sequentially', 'As many as there are swap chain images', 'Two per frame', 'Zero: depth in the pipeline is enough'],
    'Only one frame is rendered at a time, so one depth image is enough (every framebuffer refers to it).')

en('model-loading', 'Loading models', 'Reading a mesh (vertices + indices) from an OBJ file and deduplicating vertices.',
   ['Real models are files (e.g. Wavefront **OBJ**) read by a library (in C e.g. tinyobj_loader_c; the C++ tutorial uses tinyobjloader). The result is arrays of positions, texture coordinates and faces, in which every face point refers to **separate** position and UV indices.',
    'Vulkan wants one index per vertex, so you have to "flatten" them: for every unique combination of (position, UV) you create one vertex and remember its index. Without **deduplication** the model has many times more vertices (about 1.5 million instead of about 265 thousand in the example). In C you need your own hash map for this.',
    'The model and texture from the example ("Viking room", author: nigelgoh, **CC BY 4.0**) require credit to the author. Two pitfalls: OBJ has the texture coordinate origin at the bottom-left, while Vulkan has it at the top-left (flip `v = 1 − v`), and models usually have more than 65,535 vertices, so the index buffer has to be `uint32_t` (`VK_INDEX_TYPE_UINT32`).'],
   figures=['The "Viking room" model with its texture loaded from an OBJ file. Model: "Viking room" by nigelgoh, CC BY 4.0 (source: Vulkan Tutorial).'],
   code=['Flattening OBJ indices with deduplication'])
qen('model-loading', 'Why deduplicate vertices when loading a model?',
    ['So a unique vertex is stored once and used by many triangles (through indices)', 'To speed up reading the file from disk', 'Because Vulkan does not accept repeated vertices', 'To reduce the texture resolution'],
    'This makes the vertex buffer many times smaller, and triangles refer to shared vertices through the index buffer.')

en('advanced', 'Advanced', 'Image quality (mipmaps, MSAA) and general-purpose computation (compute).',
   ['Once the basics work, it is worth adding mipmaps (for distant textures), multisampling (smooth edges) and compute shaders, i.e. using the GPU for computation, not just drawing.'])

en('mipmaps', 'Mipmaps', 'Successively smaller versions of a texture that remove artifacts when objects are far away.',
   ['When an object is far away, many texture pixels map to one screen pixel, which causes flicker and distortion. **Mipmaps** are a chain of downscaled copies of the image (each half the size), from which the sampler picks the right level. The number of levels is `floor(log2(max(width, height))) + 1`.',
    'The tutorial generates them at runtime: after copying level 0, a loop shrinks the image with `vkCmdBlitImage` (with a linear filter) and changes the layout for every level: the previous level `TRANSFER_DST → TRANSFER_SRC` (the blit source), and after the blit `→ SHADER_READ_ONLY`. The format must support linear blitting (`SAMPLED_IMAGE_FILTER_LINEAR_BIT`), otherwise the mipmaps have to be loaded from a file.',
    'In the image set `mipLevels` and add `TRANSFER_SRC` to `usage`, the view must have `levelCount = mipLevels`, and the sampler a `maxLod` (e.g. `VK_LOD_CLAMP_NONE`) and `mipmapMode = LINEAR`.'],
   figures=['A mipmap chain: each level has half the dimensions of the previous one.', 'Without mipmaps (left) and with mipmaps: smoother, less flicker. Model: "Viking room" by nigelgoh, CC BY 4.0.'],
   code=['Generating mipmaps with blits'])
qen('mipmaps', 'How many mip levels does a 1024×512 texture have?',
    ['11 (floor(log2(1024)) + 1)', '10', '9', '5'],
    'The number of levels is floor(log2(max(w, h))) + 1 = 10 + 1 = 11, down to a size of 1×1.')

en('multisampling', 'Multisampling (MSAA)', 'Smoothing edges with several samples per pixel, averaged afterwards (resolve).',
   ['Polygon edges have "stair steps", because a pixel is either entirely inside a triangle or outside it. MSAA takes several samples per pixel (e.g. 4× or 8×) and averages the result, so edges get intermediate colors. The rasterizer runs the fragment shader once per pixel, and only coverage is computed per sample, so it is cheaper than rendering at a higher resolution.',
    'It requires a **multisampled image** (with `samples > 1`, best with `TRANSIENT_ATTACHMENT | COLOR_ATTACHMENT`), depth with the same sample count and a **resolve attachment** (the swap chain image with `samples = 1`) into which the driver averages the result (`pResolveAttachments` in the subpass). The pipeline sets `rasterizationSamples` to the same value.',
    'You read the maximum sample count from `limits.framebufferColorSampleCounts & framebufferDepthSampleCounts`. Optionally you enable `sampleShading` (a device feature) to smooth the insides of textures too, at the cost of performance.'],
   figures=['Without MSAA: one sample per pixel, stair-stepped edges.', 'MSAA ×4: four samples per pixel, intermediate values on edges.', 'Without multisampling and with MSAA ×8. Model: "Viking room" by nigelgoh, CC BY 4.0.', 'Sample shading also improves the sharpness of interiors (a pattern of circles).'],
   code=['Sample count and attachments with resolve'])
qen('multisampling', 'What is the resolve attachment in MSAA for?',
    ['The driver averages samples from the multisampled image into it, producing an image with one sample per pixel', 'It stores depth', 'It is used for mipmaps', 'It contains shaders'],
    'A multisampled image cannot be presented directly. The driver averages it into an image with one sample, e.g. the swap chain image.')

en('compute-shader', 'Compute shader', 'GPU programs for general computation (e.g. a particle simulation), independent of the graphics pipeline.',
   ['A graphics card is a powerful parallel processor. A compute shader uses it for arbitrary computation, without drawing. The advantages: the computation does not load the CPU, the data stays in GPU memory (no need to transfer it), and Vulkan combines graphics and compute in one API.',
    'The compute pipeline is much simpler than the graphics one: a single stage (the compute shader) and no fixed functions. You create it with `vkCreateComputePipelines`. Data goes in and out through descriptors (uniforms, storage buffers, storage images). You launch it with `vkCmdDispatch` in a command buffer.'],
   figures=['The full Vulkan pipeline: compute is a separate path next to the graphics pipeline.', 'An example from the tutorial: a particle simulation computed in a compute shader.'],
   code=['A compute shader and compute pipeline'])
qen('compute-shader', 'Which stages does a compute pipeline have?',
    ['Only the compute shader stage, with no fixed functions', 'All stages like the graphics pipeline', 'Vertex and fragment shaders', 'Only rasterization'],
    'The compute pipeline is simple: one shader and the resource layout. There is no input assembler, rasterization or color blending.')

en('ssbo', 'Shader Storage Buffer (SSBO)', 'A large buffer the shader can read from and write to; the "working memory" of compute.',
   ['Unlike a uniform buffer, an SSBO can be **written** by the shader and can be much larger. In GLSL it is a `buffer` with arrays of unspecified length, in Vulkan `VK_BUFFER_USAGE_STORAGE_BUFFER_BIT` (often together with `VERTEX_BUFFER`, to draw the result) and a `VK_DESCRIPTOR_TYPE_STORAGE_BUFFER` descriptor.',
    'The particle example uses two SSBOs and **ping-pong**: in frame N we read from buffer A and write to B, in N+1 the other way around. The same buffer is then also drawn as vertex data. There are also **storage images** (`STORAGE_IMAGE`) for writing pixels.'],
   figures=['Ping-pong: reading and writing swap buffers between frames.'],
   code=['A storage buffer and its descriptor'])
qen('ssbo', 'How does an SSBO differ from a uniform buffer?',
    ['The shader can write to it, and its size can be much larger', 'It is read-only', 'It can be used only in the fragment shader', 'It needs no descriptor'],
    'A uniform buffer is read-only and small. An SSBO is writable, which makes it the working memory of compute.')

en('compute-dispatch', 'Dispatch and work groups', 'How work is divided into work groups and threads, and how to launch it with `vkCmdDispatch`.',
   ['The compute space is a three-dimensional grid of **work groups**, each with `local_size_x × y × z` invocations (threads) defined in the shader. `vkCmdDispatch(cmd, X, Y, Z)` launches X·Y·Z groups. Threads within a group can share memory and synchronize; between groups they cannot.',
    'In the shader you identify yourself through built-in variables, e.g. `gl_GlobalInvocationID`. For 8192 particles and `local_size_x = 256` you call `vkCmdDispatch(cmd, 8192 / 256, 1, 1)`. The group size is chosen to suit the hardware (often a multiple of 32 or 64).'],
   figures=['A dispatch is divided into work groups, and those into single invocations.'],
   code=['Launching compute in a command buffer'])
qen('compute-dispatch', 'For 8192 particles and local_size_x = 256, how many work groups do you launch in the X axis?',
    ['32', '256', '8192', '2'],
    '8192 / 256 = 32 groups, and each runs 256 invocations, so 8192 in total.')

en('compute-queue', 'Compute queues', 'Compute needs a queue family with the COMPUTE flag; usually the same family also handles graphics.',
   ['To run compute shaders you need a queue family with `VK_QUEUE_COMPUTE_BIT`. The specification guarantees that if a device has graphics, at least one family supports **both** graphics and compute. So it is enough to look for a family with both flags (`GRAPHICS | COMPUTE`), as in the example. Implementations may also offer separate, dedicated compute families, which give parallelism (async compute).'],
   code=['The family selection condition: graphics + compute'])
qen('compute-queue', 'How do you find a queue suitable for both drawing and compute in a simple program?',
    ['Look for a family with both flags: GRAPHICS and COMPUTE', 'You need a second graphics card', 'A family with only the TRANSFER flag is enough', 'Compute works only on the presentation queue'],
    'The specification guarantees a family with both flags exists, so in a simple program one queue handles graphics and compute.')

en('compute-sync', 'Graphics and compute synchronization', 'Drawing has to wait for the compute result, and compute for the data from the previous frame.',
   ['Compute and graphics can work on the same buffer, so synchronization is needed: compute in frame N must finish writing before graphics starts reading the result as vertex data, and the next compute must not overwrite a buffer that graphics is still reading.',
    'A practical scheme: a separate compute command buffer submitted **before** graphics, which signals a `computeFinished` semaphore. The graphics submit waits for this semaphore at the `VERTEX_INPUT` stage (the first graphics stage that uses the data) and for `imageAvailable` at the `COLOR_ATTACHMENT_OUTPUT` stage. The compute and graphics fences make sure the CPU does not overwrite resources in use.'],
   code=['Two submits: compute, then graphics'])
qen('compute-sync', 'At which graphics pipeline stage should you wait on the compute semaphore if the compute result is vertex data?',
    ['VK_PIPELINE_STAGE_VERTEX_INPUT_BIT', 'VK_PIPELINE_STAGE_COLOR_ATTACHMENT_OUTPUT_BIT', 'VK_PIPELINE_STAGE_BOTTOM_OF_PIPE_BIT', 'VK_PIPELINE_STAGE_TRANSFER_BIT'],
    'Vertex data is fetched at the VERTEX_INPUT stage, so that is where to wait for compute, and later stages can already start.')
