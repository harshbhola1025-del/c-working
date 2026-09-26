## 2024-06-30 - Guest-to-Host DoS via Unbounded Resources
**Vulnerability:** Unbounded thread creation in guest applications can exhaust host emulator resources (Memory/CPU), leading to a Denial of Service (DoS).
**Learning:** Emulators are inherently boundary layers. Trusting guest applications to behave reasonably without enforcing limits directly opens the host system up to resource exhaustion attacks.
**Prevention:** Always enforce hard limits on guest-allocated resources (threads, memory, handles) within the HLE/kernel translation layer.

## 2024-06-30 - Guest-to-Host DoS via Unbounded Process Creation
**Vulnerability:** Unbounded process creation in guest applications can exhaust host emulator resources (Memory/CPU/Handles), leading to a Denial of Service (DoS) and potential permanent lockouts if resources are not reclaimed correctly.
**Learning:** When enforcing active limits using counters tied to object lifecycles (like `std::shared_ptr` custom deleters), capturing instance references or `this` pointers can lead to use-after-free vulnerabilities. Counters must be tracked in a thread-safe, independent manner (e.g., `std::shared_ptr<std::atomic<T>>`). Additionally, when using counters to track resource limits, `fetch_add` should be used before allocation to prevent Time-of-Check to Time-of-Use (TOCTOU) race conditions, and reverted using `fetch_sub` on failure.
**Prevention:** Enforce process limits using safely captured atomic counters (via `std::shared_ptr<std::atomic<size_t>>`) in custom deleters. Ensure increments are performed atomically before checking the limit.
