## 2024-06-30 - Guest-to-Host DoS via Unbounded Resources
**Vulnerability:** Unbounded thread creation in guest applications can exhaust host emulator resources (Memory/CPU), leading to a Denial of Service (DoS).
**Learning:** Emulators are inherently boundary layers. Trusting guest applications to behave reasonably without enforcing limits directly opens the host system up to resource exhaustion attacks.
**Prevention:** Always enforce hard limits on guest-allocated resources (threads, memory, handles) within the HLE/kernel translation layer.

## 2024-07-07 - Guest-to-Host DoS via Process Resource Exhaustion
**Vulnerability:** Lack of hard limits on `KProcess` creation allows guest applications to exhaust host memory and resources, leading to Denial of Service.
**Learning:** When enforcing limits and tracking active objects with `std::shared_ptr` custom deleters, increment the resource counter *before* constructing the `shared_ptr` to ensure exception safety (e.g., if `std::bad_alloc` occurs, the deleter is called, which could cause integer underflow if not incremented first). The custom deleter must not capture `this` (e.g., capturing a `std::shared_ptr<std::atomic<size_t>>` counter by value instead) to prevent use-after-free vulnerabilities if the tracked object outlives the kernel.
**Prevention:** Always enforce hard limits on guest-allocated resources in the HLE layer. Utilize exception-safe patterns when pairing resource tracking with custom deleters.
