## 2024-06-30 - Guest-to-Host DoS via Unbounded Resources
**Vulnerability:** Unbounded thread creation in guest applications can exhaust host emulator resources (Memory/CPU), leading to a Denial of Service (DoS).
**Learning:** Emulators are inherently boundary layers. Trusting guest applications to behave reasonably without enforcing limits directly opens the host system up to resource exhaustion attacks.
**Prevention:** Always enforce hard limits on guest-allocated resources (threads, memory, handles) within the HLE/kernel translation layer.

## 2024-07-01 - Guest-to-Host DoS via Unbounded Process Creation and TOCTOU
**Vulnerability:** Unbounded `KProcess` creation without tracking active instances or preventing Time-of-Check to Time-of-Use (TOCTOU) race conditions can exhaust host emulator resources (Memory/CPU), leading to a Denial of Service (DoS). Furthermore, improperly tracked resources can lead to use-after-free vulnerabilities during process destruction.
**Learning:** Enforcing limits on high-level kernel objects requires safe resource tracking that accounts for object lifecycles (destruction) and thread safety. Relying on simple `load()` checks introduces TOCTOU race conditions.
**Prevention:** Always enforce hard limits on guest-allocated resources using atomic operations (`fetch_add`/`fetch_sub`) to prevent TOCTOU. When tracking resources tied to object lifecycles with `std::shared_ptr` custom deleters, ensure the tracking counter safely outlives the parent instances by wrapping it in `std::shared_ptr<std::atomic<T>>` and capturing it by value in the deleter, and safely wrap raw allocation to prevent memory leaks or mismatched counts.
