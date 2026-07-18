## 2024-06-30 - Guest-to-Host DoS via Unbounded Resources
**Vulnerability:** Unbounded thread creation in guest applications can exhaust host emulator resources (Memory/CPU), leading to a Denial of Service (DoS).
**Learning:** Emulators are inherently boundary layers. Trusting guest applications to behave reasonably without enforcing limits directly opens the host system up to resource exhaustion attacks.
**Prevention:** Always enforce hard limits on guest-allocated resources (threads, memory, handles) within the HLE/kernel translation layer.

## 2024-07-18 - Guest-to-Host DoS via Process Exhaustion
**Vulnerability:** Unbounded KProcess creation in the Horizon OS Kernel can exhaust host system memory, leading to a Denial of Service (DoS).
**Learning:** Hard resource limits on active allocations must account for destruction to prevent permanent resource lockouts.
**Prevention:** Use atomic tracking (`fetch_add` to increment before check, `fetch_sub` to revert if exceeded) wrapped in `std::shared_ptr<std::atomic<T>>` to safely manage the atomic counter's lifetime, alongside custom deleters to capture the counter by value and decrement upon resource destruction. Wrap raw resource allocation with try-catch block to handle allocation failures correctly before wrapping it inside `std::shared_ptr`.
