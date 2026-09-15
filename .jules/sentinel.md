## 2024-06-30 - Guest-to-Host DoS via Unbounded Resources
**Vulnerability:** Unbounded thread creation in guest applications can exhaust host emulator resources (Memory/CPU), leading to a Denial of Service (DoS).
**Learning:** Emulators are inherently boundary layers. Trusting guest applications to behave reasonably without enforcing limits directly opens the host system up to resource exhaustion attacks.
**Prevention:** Always enforce hard limits on guest-allocated resources (threads, memory, handles) within the HLE/kernel translation layer.

## 2024-05-18 - Prevent Guest-to-Host DoS via KProcess Exhaustion and TOCTOU
**Vulnerability:** Guest applications could potentially crash the emulator (Host) by rapidly creating `KProcess` instances, leading to memory/resource exhaustion. A naive counter implementation for limiting processes is susceptible to Time-of-Check to Time-of-Use (TOCTOU) race conditions in multi-threaded contexts, and custom deleters capturing object references or `this` risk use-after-free vulnerabilities.
**Learning:** Resource tracking in an emulator requires atomic synchronization. A simple check `if (count < max)` followed by `count++` is not thread-safe and allows bypassing the limit. Furthermore, custom deleters in `std::shared_ptr` can outlive the parent object. If a custom deleter captures a raw pointer or reference to a tracking counter in a parent class, and the parent is destroyed before the `shared_ptr`, invoking the deleter causes a use-after-free.
**Prevention:**
1. Use atomic `fetch_add(1)` to unconditionally increment and check the return value. If the limit was exceeded, revert with `fetch_sub(1)`.
2. Wrap the tracking counter itself in a `std::shared_ptr<std::atomic<T>>`. Custom deleters must capture this `shared_ptr` by value, ensuring the counter safely outlives both the parent class and the resource.
