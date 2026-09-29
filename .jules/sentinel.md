## 2024-06-30 - Guest-to-Host DoS via Unbounded Resources
**Vulnerability:** Unbounded thread creation in guest applications can exhaust host emulator resources (Memory/CPU), leading to a Denial of Service (DoS).
**Learning:** Emulators are inherently boundary layers. Trusting guest applications to behave reasonably without enforcing limits directly opens the host system up to resource exhaustion attacks.
**Prevention:** Always enforce hard limits on guest-allocated resources (threads, memory, handles) within the HLE/kernel translation layer.

## 2026-09-29 - Time-of-Check to Time-of-Use (TOCTOU) and Use-After-Free in Resource Tracking
**Vulnerability:** Resource limits implemented with separate check-then-increment operations are susceptible to TOCTOU race conditions. Furthermore, when resources like `std::shared_ptr` use custom deleters, failing to capture the resource tracker correctly (e.g., capturing raw pointers or references to objects that might outlive the tracker) can lead to Use-After-Free vulnerabilities.
**Learning:** For safe resource tracking, atomic operations like `fetch_add` must be used to unconditionally increment before checking limits, reverting on failure. Additionally, custom deleters must capture their dependencies (like atomic counters) safely by value (e.g., using a `std::shared_ptr<std::atomic<T>>`) to ensure they outlive any objects relying on them.
**Prevention:** Use atomic check-and-modify operations (or increment-and-revert) for resource limits to prevent TOCTOU. Wrap atomic tracking counters in `std::shared_ptr<std::atomic<T>>` and capture them by value in `std::shared_ptr` custom deleters to prevent use-after-free vulnerabilities.
