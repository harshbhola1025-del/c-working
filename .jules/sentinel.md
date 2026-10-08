## 2024-06-30 - Guest-to-Host DoS via Unbounded Resources
**Vulnerability:** Unbounded thread creation in guest applications can exhaust host emulator resources (Memory/CPU), leading to a Denial of Service (DoS).
**Learning:** Emulators are inherently boundary layers. Trusting guest applications to behave reasonably without enforcing limits directly opens the host system up to resource exhaustion attacks.
**Prevention:** Always enforce hard limits on guest-allocated resources (threads, memory, handles) within the HLE/kernel translation layer.
## 2024-07-01 - Guest-to-Host DoS via Unbounded Processes
**Vulnerability:** Unbounded process creation allows the guest environment to exhaust host emulator resources, leading to Denial of Service (DoS).
**Learning:** Using atomic checks to limit resources is vulnerable to TOCTOU (Time-of-Check to Time-of-Use) attacks if checking (`load`) and mutating (`increment`) are not single operations. Resource tracking tied to object lifecycles using `std::shared_ptr` custom deleters must safely capture the atomic counter via a `std::shared_ptr<std::atomic<T>>` to prevent use-after-free vulnerabilities.
**Prevention:** Track resources using `fetch_add` to secure limits against TOCTOU vulnerabilities, wrap raw allocations in `try/catch` to revert increments correctly on allocation failure, and capture wrapped atomic variables by value in deleters so resource tracking counters safely outlive kernel instances.
