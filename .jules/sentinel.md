## 2024-06-30 - Guest-to-Host DoS via Unbounded Resources
**Vulnerability:** Unbounded thread creation in guest applications can exhaust host emulator resources (Memory/CPU), leading to a Denial of Service (DoS).
**Learning:** Emulators are inherently boundary layers. Trusting guest applications to behave reasonably without enforcing limits directly opens the host system up to resource exhaustion attacks.
**Prevention:** Always enforce hard limits on guest-allocated resources (threads, memory, handles) within the HLE/kernel translation layer.
## 2024-09-18 - Resource Tracking TOCTOU and UAF
**Vulnerability:** Tracking process limits without proper atomic and lifetime management can result in Guest-to-Host DoS via TOCTOU race conditions and Use-After-Free due to dangling reference captures in custom deleters.
**Learning:** Emulators must track resources safely outliving the container (Horizon), managing TOCTOU properly with fetch_add/sub instead of load/increment loops.
**Prevention:** Use atomic fetch_add/fetch_sub for limits and capture a std::shared_ptr<std::atomic<T>> by value in custom deleters.
