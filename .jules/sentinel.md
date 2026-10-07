## 2024-06-30 - Guest-to-Host DoS via Unbounded Resources
**Vulnerability:** Unbounded thread creation in guest applications can exhaust host emulator resources (Memory/CPU), leading to a Denial of Service (DoS).
**Learning:** Emulators are inherently boundary layers. Trusting guest applications to behave reasonably without enforcing limits directly opens the host system up to resource exhaustion attacks.
**Prevention:** Always enforce hard limits on guest-allocated resources (threads, memory, handles) within the HLE/kernel translation layer.

## 2024-10-07 - Resource Limit Tracking TOCTOU and Deleter Hazards
**Vulnerability:** Implementing resource limits with standard fetch-and-check or capturing `this` in custom deleters introduces race conditions (TOCTOU) and use-after-free vulnerabilities.
**Learning:** Resource tracking in a multi-threaded C++ environment requires atomic increment-before-check and wrapping the atomic counter in a `std::shared_ptr` so it outlives the parent class if resources (e.g., processes) outlive the kernel instance.
**Prevention:** Always use atomic `fetch_add` before checking limits, reverting with `fetch_sub` on failure. Capture a `std::shared_ptr<std::atomic<T>>` counter by value in custom deleters, and do not wrap `std::shared_ptr` construction in try-catch blocks to avoid double decrements.
