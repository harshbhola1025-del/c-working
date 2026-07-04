## 2024-06-30 - Guest-to-Host DoS via Unbounded Resources
**Vulnerability:** Unbounded thread creation in guest applications can exhaust host emulator resources (Memory/CPU), leading to a Denial of Service (DoS).
**Learning:** Emulators are inherently boundary layers. Trusting guest applications to behave reasonably without enforcing limits directly opens the host system up to resource exhaustion attacks.
**Prevention:** Always enforce hard limits on guest-allocated resources (threads, memory, handles) within the HLE/kernel translation layer.

## 2026-07-04 - Guest-to-Host DoS via Unbounded Process Creation
**Vulnerability:** Unbounded creation of `KProcess` entities by the guest application could exhaust host resources, leading to a potential Denial of Service (DoS).
**Learning:** Proper active process tracking within the `Horizon` kernel must accurately account for process destruction using robust resource lifecycle management (e.g., custom `std::shared_ptr` deleters) to ensure limits enforce security without causing permanent lockouts.
**Prevention:** Enforced a hard limit (e.g., 64) on maximum concurrent `KProcess` allocation with active counting managed through RAII/custom deleters on destruction.
