## 2024-06-30 - Guest-to-Host DoS via Unbounded Resources
**Vulnerability:** Unbounded thread creation in guest applications can exhaust host emulator resources (Memory/CPU), leading to a Denial of Service (DoS).
**Learning:** Emulators are inherently boundary layers. Trusting guest applications to behave reasonably without enforcing limits directly opens the host system up to resource exhaustion attacks.
**Prevention:** Always enforce hard limits on guest-allocated resources (threads, memory, handles) within the HLE/kernel translation layer.
## 2024-07-01 - Guest-to-Host DoS via Unbounded KProcess Allocation
**Vulnerability:** Unbounded `KProcess` and command list creation can exhaust host resources. Use-after-free vulnerabilities can occur if custom deleters capture `this` or instance members, and double-decrements or memory leaks can occur if `std::shared_ptr` construction failures are caught and manually decremented.
**Learning:** Resource tracking logic must cleanly separate raw allocations from shared pointer construction, and atomic counters must be captured by value via `std::shared_ptr` to outlive the parent class.
**Prevention:** Enforce resource limits using atomic `fetch_add` to prevent TOCTOU races, isolate raw `new` allocations in try-catch blocks for manual decrement on failure, and use `std::shared_ptr<std::atomic<size_t>>` in custom deleters.
