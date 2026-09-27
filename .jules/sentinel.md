## 2024-06-30 - Guest-to-Host DoS via Unbounded Resources
**Vulnerability:** Unbounded thread creation in guest applications can exhaust host emulator resources (Memory/CPU), leading to a Denial of Service (DoS).
**Learning:** Emulators are inherently boundary layers. Trusting guest applications to behave reasonably without enforcing limits directly opens the host system up to resource exhaustion attacks.
**Prevention:** Always enforce hard limits on guest-allocated resources (threads, memory, handles) within the HLE/kernel translation layer.

## 2024-06-30 - Guest-to-Host DoS via Unbounded Process Creation
**Vulnerability:** Unbounded process creation in guest applications can exhaust host emulator resources, leading to a Denial of Service (DoS).
**Learning:** Emulators must enforce strict limits on resource allocations initiated by guest code, such as process and thread counts, to prevent host resource exhaustion.
**Prevention:** Always enforce hard limits on guest-allocated resources within the HLE/kernel translation layer using TOCTOU-safe mechanisms and proper memory management to prevent resource leaks and use-after-free conditions.
