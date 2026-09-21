## 2024-06-30 - Guest-to-Host DoS via Unbounded Resources
**Vulnerability:** Unbounded thread creation in guest applications can exhaust host emulator resources (Memory/CPU), leading to a Denial of Service (DoS).
**Learning:** Emulators are inherently boundary layers. Trusting guest applications to behave reasonably without enforcing limits directly opens the host system up to resource exhaustion attacks.
**Prevention:** Always enforce hard limits on guest-allocated resources (threads, memory, handles) within the HLE/kernel translation layer.

## 2024-06-31 - Safe Guest-to-Host DoS Prevention
**Vulnerability:** Guest-to-Host DoS limits enforced on resources like process creation can introduce TOCTOU race conditions and Use-After-Free errors when utilizing custom `std::shared_ptr` deleters for lifecycle tracking.
**Learning:** Checking an atomic counter limit and conditionally incrementing without using `fetch_add` initially creates TOCTOU. Additionally, capturing standard object pointers or `this` inside custom deleters may cause UAF if the managed process outlives the kernel state object.
**Prevention:** Always use atomic `fetch_add` before evaluating the limit and gracefully revert via `fetch_sub` on limits hit/allocation failures. In `std::shared_ptr` deleters, capture atomic state counters wrapped in `std::shared_ptr` by value to ensure they outlive any dependent processes.
