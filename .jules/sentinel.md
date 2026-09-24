## 2024-06-30 - Guest-to-Host DoS via Unbounded Resources
**Vulnerability:** Unbounded thread creation in guest applications can exhaust host emulator resources (Memory/CPU), leading to a Denial of Service (DoS).
**Learning:** Emulators are inherently boundary layers. Trusting guest applications to behave reasonably without enforcing limits directly opens the host system up to resource exhaustion attacks.
**Prevention:** Always enforce hard limits on guest-allocated resources (threads, memory, handles) within the HLE/kernel translation layer.

## 2025-02-27 - Guest-to-Host DoS via Unbounded KProcess Creation
**Vulnerability:** Guest applications can exhaust host emulator resources (Memory/CPU) by creating an unlimited number of `KProcess` objects, leading to a Denial of Service (DoS) of the host system.
**Learning:** Emulators are inherently boundary layers. Trusting guest applications to behave reasonably without enforcing limits directly opens the host system up to resource exhaustion attacks. Furthermore, preventing TOCTOU issues in limit checking requires `fetch_add` rather than `load` then `store`, and managing resource counters cleanly requires carefully capturing shared state in custom `std::shared_ptr` deleters.
**Prevention:** Always enforce hard limits on guest-allocated resources (threads, memory, handles, processes) within the HLE/kernel translation layer using atomic operations and secure memory management.
