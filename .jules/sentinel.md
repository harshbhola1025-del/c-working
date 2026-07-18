## 2024-06-30 - Guest-to-Host DoS via Unbounded Resources
**Vulnerability:** Unbounded thread creation in guest applications can exhaust host emulator resources (Memory/CPU), leading to a Denial of Service (DoS).
**Learning:** Emulators are inherently boundary layers. Trusting guest applications to behave reasonably without enforcing limits directly opens the host system up to resource exhaustion attacks.
**Prevention:** Always enforce hard limits on guest-allocated resources (threads, memory, handles) within the HLE/kernel translation layer.

## 2024-07-18 - Resource Tracking Safety via Custom Deleters
**Vulnerability:** Tracking process or thread lifecycle counts via instances/references passed to `std::shared_ptr` custom deleters can cause use-after-free vulnerabilities if the referenced object is destroyed before the resource.
**Learning:** Guest processes could theoretically outlive the translation layer objects tracking them during shutdown sequences or bad state, meaning referencing kernel class members for lifecycle tracking in deleters is dangerous.
**Prevention:** To safely track resources with `std::shared_ptr` custom deleters, wrap the atomic tracking counter in a `std::shared_ptr<std::atomic<T>>` and capture it by value in the deleter so that the counter safely outlives the parent class instances.
