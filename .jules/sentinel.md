## 2024-06-30 - Guest-to-Host DoS via Unbounded Resources
**Vulnerability:** Unbounded thread creation in guest applications can exhaust host emulator resources (Memory/CPU), leading to a Denial of Service (DoS).
**Learning:** Emulators are inherently boundary layers. Trusting guest applications to behave reasonably without enforcing limits directly opens the host system up to resource exhaustion attacks.
**Prevention:** Always enforce hard limits on guest-allocated resources (threads, memory, handles) within the HLE/kernel translation layer.
## 2026-09-17 - Prevent Guest-to-Host DoS via unconstrained KProcess creation
**Vulnerability:** Guest-to-Host DoS via resource exhaustion due to unconstrained KProcess creation.
**Learning:** Safe resource tracking using `std::shared_ptr<std::atomic<size_t>>` to manage atomic counters and custom `std::shared_ptr` deleters to decrement the count when processes are destroyed, preventing TOCTOU issues.
**Prevention:** Hard limits applied when `CreateProcess` is called, capturing the counter safely by value inside custom deleters.
