from vk import en, qen

en('memory', 'Buffers and memory', 'Vertex data, indices and uniforms have to be placed in GPU memory by you.',
   ['So far the vertices were hard-coded in the shader. In a real program you keep data in buffers in GPU memory and describe their layout to the pipeline. Vulkan does not manage memory for you: you create a buffer object, allocate memory for it **separately** and bind the two.'])

en('vertex-input', 'Vertex input description', 'Tells the pipeline how vertex data is laid out in the buffer: stride, offsets and attribute formats.',
   ['Instead of hard-coding coordinates in the shader, you pass them from memory. Two descriptions are needed: the **binding** (`VkVertexInputBindingDescription`: binding number, the step between vertices `stride` and the `inputRate` mode: per vertex or per instance) and the **attributes** (`VkVertexInputAttributeDescription`: `location` in the shader, `format` and `offset` in the struct).',
    'Attribute formats look like color formats: `float` is `R32_SFLOAT`, `vec2` is `R32G32_SFLOAT`, `vec3` is `R32G32B32_SFLOAT`. In C, `offsetof` gives the right field offset. The descriptions go into `VkPipelineVertexInputStateCreateInfo`, and in the vertex shader they correspond to `layout(location = N) in` variables.'],
   code=['The vertex struct and its description'])
qen('vertex-input', 'Which format corresponds to a vec3 attribute made of three floats?',
    ['VK_FORMAT_R32G32B32_SFLOAT', 'VK_FORMAT_R32_SFLOAT', 'VK_FORMAT_R8G8B8_UNORM', 'VK_FORMAT_R32G32_SFLOAT'],
    'Attribute formats are named like color formats: three 32-bit floats are R32G32B32_SFLOAT.')

en('buffer', 'Buffer (VkBuffer)', 'An object describing a region of data: size and purpose, but without memory.',
   ['You create a buffer with `vkCreateBuffer` and a `VkBufferCreateInfo`: `size`, `usage` (what it is for: `VERTEX_BUFFER`, `INDEX_BUFFER`, `UNIFORM_BUFFER`, `TRANSFER_SRC/DST`…) and `sharingMode` (usually EXCLUSIVE: owned by one queue family).',
    'Creating it does **not** allocate memory. You ask for the requirements (`vkGetBufferMemoryRequirements`: size, alignment, allowed memory types), allocate memory and bind it to the buffer. Everything below is the steps of one procedure, often wrapped in a function.'],
   code=['Helper: buffer + memory'])
qen('buffer', 'What does vkCreateBuffer alone do?',
    ['It creates the buffer object but does not give it memory', 'It allocates VRAM', 'It copies data from the CPU', 'It also creates a buffer view'],
    'Memory has to be allocated separately (vkAllocateMemory) and bound to the buffer (vkBindBufferMemory).')

en('memory-allocation', 'Memory allocation', 'Choosing a memory type (host-visible, device-local), allocating, binding and mapping.',
   ['Graphics cards offer different **memory types** with different properties. From `VkMemoryRequirements` you take a mask of allowed types, and from `vkGetPhysicalDeviceMemoryProperties` the list of types, and you pick one that has the flags you need: `HOST_VISIBLE` (the CPU can map and write it), `HOST_COHERENT` (writes are visible to the GPU without manual flushing), `DEVICE_LOCAL` (fastest for the GPU).',
    'You write data from the CPU with `vkMapMemory` → `memcpy` → `vkUnmapMemory`. You free the memory with `vkFreeMemory` after destroying the buffer.',
    'The number of individual allocations is limited (`maxMemoryAllocationCount`, often around 4096), so real programs allocate large blocks and divide them between resources. You can do that by hand with `offset`, or use the Vulkan Memory Allocator (VMA) library.'],
   code=['Choosing a memory type and writing data'])
qen('memory-allocation', 'Which memory do you pick so the CPU can map it and write data?',
    ['HOST_VISIBLE (usually with HOST_COHERENT)', 'DEVICE_LOCAL', 'LAZILY_ALLOCATED', 'PROTECTED'],
    'HOST_VISIBLE lets you map the memory. HOST_COHERENT additionally guarantees that writes are visible to the GPU without manual flushing.')
qen('memory-allocation', 'Why is a separate vkAllocateMemory for every buffer not worth it in a large program?',
    ['The number of allocations is limited, so it is better to allocate large blocks', 'Because vkAllocateMemory is forbidden', 'Because buffers need no memory', 'Because memory frees itself'],
    'The maxMemoryAllocationCount limit can be low. Hence dividing large blocks or using the VMA library.')

en('staging-buffer', 'Staging buffer', 'A temporary CPU-visible buffer you copy from into fast GPU memory.',
   ['`HOST_VISIBLE` memory is convenient but not necessarily the fastest for the card. The best for the GPU is `DEVICE_LOCAL`, which usually cannot be mapped. The solution: a **staging buffer**. You write data into a temporary `HOST_VISIBLE` buffer (`TRANSFER_SRC`), then copy it with `vkCmdCopyBuffer` to the target `DEVICE_LOCAL` buffer (`TRANSFER_DST`).',
    'Copying is a transfer operation that you do through a command buffer. Usually a one-time one (`ONE_TIME_SUBMIT`), which you submit and wait for. Transfer-only queue families can copy in parallel with graphics.'],
   code=['Vertices through a staging buffer'])
qen('staging-buffer', 'Why use a staging buffer?',
    ['To write data from the CPU and then copy it to faster DEVICE_LOCAL memory', 'To speed up shader compilation', 'To bypass synchronization', 'To reduce texture size'],
    'DEVICE_LOCAL memory is fastest for the GPU but usually cannot be mapped. So data goes first into a HOST_VISIBLE buffer.')

en('index-buffer', 'Index buffer', 'Lets you reuse vertices, so you do not have to duplicate them.',
   ['A rectangle is two triangles, i.e. 6 vertices, 2 of which repeat. Instead of duplicating them, you keep 4 vertices in the vertex buffer and in an **index buffer** list which of them form successive triangles. For 3D models with hundreds of thousands of triangles the saving is huge.',
    'You create it like a vertex buffer (through staging) with `VK_BUFFER_USAGE_INDEX_BUFFER_BIT`. The index type: `uint16_t` (`VK_INDEX_TYPE_UINT16`, up to 65,535 vertices) or `uint32_t`. You draw with `vkCmdDrawIndexed` instead of `vkCmdDraw`.'],
   figures=['Without indices the rectangle has 6 vertices (with duplicates). With indices 4 are enough.', 'Result: a rectangle drawn with indices.'],
   code=['Drawing with indices'])
qen('index-buffer', 'How many vertices and indices do you need to draw a rectangle using an index buffer?',
    ['4 vertices and 6 indices', '6 vertices and 4 indices', '4 vertices and 4 indices', '3 vertices and 6 indices'],
    'Two triangles are 6 indices, but the vertices on the diagonal are shared, so 4 are enough.')

en('descriptors', 'Descriptors and uniforms', 'How shaders get access to buffers and textures (resources other than vertices).',
   ['You need to pass shaders not only vertices but also transformation matrices, textures and parameters. This is done through **descriptors**: small objects that point to a resource. Three elements: the **layout** (which bindings), the **pool** (where you allocate from) and the **set** with concrete resources.'])

en('uniform-buffer', 'Uniform buffer', 'A buffer of constants for a whole draw call (e.g. model/view/projection matrices), changed every frame.',
   ['A typical example: the **model**, **view** and **projection** matrices in one struct (`UniformBufferObject`), which the vertex shader multiplies by the position. The data changes every frame, e.g. rotation, so copying it through a staging buffer would be inefficient. You use a `UNIFORM_BUFFER` in `HOST_VISIBLE` memory, which you **map once permanently** and overwrite every frame (persistent mapping).',
    'Since several frames are in flight, you need one uniform buffer per frame, otherwise the CPU would overwrite data the GPU is still reading.',
    '**Alignment.** The struct layout in C has to match GLSL: a scalar is 4 bytes, `vec2` 8, `vec3`/`vec4` 16, a nested struct and `mat4` aligned to 16. `mat4` matrices fit GLSL without extra effort, but a `vec3` after a scalar can break the layout, so mind the field order and add `alignas(16)` if needed.',
    'Mind the coordinate system: in Vulkan the image Y axis is flipped relative to OpenGL, and depth ranges from 0 to 1. In the projection matrix set `proj[1][1] *= -1`, and define cglm with `CGLM_FORCE_DEPTH_ZERO_TO_ONE`.'],
   code=['The uniform struct, shader and update'])
qen('uniform-buffer', 'Why does a uniform buffer usually have a separate copy for each frame in flight?',
    ['So the CPU does not overwrite data the GPU is currently reading', 'Because buffers are single-use', 'Because the GPU cannot read the same buffer twice', 'To save memory'],
    'While the GPU renders frame N, the CPU may already be updating data for N+1. A shared buffer would mean a race.')
qen('uniform-buffer', 'What do you do with the proj[1][1] element of the projection matrix when using a library made for OpenGL in Vulkan?',
    ['Multiply it by −1, because the image Y axis is flipped', 'Set it to 0', 'Nothing, it is the same as in OpenGL', 'Swap it with proj[0][0]'],
    'Vulkan has the Y axis flipped relative to OpenGL, so the sign of the Y scale has to be flipped (or the viewport flipped).')

en('descriptor-set-layout', 'Descriptor set layout', 'Declares which resources (binding, type, shader stages) will be in the set.',
   ['`VkDescriptorSetLayout` describes the types of resources that will be bound: for each **binding** you give a number (matching `layout(binding = N)` in the shader), a type (`UNIFORM_BUFFER`, `COMBINED_IMAGE_SAMPLER`, `STORAGE_BUFFER`…), the element count (an array) and the shader stages that use it (`stageFlags`).',
    'The layout goes into the `VkPipelineLayout`, so the pipeline "knows" what to expect. Later you allocate a set with that layout and fill it with actual resources.'],
   code=['A layout with one uniform buffer'])
qen('descriptor-set-layout', 'What links a binding in the layout to the shader?',
    ['The binding number matching layout(binding = N)', 'The variable name', 'The declaration order in the file', 'The buffer size'],
    'The binding in VkDescriptorSetLayoutBinding corresponds to the number in the uniform declaration in GLSL.')

en('descriptor-pool-sets', 'Descriptor pool and sets', 'Sets bind concrete resources to bindings. You allocate them from a pool and then bind them when drawing.',
   ['Descriptor sets (`VkDescriptorSet`) are not created directly but allocated from a **pool** (`VkDescriptorPool`), whose sizes you give up front (how many descriptors of each type and how many sets in total). You allocate a set according to a layout and then **fill** it with `vkUpdateDescriptorSets` (e.g. pointing to a specific buffer).',
    'When drawing you bind the set to the pipeline: `vkCmdBindDescriptorSets` (it needs the `VkPipelineLayout`). The pool is destroyed together with its sets, so you do not free them individually.'],
   code=['Pool, set and binding'])
qen('descriptor-pool-sets', 'How do you "fill" a descriptor set with a specific buffer?',
    ['With vkUpdateDescriptorSets and a VkWriteDescriptorSet', 'With vkBindBufferMemory', 'With vkCmdCopyBuffer', 'Allocating the set is enough'],
    'After allocation the set is empty. Only vkUpdateDescriptorSets binds an actual buffer or image to a binding.')

en('textures', 'Textures', 'Images sampled in shaders: creating the image, copying pixels and access through a sampler.',
   ['Adding a texture takes a few steps: load the pixels from a file into a staging buffer, create a `VkImage` in GPU memory, copy the data with the proper layout transitions, create a view and a sampler, and point the shaders to them with a descriptor.'],
   figures=['The example texture used in the tutorial.'])

en('image', 'Image (VkImage)', 'A two-dimensional (or 1D/3D) array of pixels with a format, layout and usage, with its own memory.',
   ['You create images much like buffers: `VkImageCreateInfo` (type, dimensions, format, mip level and layer count, `tiling`, `usage`, sample count) → memory requirements → allocation → binding. Important decisions: `format` (usually `VK_FORMAT_R8G8B8A8_SRGB`), `tiling` (**OPTIMAL**: pixels laid out best for the GPU but not readable directly from the CPU; LINEAR: readable by the CPU), `usage` (e.g. `TRANSFER_DST | SAMPLED` for a texture) and `initialLayout` (`UNDEFINED`).',
    'You load the pixels with e.g. the stb_image library (`stbi_load` forcing 4 RGBA channels), copy them to a staging buffer, and from there to the image. To sample in a shader you also need a `VkImageView` (and a sampler).'],
   code=['A texture: loading and creating the image'])
qen('image', 'Which tiling do you pick for a texture the GPU reads most efficiently?',
    ['VK_IMAGE_TILING_OPTIMAL', 'VK_IMAGE_TILING_LINEAR', 'VK_IMAGE_TILING_NONE', 'VK_IMAGE_TILING_HOST'],
    'OPTIMAL lays pixels out its own way for the GPU (with no direct CPU access). LINEAR is readable by the CPU but slower.')

en('buffer-to-image', 'Copying a buffer to an image', 'Pixel data flows from the staging buffer into the image, with layout transitions before and after.',
   ['The copy is described by a `VkBufferImageCopy`: the offset in the buffer, the row length and image height in the buffer (0 means "tightly packed"), the image region and the mip level. The command is `vkCmdCopyBufferToImage` and requires the image to be in the `TRANSFER_DST_OPTIMAL` layout.',
    'The sequence: `UNDEFINED → TRANSFER_DST_OPTIMAL` → copy → `TRANSFER_DST_OPTIMAL → SHADER_READ_ONLY_OPTIMAL`, so the shader can read from the image. All in a one-time command buffer.'],
   code=['Copying pixels into the image'])
qen('buffer-to-image', 'In which layout must the destination image be in vkCmdCopyBufferToImage?',
    ['VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL', 'VK_IMAGE_LAYOUT_UNDEFINED', 'VK_IMAGE_LAYOUT_PRESENT_SRC_KHR', 'VK_IMAGE_LAYOUT_SHADER_READ_ONLY_OPTIMAL'],
    'Before the copy the transition UNDEFINED→TRANSFER_DST_OPTIMAL, after it TRANSFER_DST_OPTIMAL→SHADER_READ_ONLY_OPTIMAL.')

en('sampler', 'Sampler', 'An object that defines how a shader reads a texture: filtering, repeating, anisotropy.',
   ['A shader usually does not read texture pixels directly but through a **sampler**, which handles filtering and transformations. You create it from a `VkSamplerCreateInfo`: the magnification and minification filters (`magFilter`/`minFilter`: NEAREST or LINEAR (bilinear)), the addressing mode outside the 0–1 range (`addressModeU/V/W`: REPEAT, MIRRORED_REPEAT, CLAMP_TO_EDGE, CLAMP_TO_BORDER) and **anisotropic filtering** (`anisotropyEnable`, `maxAnisotropy`), which improves a texture viewed at a steep angle.',
    'A sampler is not tied to a specific image, so one can be used for many textures. Anisotropy is a device feature that you have to **enable when creating the logical device** (`samplerAnisotropy`), otherwise validation reports an error.'],
   figures=['No filtering vs bilinear filtering.', 'No anisotropy vs 16× (a checkerboard from a distance).', 'Addressing modes: repeat, mirrored repeat, clamp to edge, clamp to border.'],
   code=['A sampler with anisotropic filtering'])
qen('sampler', 'What do you need to do to use anisotropic filtering?',
    ['Enable the samplerAnisotropy feature when creating the logical device', 'Change the present mode', 'Add a second queue', 'Disable mipmaps'],
    'Anisotropy is an optional device feature. Without enabling it, validation layers report an error when creating the sampler.')

en('combined-image-sampler', 'Combined image sampler', 'A descriptor combining an image view and a sampler, available in the shader as `sampler2D`.',
   ['You expose a texture to the fragment shader through a descriptor of type `VK_DESCRIPTOR_TYPE_COMBINED_IMAGE_SAMPLER`. You add a binding to the layout (`stageFlags = FRAGMENT`), increase the pool size and write a `VkDescriptorImageInfo` (sampler + view + the `SHADER_READ_ONLY_OPTIMAL` layout) to the set.',
    'To know *where* to read, vertices get **texture coordinates** (UV: (0,0) is the top-left corner, (1,1) the bottom-right), which the pipeline interpolates over fragments. The fragment shader calls `texture(texSampler, fragTexCoord)`.'],
   figures=['A rectangle with a texture (without multiplying by vertex colors).'],
   code=['A texture in the shader and descriptor'])
qen('combined-image-sampler', 'What descriptor type do you use to have a sampler2D in the fragment shader?',
    ['VK_DESCRIPTOR_TYPE_COMBINED_IMAGE_SAMPLER', 'VK_DESCRIPTOR_TYPE_UNIFORM_BUFFER', 'VK_DESCRIPTOR_TYPE_STORAGE_BUFFER', 'VK_DESCRIPTOR_TYPE_INPUT_ATTACHMENT'],
    'It combines an image view and a sampler in one descriptor, so in GLSL you read with the texture(sampler2D, uv) function.')
