## 2024-06-30 - Guest-to-Host DoS via Unbounded Resources
**Vulnerability:** Unbounded thread creation in guest applications can exhaust host emulator resources (Memory/CPU), leading to a Denial of Service (DoS).
**Learning:** Emulators are inherently boundary layers. Trusting guest applications to behave reasonably without enforcing limits directly opens the host system up to resource exhaustion attacks.
**Prevention:** Always enforce hard limits on guest-allocated resources (threads, memory, handles) within the HLE/kernel translation layer.
## 2024-05-19 - [Guest-to-Host DoS Mitigation in Horizon Kernel]
**Vulnerability:** Guest-to-Host DoS via resource exhaustion due to unlimited `KProcess` creation.
**Learning:** Hard limits on resource creation (e.g., processes, threads) must be implemented and properly decrement on destruction. When using custom deleters with `std::shared_ptr` to decrement counts, a `std::shared_ptr<std::atomic<T>>` captured by value must be used to ensure the counter safely outlives the parent class instances, preventing use-after-free vulnerabilities.
**Prevention:** Implement atomic counters and limits for all guest-allocated resources in the HLE/kernel translation layer, correctly handling TOCTOU race conditions and ensuring deleters decrement appropriately while safely capturing necessary state.
