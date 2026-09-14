## 2024-06-30 - Guest-to-Host DoS via Unbounded Resources
**Vulnerability:** Unbounded thread creation in guest applications can exhaust host emulator resources (Memory/CPU), leading to a Denial of Service (DoS).
**Learning:** Emulators are inherently boundary layers. Trusting guest applications to behave reasonably without enforcing limits directly opens the host system up to resource exhaustion attacks.
**Prevention:** Always enforce hard limits on guest-allocated resources (threads, memory, handles) within the HLE/kernel translation layer.

## 2024-09-14 - Guest-to-Host DoS via Unbounded KProcess Creation
**Vulnerability:** Unbounded creation of kernel processes (KProcess) in the emulator allows guest applications to exhaust host resources.
**Learning:** Enforcing global limits on heavy guest resources is vital. We need proper reference counting or atomic tracking that survives object destruction cleanly without use-after-free scenarios.
**Prevention:** Apply a global hard limit on KProcess allocation in the Horizon kernel. Use an atomic counter safely captured inside a shared_ptr custom deleter.
