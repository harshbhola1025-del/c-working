## 2024-06-30 - Guest-to-Host DoS via Unbounded Resources
**Vulnerability:** Unbounded thread creation in guest applications can exhaust host emulator resources (Memory/CPU), leading to a Denial of Service (DoS).
**Learning:** Emulators are inherently boundary layers. Trusting guest applications to behave reasonably without enforcing limits directly opens the host system up to resource exhaustion attacks.
**Prevention:** Always enforce hard limits on guest-allocated resources (threads, memory, handles) within the HLE/kernel translation layer.
## 2026-10-03 - TOCTOU and UAF in Atomic Resource Tracking
**Vulnerability:** Naive resource limits using non-atomic checks or unsafe custom deleters in shared_ptr can lead to TOCTOU race conditions (bypassing limits) and Use-After-Free (UAF) vulnerabilities if the tracked object outlives the tracking counter.
**Learning:** Atomic limits must use fetch_add/fetch_sub instead of load/increment to prevent TOCTOU. shared_ptr custom deleters must capture atomic counters by value via shared_ptr<atomic<T>> rather than capturing `this` or raw pointers, to ensure the counter outlives the object.
**Prevention:** Always use atomic fetch operations for limit checks. Wrap tracking counters in shared_ptr when used in custom deleters to prevent UAF. Increment before allocation and decrement manually only on raw allocation failure.
