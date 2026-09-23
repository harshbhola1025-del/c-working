## 2024-06-30 - Guest-to-Host DoS via Unbounded Resources
**Vulnerability:** Unbounded thread creation in guest applications can exhaust host emulator resources (Memory/CPU), leading to a Denial of Service (DoS).
**Learning:** Emulators are inherently boundary layers. Trusting guest applications to behave reasonably without enforcing limits directly opens the host system up to resource exhaustion attacks.
**Prevention:** Always enforce hard limits on guest-allocated resources (threads, memory, handles) within the HLE/kernel translation layer.

## 2024-07-02 - Safe Resource Limit Enforcement in Kernel
**Vulnerability:** Guest-to-Host DoS via Process Exhaustion (unbounded KProcess creation in Horizon kernel).
**Learning:** When enforcing limits via atomic counters tied to object lifecycles (like `KProcess`), you must prevent TOCTOU races by using `fetch_add` before allocation, and avoid use-after-free bugs by capturing the atomic counter within a `std::shared_ptr` custom deleter, ensuring the counter outlives the object.
**Prevention:** Increment atomic counters before allocating resources and implement custom deleters in `std::shared_ptr` to decrement them safely during destruction.
