## 2024-06-30 - Guest-to-Host DoS via Unbounded Resources
**Vulnerability:** Unbounded thread creation in guest applications can exhaust host emulator resources (Memory/CPU), leading to a Denial of Service (DoS).
**Learning:** Emulators are inherently boundary layers. Trusting guest applications to behave reasonably without enforcing limits directly opens the host system up to resource exhaustion attacks.
**Prevention:** Always enforce hard limits on guest-allocated resources (threads, memory, handles) within the HLE/kernel translation layer.

## 2024-05-18 - Prevent Guest-to-Host DoS via Process Resource Exhaustion
**Vulnerability:** Guest applications could repeatedly call `CreateProcess` (or the equivalent SVC) to create unbounded `KProcess` instances, leading to host memory exhaustion (DoS). Additionally, TOCTOU vulnerabilities and improper custom deleter logic could lead to race conditions or use-after-free conditions.
**Learning:** Hard limits on resource allocation in the HLE translation layer are critical for stability. Furthermore, custom deleters in `std::shared_ptr` must safely manage their captured state (like atomic counters). By capturing `std::shared_ptr<std::atomic<size_t>>` by value in the custom deleter, the counter safely outlives the parent object without requiring complex manual lifecycle management. Using `fetch_add` to proactively reserve resources prevents TOCTOU races between limit checks and allocations.
**Prevention:** Implement atomic limits utilizing `fetch_add` in factory methods. Always decrement safely in `catch` blocks if subsequent allocations fail. For resources managed via `std::shared_ptr` with custom deleters, always capture shared lifecycle dependencies (like tracking counters) by value.
