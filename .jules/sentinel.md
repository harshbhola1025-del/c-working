## 2024-06-30 - Guest-to-Host DoS via Unbounded Resources
**Vulnerability:** Unbounded thread creation in guest applications can exhaust host emulator resources (Memory/CPU), leading to a Denial of Service (DoS).
**Learning:** Emulators are inherently boundary layers. Trusting guest applications to behave reasonably without enforcing limits directly opens the host system up to resource exhaustion attacks.
**Prevention:** Always enforce hard limits on guest-allocated resources (threads, memory, handles) within the HLE/kernel translation layer.

## 2024-05-23 - Guest-to-Host DoS in Vulkan Backend
**Vulnerability:** The Vulkan backend's `ProcessCommandList` method accepts command lists of arbitrary size from the emulated guest OS without enforcing limits.
**Learning:** In emulator architectures, all inputs provided by the guest OS (like GPU command buffers) must be treated as untrusted, as malicious or malformed guest code can allocate massive structures to exhaust host resources (Memory/CPU), leading to a Guest-to-Host Denial of Service.
**Prevention:** Always enforce hard limits on guest-allocated resources (e.g., threads, processes, and command lists) within the HLE/kernel translation layer.
