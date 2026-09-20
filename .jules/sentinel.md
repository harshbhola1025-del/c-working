## 2024-06-30 - Guest-to-Host DoS via Unbounded Resources
**Vulnerability:** Unbounded thread creation in guest applications can exhaust host emulator resources (Memory/CPU), leading to a Denial of Service (DoS).
**Learning:** Emulators are inherently boundary layers. Trusting guest applications to behave reasonably without enforcing limits directly opens the host system up to resource exhaustion attacks.
**Prevention:** Always enforce hard limits on guest-allocated resources (threads, memory, handles) within the HLE/kernel translation layer.
## 2024-05-24 - Limit process creation to prevent DoS
**Vulnerability:** Unbounded guest process creation leading to host resource exhaustion (Guest-to-Host DoS).
**Learning:** Proper atomic tracking with thread-safe resource lifecycle handling (shared_ptr and custom deleter) is critical. Use atomic fetch_add to increment before checking limit.
**Prevention:** Enforce hard limits on all guest-allocated resources in the HLE layer.
