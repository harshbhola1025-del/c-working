## 2024-06-30 - Guest-to-Host DoS via Unbounded Resources
**Vulnerability:** Unbounded thread creation in guest applications can exhaust host emulator resources (Memory/CPU), leading to a Denial of Service (DoS).
**Learning:** Emulators are inherently boundary layers. Trusting guest applications to behave reasonably without enforcing limits directly opens the host system up to resource exhaustion attacks.
**Prevention:** Always enforce hard limits on guest-allocated resources (threads, memory, handles) within the HLE/kernel translation layer.

## 2024-07-09 - Fix Resource Exhaustion DoS in Kernel Process Creation
**Vulnerability:** The kernel allowed unbounded creation of `KProcess` objects, leading to a potential Guest-to-Host Denial of Service (DoS) attack via resource exhaustion (memory exhaustion).
**Learning:** Hard limits on resource creation (e.g., processes, threads) are essential. When enforcing limits on `KProcess` creation in the `Horizon` kernel, active process tracking must account for process destruction. Using a `std::shared_ptr` with a custom deleter requires careful handling: incrementing a counter *before* `shared_ptr` construction ensures that if the constructor throws (e.g., `std::bad_alloc`), the custom deleter runs and accurately decrements the count.
**Prevention:** Implement strict hard limits on all host-allocated resources triggered by guest actions. When using custom deleters to track resource counts, always increment the count before passing to the `shared_ptr` constructor to prevent state mismatch and memory leaks or integer underflows in case of an exception. Avoid capturing `this` or instance member references in deleters to prevent use-after-free vulnerabilities.
