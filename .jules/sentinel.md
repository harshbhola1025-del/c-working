## 2024-06-30 - Guest-to-Host DoS via Unbounded Resources
**Vulnerability:** Unbounded thread creation in guest applications can exhaust host emulator resources (Memory/CPU), leading to a Denial of Service (DoS).
**Learning:** Emulators are inherently boundary layers. Trusting guest applications to behave reasonably without enforcing limits directly opens the host system up to resource exhaustion attacks.
**Prevention:** Always enforce hard limits on guest-allocated resources (threads, memory, handles) within the HLE/kernel translation layer.

## 2024-05-24 - Guest-to-Host DoS via KProcess Resource Exhaustion
**Vulnerability:** Guest-to-Host DoS attack could occur via unbounded creation of `KProcess` instances in the Horizon kernel, leading to resource exhaustion.
**Learning:** Implemented TOCTOU-safe atomic tracking using `fetch_add` and reverting with `fetch_sub`. Used a `std::shared_ptr` custom deleter that captures an atomic counter pointer (`std::shared_ptr<std::atomic<size_t>>`) by value to safely outlive the kernel and avoid use-after-free. Wrapped allocation in a `try-catch` to decrement the tracker if object allocation fails.
**Prevention:** Enforce hard limits on process creation in the Horizon kernel, ensuring the limits account for proper object destruction and handle allocation failures gracefully.
