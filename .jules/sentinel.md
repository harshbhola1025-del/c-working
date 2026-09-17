## 2024-06-30 - Guest-to-Host DoS via Unbounded Resources
**Vulnerability:** Unbounded thread creation in guest applications can exhaust host emulator resources (Memory/CPU), leading to a Denial of Service (DoS).
**Learning:** Emulators are inherently boundary layers. Trusting guest applications to behave reasonably without enforcing limits directly opens the host system up to resource exhaustion attacks.
**Prevention:** Always enforce hard limits on guest-allocated resources (threads, memory, handles) within the HLE/kernel translation layer.

## 2024-06-30 - Resource Tracking with Custom Deleters
**Vulnerability:** TOCTOU race conditions and Use-After-Free vulnerabilities when implementing resource limits.
**Learning:** Checking a limit and then incrementing (load + modify) creates a TOCTOU race condition. Using custom deleters with `std::shared_ptr` can cause Use-After-Free if they capture `this` and the parent object is destroyed before the resource.
**Prevention:** Use atomic `fetch_add` to increment before checking, reverting with `fetch_sub` if exceeded. Wrap tracking counters in `std::shared_ptr<std::atomic<T>>` and capture by value in the custom deleter.
