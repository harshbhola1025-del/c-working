## 2024-06-30 - Guest-to-Host DoS via Unbounded Resources
**Vulnerability:** Unbounded thread creation in guest applications can exhaust host emulator resources (Memory/CPU), leading to a Denial of Service (DoS).
**Learning:** Emulators are inherently boundary layers. Trusting guest applications to behave reasonably without enforcing limits directly opens the host system up to resource exhaustion attacks.
**Prevention:** Always enforce hard limits on guest-allocated resources (threads, memory, handles) within the HLE/kernel translation layer.

## 2024-06-30 - Guest-to-Host DoS via Unbounded Process Creation
**Vulnerability:** Unbounded process creation allows guest applications to exhaust host resources, leading to Denial of Service (DoS). Unsafe atomic checks for limits can result in Time-of-Check to Time-of-Use (TOCTOU) race conditions, and capturing `this` in custom `std::shared_ptr` deleters for tracking limits can lead to use-after-free.
**Learning:** Tracking resource limits requires atomic updates and preventing TOCTOU races by incrementing *before* checking the limit. Further, dynamically tracked resource deleters cannot rely on parent lifecycle via `this`; they must safely capture the tracking metric independently (e.g., via `std::shared_ptr<std::atomic<T>>`).
**Prevention:** Use atomic `fetch_add` before enforcing limits, revert with `fetch_sub` on limits, and wrap only the raw allocation in try-catch to avoid double-decrements on construction failure. Capture shared atomic counters by value in custom deleters for safe asynchronous cleanup.
