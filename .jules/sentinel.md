## 2024-06-30 - Guest-to-Host DoS via Unbounded Resources
**Vulnerability:** Unbounded thread creation in guest applications can exhaust host emulator resources (Memory/CPU), leading to a Denial of Service (DoS).
**Learning:** Emulators are inherently boundary layers. Trusting guest applications to behave reasonably without enforcing limits directly opens the host system up to resource exhaustion attacks.
**Prevention:** Always enforce hard limits on guest-allocated resources (threads, memory, handles) within the HLE/kernel translation layer.

## 2024-07-01 - TOCTOU and UAF in Kernel Object Tracking
**Vulnerability:** Unbounded `KProcess` creation allowed DoS. Naive limits are vulnerable to Time-of-Check to Time-of-Use (TOCTOU) races and Use-After-Free (UAF) in custom deleters.
**Learning:** Guest limits must use atomic `fetch_add` before check. Custom deleters must capture `std::shared_ptr<std::atomic<T>>` to ensure counters safely outlive kernel objects. Allocation exceptions must be caught manually without wrapping `std::shared_ptr` to avoid double-decrements.
**Prevention:** Implement atomic limits on `KProcess` creation. Use captured counter pointers in custom deleters and handle raw allocation failures safely.
