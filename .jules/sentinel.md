## 2024-06-30 - Guest-to-Host DoS via Unbounded Resources
**Vulnerability:** Unbounded thread creation in guest applications can exhaust host emulator resources (Memory/CPU), leading to a Denial of Service (DoS).
**Learning:** Emulators are inherently boundary layers. Trusting guest applications to behave reasonably without enforcing limits directly opens the host system up to resource exhaustion attacks.
**Prevention:** Always enforce hard limits on guest-allocated resources (threads, memory, handles) within the HLE/kernel translation layer.

## 2024-05-24 - [Guest-to-Host DoS via Resource Exhaustion]
**Vulnerability:** Unbounded creation of processes and processing of command lists from guest applications can lead to resource exhaustion and DoS of the host machine.
**Learning:** In emulation, all boundaries between guest applications and the host system must be strictly enforced. We cannot trust guest applications to manage host resources appropriately.
**Prevention:** Always implement hard limits for guest-allocated resources (e.g., process/thread limits, max input sizes) at the translation boundary (HLE/kernel layers).
