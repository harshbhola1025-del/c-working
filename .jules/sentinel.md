## 2024-06-30 - Guest-to-Host DoS via Unbounded Resources
**Vulnerability:** Unbounded thread creation in guest applications can exhaust host emulator resources (Memory/CPU), leading to a Denial of Service (DoS).
**Learning:** Emulators are inherently boundary layers. Trusting guest applications to behave reasonably without enforcing limits directly opens the host system up to resource exhaustion attacks.
**Prevention:** Always enforce hard limits on guest-allocated resources (threads, memory, handles) within the HLE/kernel translation layer.
## 2024-11-20 - Guest-to-Host DoS via Unbounded KProcess Creation
**Vulnerability:** Guest applications can exhaust host emulator resources by creating an unbounded number of processes, leading to a Denial of Service (DoS).
**Learning:** Process limits must be strictly tracked. When using custom deleters to track limits, capture an atomic counter via `std::shared_ptr` to prevent use-after-free. Always increment limits before allocation (`fetch_add`) to avoid TOCTOU races, and revert on allocation failure by wrapping the raw `new` in a try-catch.
**Prevention:** Enforce hard limits on process creation using an atomic counter. Implement `fetch_add` before allocation to prevent TOCTOU, revert on failure, and decrement on destruction using a `std::shared_ptr` custom deleter capturing the atomic counter.
