## 2024-06-30 - Guest-to-Host DoS via Unbounded Resources
**Vulnerability:** Unbounded thread creation in guest applications can exhaust host emulator resources (Memory/CPU), leading to a Denial of Service (DoS).
**Learning:** Emulators are inherently boundary layers. Trusting guest applications to behave reasonably without enforcing limits directly opens the host system up to resource exhaustion attacks.
**Prevention:** Always enforce hard limits on guest-allocated resources (threads, memory, handles) within the HLE/kernel translation layer.
## 2024-07-16 - Prevent Guest-to-Host DoS via Unbounded Process Creation
**Vulnerability:** Unbounded process creation in the Horizon OS kernel allows malicious guest applications to exhaust host memory, leading to a Denial of Service.
**Learning:** Resource tracking using `std::shared_ptr` custom deleters must increment counters before allocation and handle cleanup safely to avoid memory leaks or TOCTOU issues.
**Prevention:** Implement hard limits on KProcess instantiation with atomic counters and proper custom deleter scoping.
