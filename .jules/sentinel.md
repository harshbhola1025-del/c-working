## 2024-06-30 - Guest-to-Host DoS via Unbounded Resources
**Vulnerability:** Unbounded thread creation in guest applications can exhaust host emulator resources (Memory/CPU), leading to a Denial of Service (DoS).
**Learning:** Emulators are inherently boundary layers. Trusting guest applications to behave reasonably without enforcing limits directly opens the host system up to resource exhaustion attacks.
**Prevention:** Always enforce hard limits on guest-allocated resources (threads, memory, handles) within the HLE/kernel translation layer.

## 2024-10-06 - Guest-to-Host DoS via Process/Command Exhaustion (TOCTOU & Use-After-Free)
**Vulnerability:** Guest applications could exhaust host resources by creating unbounded numbers of processes or submitting oversized command lists. Additionally, improper resource tracking could lead to Time-of-Check to Time-of-Use (TOCTOU) race conditions or use-after-free vulnerabilities when processes outlive the kernel.
**Learning:** Atomic counters used for limits must use `fetch_add` before checking limits to prevent TOCTOU. When capturing counters in custom deleters (like for `std::shared_ptr`), the counter must outlive the tracking object, requiring it to be wrapped in a `std::shared_ptr` itself and captured by value.
**Prevention:** Enforce strict limits on processes and command list sizes. Use atomic `fetch_add`/`fetch_sub` for limit enforcement and `std::shared_ptr<std::atomic<T>>` to safely manage the lifecycle of counters captured by custom deleters.
