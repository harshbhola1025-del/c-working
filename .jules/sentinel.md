## 2024-06-30 - Guest-to-Host DoS via Unbounded Resources
**Vulnerability:** Unbounded thread creation in guest applications can exhaust host emulator resources (Memory/CPU), leading to a Denial of Service (DoS).
**Learning:** Emulators are inherently boundary layers. Trusting guest applications to behave reasonably without enforcing limits directly opens the host system up to resource exhaustion attacks.
**Prevention:** Always enforce hard limits on guest-allocated resources (threads, memory, handles) within the HLE/kernel translation layer.

## 2026-09-20 - [Fix Guest-to-Host DoS via process resource exhaustion]
**Vulnerability:** A malicious guest application running in the emulator could continuously spawn `KProcess` objects via the `Horizon` kernel without any upper bound, leading to unbounded memory allocation and eventual host system resource exhaustion (DoS).
**Learning:** Even emulated environments need hard resource limits on simulated structures to prevent Guest-to-Host DoS attacks. Additionally, accurately tracking these resources requires careful handling of object lifecycles; processes can outlive the kernel object or fail during allocation, so safe atomic counting and custom `std::shared_ptr` deleters are critical to prevent use-after-free and memory leaks.
**Prevention:** Enforce strict caps on kernel object creation (like max processes). Use `std::shared_ptr<std::atomic<uint32_t>>` captured by value in custom deleters to safely manage resource counters independent of the parent class lifecycle, and avoid TOCTOU races by using `fetch_add`/`fetch_sub` instead of load/check/increment patterns.
