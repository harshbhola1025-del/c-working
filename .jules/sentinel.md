## 2024-06-30 - Guest-to-Host DoS via Unbounded Resources
**Vulnerability:** Unbounded thread creation in guest applications can exhaust host emulator resources (Memory/CPU), leading to a Denial of Service (DoS).
**Learning:** Emulators are inherently boundary layers. Trusting guest applications to behave reasonably without enforcing limits directly opens the host system up to resource exhaustion attacks.
**Prevention:** Always enforce hard limits on guest-allocated resources (threads, memory, handles) within the HLE/kernel translation layer.
## 2024-10-09 - Guest-to-Host DoS via Unbounded Process Creation
**Vulnerability:** Unbounded process creation allows guest applications to exhaust host resources by spamming the `CreateProcess` kernel call.
**Learning:** Using atomic counters with `std::shared_ptr` custom deleters is a safe way to track limits on objects that outlive the creator, but TOCTOU conditions must be avoided using `fetch_add`/`fetch_sub`.
**Prevention:** Hard limits must be placed on process creation in the Horizon kernel, incrementing counts atomically before allocation, and decrementing safely on deletion.
