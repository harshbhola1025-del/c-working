## 2024-06-30 - Guest-to-Host DoS via Unbounded Resources
**Vulnerability:** Unbounded thread creation in guest applications can exhaust host emulator resources (Memory/CPU), leading to a Denial of Service (DoS).
**Learning:** Emulators are inherently boundary layers. Trusting guest applications to behave reasonably without enforcing limits directly opens the host system up to resource exhaustion attacks.
**Prevention:** Always enforce hard limits on guest-allocated resources (threads, memory, handles) within the HLE/kernel translation layer.

## 2024-06-30 - Safe Resource Tracking in Emulator Architecture
**Vulnerability:** Use-After-Free and TOCTOU vulnerabilities when tracking process lifetimes using C++ custom shared_ptr deleters across emulator boundaries.
**Learning:** If an emulator process instance outlives the kernel instance that created it (common during teardown or async resource cleanup), a simple reference to a tracking counter in the deleter causes a fatal use-after-free. Additionally, simple load/check/increment patterns are vulnerable to race conditions allowing limit bypass.
**Prevention:** 1) Prevent TOCTOU races by eagerly incrementing with `fetch_add` before limit checks, reverting with `fetch_sub` if exceeded. 2) Prevent Use-After-Free by wrapping shared atomic counters in their own `std::shared_ptr` and capturing them by value in the custom deleter, guaranteeing the counter outlives any process instance holding it.
