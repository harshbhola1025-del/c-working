## 2024-06-30 - Guest-to-Host DoS via Unbounded Resources
**Vulnerability:** Unbounded thread creation in guest applications can exhaust host emulator resources (Memory/CPU), leading to a Denial of Service (DoS).
**Learning:** Emulators are inherently boundary layers. Trusting guest applications to behave reasonably without enforcing limits directly opens the host system up to resource exhaustion attacks.
**Prevention:** Always enforce hard limits on guest-allocated resources (threads, memory, handles) within the HLE/kernel translation layer.

## 2024-06-30 - Guest-to-Host DoS via Unbounded Process Creation
**Vulnerability:** Unbounded process creation allows exhausting kernel resources.
**Learning:** Using atomic counters in std::shared_ptr custom deleters requires capturing a shared pointer to the counter to prevent Use-After-Free, and using fetch_add prevents TOCTOU.
**Prevention:** Use atomic counters captured via shared_ptr in custom deleters, and use fetch_add/fetch_sub for limits.
