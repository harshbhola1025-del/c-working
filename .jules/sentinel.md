## 2024-06-30 - Guest-to-Host DoS via Unbounded Resources
**Vulnerability:** Unbounded thread creation in guest applications can exhaust host emulator resources (Memory/CPU), leading to a Denial of Service (DoS).
**Learning:** Emulators are inherently boundary layers. Trusting guest applications to behave reasonably without enforcing limits directly opens the host system up to resource exhaustion attacks.
**Prevention:** Always enforce hard limits on guest-allocated resources (threads, memory, handles) within the HLE/kernel translation layer.

## 2026-07-15 - Guest-to-Host DoS via Resource Exhaustion (Process Limits)
**Vulnerability:** The Horizon Kernel allowed arbitrary limits of processes to be created, enabling a malicious guest application to consume excessive host resources by continually spawning new KProcess objects until system failure.
**Learning:** Hard limits on emulated resources are necessary. Tracking these active resources needs to be atomic across multiple threads to prevent race conditions (specifically Time-of-Check to Time-of-Use). Additionally, safely cleaning up tracking counters requires custom deleters for `std::shared_ptr` to maintain synchronization upon object destruction, taking care not to capture `this` which could result in use-after-free vulnerabilities.
**Prevention:** We enforced a hard limit of 64 processes using an atomic `fetch_add` to update and check limits simultaneously, preventing TOCTOU. For process creation, we used a `try...catch` block to decrement if raw allocation fails, and provided a custom deleter via lambda capturing the atomic counter for `shared_ptr` cleanup upon scope exit or deletion.
