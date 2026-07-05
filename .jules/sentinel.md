## 2024-06-30 - Guest-to-Host DoS via Unbounded Resources
**Vulnerability:** Unbounded thread creation in guest applications can exhaust host emulator resources (Memory/CPU), leading to a Denial of Service (DoS).
**Learning:** Emulators are inherently boundary layers. Trusting guest applications to behave reasonably without enforcing limits directly opens the host system up to resource exhaustion attacks.
**Prevention:** Always enforce hard limits on guest-allocated resources (threads, memory, handles) within the HLE/kernel translation layer.
## 2024-07-05 - Guest-to-Host DoS via Unbounded Processes
**Vulnerability:** Similar to threads, unbounded process creation in the Horizon OS Kernel (HLE) allows guest applications to exhaust host resources, leading to Denial of Service (DoS) of the emulator.
**Learning:** Resource limits must be consistently applied across all kernel objects. Active process tracking must also account for process destruction (using custom deleters for `std::shared_ptr`) to prevent permanent resource lockouts.
**Prevention:** Implement atomic counters for all dynamically created kernel objects (like processes and threads) and enforce hard limits during creation, ensuring proper decrement on destruction.
