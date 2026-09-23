## 2024-06-30 - Guest-to-Host DoS via Unbounded Resources
**Vulnerability:** Unbounded thread creation in guest applications can exhaust host emulator resources (Memory/CPU), leading to a Denial of Service (DoS).
**Learning:** Emulators are inherently boundary layers. Trusting guest applications to behave reasonably without enforcing limits directly opens the host system up to resource exhaustion attacks.
**Prevention:** Always enforce hard limits on guest-allocated resources (threads, memory, handles) within the HLE/kernel translation layer.

## 2024-06-31 - Guest-to-Host DoS via Unbounded Process Creation
**Vulnerability:** Unbounded process creation in guest applications can exhaust host emulator resources (Memory/CPU/Handles), leading to a Denial of Service (DoS) and potential out-of-memory crashes on the host machine.
**Learning:** Extending the principle of bounded thread creation, any kernel-level abstraction representing a finite system resource (like a KProcess) must be explicitly limited by the emulator to prevent guest applications from overwhelming the host.
**Prevention:** Track resource allocations (e.g. process count) using thread-safe, atomic counters wrapped in `std::shared_ptr` to ensure custom deleters can safely decrement the count upon resource destruction without use-after-free vulnerabilities. Always increment before allocation and decrement upon failure.
