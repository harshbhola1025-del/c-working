## 2024-06-30 - Guest-to-Host DoS via Unbounded Resources
**Vulnerability:** Unbounded thread creation in guest applications can exhaust host emulator resources (Memory/CPU), leading to a Denial of Service (DoS).
**Learning:** Emulators are inherently boundary layers. Trusting guest applications to behave reasonably without enforcing limits directly opens the host system up to resource exhaustion attacks.
**Prevention:** Always enforce hard limits on guest-allocated resources (threads, memory, handles) within the HLE/kernel translation layer.
## 2024-07-01 - TOCTOU and Use-After-Free in Resource Tracking Deleters
**Vulnerability:** Resource limit checks using separated `load()` and `fetch_add()` suffer from Time-of-Check to Time-of-Use (TOCTOU) race conditions. Furthermore, decrementing resource counters in `std::shared_ptr` custom deleters can cause Use-After-Free if the counter belongs to an object that goes out of scope before the shared pointer.
**Learning:** Atomic checks must execute conditionally via `fetch_add` first and rollback on failure. In custom deleters for resources that outlive their managers (e.g. `KProcess` outliving `Horizon`), capturing `this` or local pointers leads to memory corruption when the manager is destroyed.
**Prevention:** Use atomic `fetch_add` to increment before checking limits (and `fetch_sub` to revert). Wrap tracking counters in `std::shared_ptr<std::atomic<T>>` and capture them by value in custom deleters, ensuring the counter safely outlives the parent class instances.
