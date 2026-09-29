## 2024-06-30 - Guest-to-Host DoS via Unbounded Resources
**Vulnerability:** Unbounded thread creation in guest applications can exhaust host emulator resources (Memory/CPU), leading to a Denial of Service (DoS).
**Learning:** Emulators are inherently boundary layers. Trusting guest applications to behave reasonably without enforcing limits directly opens the host system up to resource exhaustion attacks.
**Prevention:** Always enforce hard limits on guest-allocated resources (threads, memory, handles) within the HLE/kernel translation layer.
## 2024-07-15 - Prevent TOCTOU and Use-After-Free in Emulator Resource Tracking
**Vulnerability:** Unbounded process creation allows Guest-to-Host DoS. Enforcing limits incorrectly can lead to TOCTOU race conditions or Use-After-Free if processes outlive the kernel instance.
**Learning:** Using atomic `fetch_add` before checking prevents TOCTOU. Wrapping atomic counters in `std::shared_ptr` and capturing by value in custom deleters prevents Use-After-Free vulnerabilities when object lifecycles are decoupled.
**Prevention:** Use atomic pre-increment for resource limits. For tracked resources with custom deleters, ensure tracking objects outlive the parent structure using shared ownership models.
