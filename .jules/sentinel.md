## 2024-06-30 - Guest-to-Host DoS via Unbounded Resources
**Vulnerability:** Unbounded thread creation in guest applications can exhaust host emulator resources (Memory/CPU), leading to a Denial of Service (DoS).
**Learning:** Emulators are inherently boundary layers. Trusting guest applications to behave reasonably without enforcing limits directly opens the host system up to resource exhaustion attacks.
**Prevention:** Always enforce hard limits on guest-allocated resources (threads, memory, handles) within the HLE/kernel translation layer.
## 2024-10-07 - Guest-to-Host DoS via Unbounded Processes and Command Lists
**Vulnerability:** Unbounded process creation and maliciously large Vulkan command lists can exhaust host memory and CPU, leading to Denial of Service.
**Learning:** All guest-controlled allocations, regardless of system layer (kernel processes or GPU command buffers), must be aggressively bounds-checked before processing or allocating host resources.
**Prevention:** Implemented atomic limits on `KProcess` creation with proper RAII accounting, and size limits on Maxwell3D command buffers in the `VulkanBackend`.
