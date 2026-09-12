## 2024-06-30 - Guest-to-Host DoS via Unbounded Resources
**Vulnerability:** Unbounded thread creation in guest applications can exhaust host emulator resources (Memory/CPU), leading to a Denial of Service (DoS).
**Learning:** Emulators are inherently boundary layers. Trusting guest applications to behave reasonably without enforcing limits directly opens the host system up to resource exhaustion attacks.
**Prevention:** Always enforce hard limits on guest-allocated resources (threads, memory, handles) within the HLE/kernel translation layer.
## 2024-10-24 - Prevent DoS via TOCTOU-Safe Process Tracking
**Vulnerability:** Missing limits on KProcess creation allows Guest-to-Host DoS via resource exhaustion. Tracking processes via typical atomic counters risks TOCTOU race conditions and Use-After-Free if processes outlive the kernel instance.
**Learning:** Incrementing limits before checking (using `fetch_add`) prevents TOCTOU. Wrapping the atomic counter in a `std::shared_ptr` and capturing it by value in custom deleters ensures safe resource cleanup even if the parent kernel class is destroyed before its child processes.
**Prevention:** Enforce hard resource limits using TOCTOU-safe `fetch_add`/`fetch_sub` patterns, and decouple resource counters from object lifetimes using `std::shared_ptr<std::atomic<T>>` for custom deleters.
