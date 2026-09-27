## 2024-06-30 - Guest-to-Host DoS via Unbounded Resources
**Vulnerability:** Unbounded thread creation in guest applications can exhaust host emulator resources (Memory/CPU), leading to a Denial of Service (DoS).
**Learning:** Emulators are inherently boundary layers. Trusting guest applications to behave reasonably without enforcing limits directly opens the host system up to resource exhaustion attacks.
**Prevention:** Always enforce hard limits on guest-allocated resources (threads, memory, handles) within the HLE/kernel translation layer.

## 2023-10-27 - Guest-to-Host DoS via Unbounded Process Creation
**Vulnerability:** Unbounded process creation in the kernel can exhaust host emulator resources, leading to a Denial of Service (DoS).
**Learning:** Emulators are boundary layers. Processes, like threads, must have explicit limits and proper tracking to avoid resource exhaustion and lockouts.
**Prevention:** Always enforce hard limits on guest-allocated processes using safe atomic counters and smart pointers with custom deleters for proper resource lifecycle management.
