## 2024-06-30 - Guest-to-Host DoS via Unbounded Resources
**Vulnerability:** Unbounded thread creation in guest applications can exhaust host emulator resources (Memory/CPU), leading to a Denial of Service (DoS).
**Learning:** Emulators are inherently boundary layers. Trusting guest applications to behave reasonably without enforcing limits directly opens the host system up to resource exhaustion attacks.
**Prevention:** Always enforce hard limits on guest-allocated resources (threads, memory, handles) within the HLE/kernel translation layer.

## 2024-07-11 - Kernel Resource Tracking and Exception Safety
**Vulnerability:** Guest applications could potentially exhaust host emulator resources by creating an unlimited number of processes. Unsafe tracking of these resources during initialization could lead to state corruption or integer underflow if exception occurs.
**Learning:** When enforcing limits on `KProcess` creation in the `Horizon` kernel, active process tracking must account for process destruction (e.g., via `std::shared_ptr` custom deleters). Furthermore, when incrementing resources tracked by these custom deleters, the increment must occur *before* the `std::shared_ptr` is constructed to guarantee exception safety (e.g. from `std::bad_alloc`), as the standard guarantees the deleter is invoked if construction throws.
**Prevention:** Track process creation/destruction with a shared atomic counter, and increment the counter prior to `std::shared_ptr` creation, pairing it with a custom deleter. Avoid capturing `this` in custom deleters to prevent use-after-free vulnerabilities.
