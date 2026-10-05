## 2024-06-30 - Guest-to-Host DoS via Unbounded Resources
**Vulnerability:** Unbounded thread creation in guest applications can exhaust host emulator resources (Memory/CPU), leading to a Denial of Service (DoS).
**Learning:** Emulators are inherently boundary layers. Trusting guest applications to behave reasonably without enforcing limits directly opens the host system up to resource exhaustion attacks.
**Prevention:** Always enforce hard limits on guest-allocated resources (threads, memory, handles) within the HLE/kernel translation layer.
## 2025-01-08 - TOCTOU and UAF in Resource Tracking Deleters
**Vulnerability:** Naive resource limit tracking for guest processes using standard shared pointers or unsynchronized counters is susceptible to Time-of-Check to Time-of-Use (TOCTOU) race conditions and Use-After-Free (UAF) when custom deleters capture instance references.
**Learning:** In emulators, objects like KProcess can outlive the kernel's destruction if handles remain in guest-controlled asynchronous threads. If the deleter accesses a kernel instance counter, it causes a UAF. Separating the check from the increment causes TOCTOU where concurrent process creation bypasses limits.
**Prevention:** Track resource limits using a standalone std::shared_ptr<std::atomic<uint32_t>> captured by value in the deleter. Prevent TOCTOU by incrementing with fetch_add prior to boundary checks, reverting on limit violation, and ensuring only the raw new allocation is wrapped in a try-catch to avoid double-decrement on shared_ptr constructor failure.
