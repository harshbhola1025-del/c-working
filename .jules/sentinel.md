## 2024-06-30 - Guest-to-Host DoS via Unbounded Resources
**Vulnerability:** Unbounded thread creation in guest applications can exhaust host emulator resources (Memory/CPU), leading to a Denial of Service (DoS).
**Learning:** Emulators are inherently boundary layers. Trusting guest applications to behave reasonably without enforcing limits directly opens the host system up to resource exhaustion attacks.
**Prevention:** Always enforce hard limits on guest-allocated resources (threads, memory, handles) within the HLE/kernel translation layer.
## 2024-09-16 - Guest-to-Host DoS via Process Exhaustion
**Vulnerability:** Unbounded process creation in guest applications could exhaust host resources, causing a Denial of Service.
**Learning:** Hard limits on active processes using atomic counters must be paired with custom deleters capturing the counter by value. A simple raw pointer or `this` reference for decrementing might cause use-after-free if `KProcess` outlives `Horizon`.
**Prevention:** Implement limits safely with `std::shared_ptr<std::atomic<size_t>>` counter captured by value in `std::shared_ptr` custom deleters to handle process lifecycle dynamically.
