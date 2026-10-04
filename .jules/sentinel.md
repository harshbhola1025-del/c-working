## 2024-06-30 - Guest-to-Host DoS via Unbounded Resources
**Vulnerability:** Unbounded thread creation in guest applications can exhaust host emulator resources (Memory/CPU), leading to a Denial of Service (DoS).
**Learning:** Emulators are inherently boundary layers. Trusting guest applications to behave reasonably without enforcing limits directly opens the host system up to resource exhaustion attacks.
**Prevention:** Always enforce hard limits on guest-allocated resources (threads, memory, handles) within the HLE/kernel translation layer.
## 2024-10-04 - Guest-to-Host DoS via Unbounded KProcess Creation
**Vulnerability:** Unbounded KProcess creation in Horizon kernel can exhaust host emulator resources, leading to a Denial of Service (DoS).
**Learning:** Limiting process creation requires careful tracking. Using `std::shared_ptr` custom deleters to track process destruction can lead to Use-After-Free (UAF) if the kernel outlives the process and the deleter captures `this`. Also, atomic limits must use `fetch_add` before checking to avoid TOCTOU races.
**Prevention:** Track resources using a `std::shared_ptr<std::atomic<T>>` captured by value in the custom deleter, and always use `fetch_add` followed by a check and potential `fetch_sub` for atomic limit enforcement.
