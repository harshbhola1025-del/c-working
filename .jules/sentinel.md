## 2024-06-30 - Guest-to-Host DoS via Unbounded Resources
**Vulnerability:** Unbounded thread creation in guest applications can exhaust host emulator resources (Memory/CPU), leading to a Denial of Service (DoS).
**Learning:** Emulators are inherently boundary layers. Trusting guest applications to behave reasonably without enforcing limits directly opens the host system up to resource exhaustion attacks.
**Prevention:** Always enforce hard limits on guest-allocated resources (threads, memory, handles) within the HLE/kernel translation layer.
## 2024-10-27 - Process Exhaustion DoS and Safe Resource Limits
**Vulnerability:** Unbounded creation of processes can exhaust kernel resources, causing a DoS.
**Learning:** Hard limits must track resource lifecycles accurately. TOCTOU issues occur if checking and incrementing are separate. Custom deleters for resource tracking risk use-after-free if they reference the parent manager instead of holding a shared reference to the counter itself.
**Prevention:** Use atomic fetch_add/sub for TOCTOU-safe limits. Capture counters via `std::shared_ptr<std::atomic<T>>` in custom deleters.
