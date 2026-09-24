## 2024-06-30 - Guest-to-Host DoS via Unbounded Resources
**Vulnerability:** Unbounded thread creation in guest applications can exhaust host emulator resources (Memory/CPU), leading to a Denial of Service (DoS).
**Learning:** Emulators are inherently boundary layers. Trusting guest applications to behave reasonably without enforcing limits directly opens the host system up to resource exhaustion attacks.
**Prevention:** Always enforce hard limits on guest-allocated resources (threads, memory, handles) within the HLE/kernel translation layer.

## 2024-07-05 - Guest-to-Host DoS via Unbounded Processes
**Vulnerability:** Unbounded process creation in the Horizon OS Kernel can exhaust host memory and CPU, leading to a Denial of Service (DoS).
**Learning:** Preventing resource exhaustion requires atomic counting that avoids TOCTOU (Time-of-Check to Time-of-Use) race conditions and ensuring that custom deleters for resources (like `std::shared_ptr`) safely capture state by value (e.g., capturing a `std::shared_ptr<std::atomic<T>>` counter) to avoid use-after-free.
**Prevention:** Track resource allocations atomically using `fetch_add` to check limits and enforce them securely. Implement safe deleters for process cleanup that outlive the parent class context if needed.
