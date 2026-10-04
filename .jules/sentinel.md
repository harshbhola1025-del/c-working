## 2024-06-30 - Guest-to-Host DoS via Unbounded Resources
**Vulnerability:** Unbounded thread creation in guest applications can exhaust host emulator resources (Memory/CPU), leading to a Denial of Service (DoS).
**Learning:** Emulators are inherently boundary layers. Trusting guest applications to behave reasonably without enforcing limits directly opens the host system up to resource exhaustion attacks.
**Prevention:** Always enforce hard limits on guest-allocated resources (threads, memory, handles) within the HLE/kernel translation layer.

## 2024-07-02 - TOCTOU and UAF in Resource Tracking Custom Deleters
**Vulnerability:** Implementing resource limits using separate atomic load and increment operations creates Time-of-Check to Time-of-Use (TOCTOU) race conditions. Additionally, capturing this in std::shared_ptr custom deleters for decrementing counters causes Use-After-Free (UAF) vulnerabilities when objects outlive their parent containers.
**Learning:** Resource tracking in multithreaded boundary layers must be atomic and independent of the parent's lifecycle. fetch_add with reversion guarantees atomic limit checks, while wrapping counters in std::shared_ptr ensures they survive until the last guest resource is destroyed.
**Prevention:** Use atomic fetch_add/fetch_sub for limit enforcement. For std::shared_ptr custom deleters, capture a std::shared_ptr<std::atomic<T>> by value and only wrap the raw allocation (new) in the try-catch block to prevent double-decrements.
