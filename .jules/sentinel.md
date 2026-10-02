## 2024-06-30 - Guest-to-Host DoS via Unbounded Resources
**Vulnerability:** Unbounded thread creation in guest applications can exhaust host emulator resources (Memory/CPU), leading to a Denial of Service (DoS).
**Learning:** Emulators are inherently boundary layers. Trusting guest applications to behave reasonably without enforcing limits directly opens the host system up to resource exhaustion attacks.
**Prevention:** Always enforce hard limits on guest-allocated resources (threads, memory, handles) within the HLE/kernel translation layer.

## 2024-10-02 - TOCTOU and Use-After-Free in Resource Tracking
**Vulnerability:** Unbounded process creation allows DoS, while incorrect implementation of limits via simple atomic checks causes Time-of-Check to Time-of-Use (TOCTOU) race conditions. Additionally, capturing object instances in `std::shared_ptr` custom deleters for resource cleanup risks Use-After-Free (UAF) if the tracked resource outlives the kernel.
**Learning:** Enforcing limits is critical, but the enforcement mechanisms must themselves be thread-safe and immune to lifetime issues. Shared pointers can extend object lifetimes beyond their parent context, meaning cleanup logic must rely on independently managed state.
**Prevention:** Use `fetch_add` to speculatively allocate resources before checking limits, reverting with `fetch_sub` on failure. For cleanup, wrap tracking counters in a `std::shared_ptr<std::atomic<T>>` and capture them by value in the custom deleter, avoiding any reference to the parent instance.
