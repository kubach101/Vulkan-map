from vk import en, qen

en('commands', 'Commands', 'Vulkan does not execute draw calls immediately: you record them in a command buffer and submit it to a queue.',
   ['Operations such as drawing or copying memory are not executed directly by functions. First you **record** them into a `VkCommandBuffer`, which comes from a `VkCommandPool`, and only then **submit** it to a queue. This way the work can be prepared ahead of time and from many threads at once.'])

en('command-pool', 'Command pool (VkCommandPool)', 'A memory manager for command buffers, tied to one queue family.',
   ['Command buffers do not appear from nothing: you allocate them from a pool. A pool is tied to one queue family, and buffers from it can go only to queues of that family. Threads should have their own pools, because a pool is not thread-safe.',
    'Two important flags: `VK_COMMAND_POOL_CREATE_TRANSIENT_BIT` (buffers are short-lived, often rewritten) and `VK_COMMAND_POOL_CREATE_RESET_COMMAND_BUFFER_BIT` (lets you reset and re-record a single buffer, as in a frame loop).'],
   code=['A pool that allows resetting buffers'])
qen('command-pool', 'What is a command pool tied to?',
    ['One queue family', 'One window', 'One pipeline', 'One shader'],
    'A pool is created for a specific queue family, and you submit buffers from it to queues of that family.')

en('command-buffer', 'Command buffer (VkCommandBuffer)', 'A recorded sequence of GPU instructions that you submit to a queue.',
   ['You allocate a command buffer from a pool (`vkAllocateCommandBuffers`). A **PRIMARY** level can be submitted to a queue but cannot call other buffers, while a **SECONDARY** one is not submitted directly and is called from primary ones (to reuse shared commands).',
    'Buffers are freed together with the pool, so there is no separate destruction. If the pool has the `RESET_COMMAND_BUFFER` flag, recording can start over with `vkResetCommandBuffer`, which is usually done every frame.'],
   code=['Allocating one PRIMARY buffer'])
qen('command-buffer', 'How does a PRIMARY buffer differ from a SECONDARY one?',
    ['You submit PRIMARY to a queue; SECONDARY is called from primary buffers', 'PRIMARY runs on the CPU only', 'SECONDARY is always faster', 'There is no difference'],
    'Secondary buffers are not submitted to a queue by themselves but called from primary ones (vkCmdExecuteCommands).')

en('recording', 'Recording draw commands', 'A sequence of `vkCmd…` calls between `vkBeginCommandBuffer` and `vkEndCommandBuffer`.',
   ['You start recording with `vkBeginCommandBuffer` and end it with `vkEndCommandBuffer`. In between, the `vkCmd…` functions only write down instructions, they do not execute them. For a triangle: begin the render pass (pointing to the framebuffer for the acquired image and the clear color), bind the graphics pipeline, draw 3 vertices, end the render pass.',
    '`vkCmdDraw(cmd, vertexCount, instanceCount, firstVertex, firstInstance)`: you draw the triangle as 3 vertices in 1 instance. Later come `vkCmdBindVertexBuffers`, `vkCmdBindIndexBuffer` (`vkCmdDrawIndexed`) and `vkCmdBindDescriptorSets`.'],
   ['Order: begin → begin render pass → bind pipeline → (bind buffers/descriptors) → draw → end render pass → end.',
    'You pick the framebuffer by the image index from the swap chain.',
    '`vkCmd…` calls do not return a `VkResult`; an error only shows up at `vkEndCommandBuffer`.'],
   code=['Recording a frame: clear + triangle'])
qen('recording', 'What does vkCmdDraw do when called between vkBeginCommandBuffer and vkEndCommandBuffer?',
    ['It records a draw instruction into the buffer without executing it', 'It immediately draws on the screen', 'It creates a pipeline', 'It submits the buffer to the queue'],
    'The vkCmd… functions only record instructions. Execution happens after vkQueueSubmit.')

en('frame', 'Drawing a frame', 'The main loop: acquire an image, submit the recorded commands, show the result.',
   ['Every frame is three steps: **acquire** (ask the swap chain for a free image), **submit** (send the command buffer that draws to that image) and **present** (hand the finished image over for display). All the calls are asynchronous, so synchronization enforces the order.'],
   figures=['Result: the first triangle with colors interpolated from the vertices.'],
   code=['The main frame loop'])

en('acquire-image', 'Acquiring an image (acquire)', 'A request for the index of a free image from the swap chain.',
   ['`vkAcquireNextImageKHR(device, swapchain, timeout, semaphore, fence, &index)` returns the index of the image we may draw to. The function usually returns right away, but the image may still be read by the display. That is why it signals the given semaphore when the image is really ready. Later stages (submit) should wait on this semaphore.',
    '`timeout` is in nanoseconds; `UINT64_MAX` disables the time limit. The codes `VK_ERROR_OUT_OF_DATE_KHR` and `VK_SUBOPTIMAL_KHR` mean trouble with the window size.'],
   code=['vkAcquireNextImageKHR'])
qen('acquire-image', 'What does vkAcquireNextImageKHR return?',
    ['The index of the swap chain image we may draw to', 'A command buffer handle', 'The window size', 'A shader error code'],
    'The index points to the image (and framebuffer), and the semaphore given in the call signals when the image is really free.')

en('queue-submit', 'Submitting to the queue (submit)', 'Handing recorded commands over for execution with the given semaphore and fence dependencies.',
   ['`vkQueueSubmit` sends command buffers to a queue. In `VkSubmitInfo` you say which semaphores to wait on before starting (`pWaitSemaphores`) and at which pipeline stage (`pWaitDstStageMask`), which buffers to execute (`pCommandBuffers`) and which semaphores to signal when done (`pSignalSemaphores`). An optional fence tells the CPU that the work has finished.',
    'A typical setup: wait on the "image available" semaphore at the `COLOR_ATTACHMENT_OUTPUT` stage (the vertex shader may start earlier) and signal the "rendering finished" semaphore.'],
   code=['Submit: waits for the image, signals the end of rendering'])
qen('queue-submit', 'What is pWaitDstStageMask in VkSubmitInfo for?',
    ['It indicates the pipeline stage at which execution must wait for the semaphore', 'It sets the color channel mask', 'It selects the queue', 'It defines the number of threads'],
    'This lets e.g. the stages before color writes start before the image is ready.')

en('present', 'Presentation (present)', 'Returning the finished image to the swap chain so it reaches the screen.',
   ['`vkQueuePresentKHR` hands the image over for display according to the present mode. In `VkPresentInfoKHR` you give the swap chain, the image index and the semaphores to wait on (here: rendering finished), so an unfinished frame is not shown.',
    'The function may return `VK_ERROR_OUT_OF_DATE_KHR` or `VK_SUBOPTIMAL_KHR`: a signal to recreate the swap chain.'],
   code=['Present (and waiting for the fence: one frame in flight)'])
qen('present', 'What should vkQueuePresentKHR wait for?',
    ['The semaphore signaled after rendering finishes', 'The end of shader compilation', 'The window closing', 'A VRAM refresh'],
    'The renderFinished semaphore guarantees the image is ready before it is handed over for display.')

en('frames-in-flight', 'Frames in flight', 'Several frames prepared at once, so the CPU does not idle waiting for the GPU.',
   ['In the simplest version the CPU waits for the GPU after every frame, which wastes time for both. The solution: **several frames in flight** (e.g. 2): each has its own command buffer, semaphores and fence. While the GPU computes frame N, the CPU can already record frame N+1. Resources the frames modify (e.g. uniform buffers) must be duplicated too. Usually `MAX_FRAMES_IN_FLIGHT = 2`.',
    'At the start of a frame you wait for that frame\'s fence (`vkWaitForFences`), then reset it (only when you are sure to submit work!). You create the fence already **signaled** (`VK_FENCE_CREATE_SIGNALED_BIT`), because otherwise the first frame would hang forever.'],
   notes=['The codotaku example has **one** frame in flight: after every present it waits for the fence and resets it. That is simple and correct, but the CPU and GPU do not work in parallel.',
    'Newer validation layers also suggest keeping the "render finished" semaphores separately **per swap chain image** (indexed by the image index), not per frame in flight. A semaphore passed to present can stay busy longer than the frame\'s fence.'],
   code=['Two frames in flight'])
qen('frames-in-flight', 'Why is a fence created with the VK_FENCE_CREATE_SIGNALED_BIT flag?',
    ['So the first vkWaitForFences does not hang the program in the first frame', 'So the fence works faster', 'So the GPU cannot reset it', 'It is a swap chain requirement'],
    'At the start of a frame you wait on the fence from the previous use. In the first frame nothing has signaled it yet, so it must start signaled.')
qen('frames-in-flight', 'What is the point of having more than one frame in flight?',
    ['The CPU can prepare the next frame while the GPU renders the previous one', 'The GPU renders twice as fast', 'It reduces memory use', 'It lets you skip semaphores'],
    'It lets CPU and GPU work overlap. Resources modified every frame then have to be duplicated.')

en('sync', 'Synchronization', 'Tools that enforce the order of asynchronous operations on the GPU and between GPU and CPU.',
   ['Most Vulkan calls are asynchronous: a function returns before the GPU finishes its work, and commands may execute in a different order than submitted. So you must set dependencies explicitly. The options: **semaphores** (queue ↔ queue), **fences** (GPU → CPU) and **barriers** (inside a command buffer).'],
   ['**Semaphore**: orders operations between queues or within one queue; the CPU does not see it.',
    '**Fence**: tells the CPU that the GPU has finished its work (`vkWaitForFences`).',
    '**Barrier**: ordering and image layout transitions inside commands.'])

en('semaphore', 'Semaphore (VkSemaphore)', 'Orders GPU operations: one signals, another waits. The CPU is not involved.',
   ['Semaphores order operations in queues. An example from a frame: drawing has to wait until the swap chain image is free (signaled by `vkAcquireNextImageKHR`), and presentation has to wait until drawing finishes (signaled by the submit). It follows that you need two semaphores: `imageAvailable` and `renderFinished`.',
    'It is a "wait until" dependency: the signal is consumed after waiting. Semaphores do not block the CPU: the thread moves on, and the GPU schedules the work. To block the CPU use a fence.'],
   code=['Two semaphores and a fence'])
qen('semaphore', 'How does a semaphore differ from a fence?',
    ['A semaphore orders GPU work, a fence tells the CPU it finished', 'A semaphore blocks the CPU thread', 'A fence works only between queues', 'There is no difference'],
    'Semaphores are for GPU↔GPU dependencies (queue to queue). To make the CPU wait for the GPU you use fences.')

en('fence', 'Fence (VkFence)', 'A signal for the CPU that the GPU has finished the submitted work.',
   ['A fence lets the CPU wait for the GPU: you pass it to `vkQueueSubmit`, and then `vkWaitForFences` blocks the thread until the work is done. After use you have to reset it manually (`vkResetFences`).',
    'A typical reason: you must not overwrite a command buffer or resources that the GPU is still reading. Without a fence you do not know when it is safe. Waiting can be deferred to the start of the next frame to overlap CPU and GPU work as much as possible.'],
   code=['Waiting for the fence and resetting it (from vkQueuePresent)', 'Creation (here without the SIGNALED flag)'])
qen('fence', 'When does a fence become "signaled"?',
    ['When the GPU finishes the work from the vkQueueSubmit it was given to', 'When the CPU calls vkWaitForFences', 'Right after vkCreateFence', 'When present is called'],
    'You give the fence to vkQueueSubmit, and the GPU signals it after all commands from that submit have finished.')

en('pipeline-barrier', 'Barriers and layout transitions', 'Synchronization and image layout changes inside a command buffer.',
   ['Images have a **layout** that depends on their use: e.g. `TRANSFER_DST_OPTIMAL` for copying into the image, `SHADER_READ_ONLY_OPTIMAL` for sampling in a shader. You change the layout with a **memory barrier** (`vkCmdPipelineBarrier` with a `VkImageMemoryBarrier`), which at the same time describes which operations must finish (`srcStageMask`, `srcAccessMask`) and which may begin (`dstStageMask`, `dstAccessMask`).',
    'The right masks follow from who was writing and who will be reading. E.g. the transition `UNDEFINED → TRANSFER_DST` does not have to wait for anything (`srcAccess = 0`, stage `TOP_OF_PIPE`), while `TRANSFER_DST → SHADER_READ_ONLY` must wait for the copy write before the fragment shader starts reading.'],
   code=['An image layout transition (texture)'])
qen('pipeline-barrier', 'Which image layout do you set so data can be copied into it from a buffer?',
    ['VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL', 'VK_IMAGE_LAYOUT_PRESENT_SRC_KHR', 'VK_IMAGE_LAYOUT_SHADER_READ_ONLY_OPTIMAL', 'VK_IMAGE_LAYOUT_GENERAL, for compute only'],
    'The copy destination image must be in TRANSFER_DST_OPTIMAL. After the copy you move it to SHADER_READ_ONLY_OPTIMAL.')
