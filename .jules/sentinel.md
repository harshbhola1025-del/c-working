## 2024-06-30 - Guest-to-Host DoS via Unbounded Resources
**Vulnerability:** Unbounded thread creation in guest applications can exhaust host emulator resources (Memory/CPU), leading to a Denial of Service (DoS).
**Learning:** Emulators are inherently boundary layers. Trusting guest applications to behave reasonably without enforcing limits directly opens the host system up to resource exhaustion attacks.
**Prevention:** Always enforce hard limits on guest-allocated resources (threads, memory, handles) within the HLE/kernel translation layer.
## 2026-07-06 - Resource Exhaustion in Process Creation
**Vulnerability:** Guest-to-Host DoS via resource exhaustion in `Horizon::CreateProcess`. Missing limits on the number of `KProcess` instances allowed the emulator's memory and state to be exhausted.
**Learning:** When enforcing limits with custom deleters using `std::shared_ptr`, capturing instance members (like `this`) in the deleter can cause a use-after-free if the instance outlives the kernel. Wrapping the tracking counter in a `std::shared_ptr<std::atomic<T>>` and capturing it by value inside the lambda avoids use-after-free. Furthermore, to prevent Time-of-Check to Time-of-Use (TOCTOU) conditions, `fetch_add` should be executed *before* validating against the limit.
**Prevention:** Always set strict limits on resource allocations (e.g., active process counts) and ensure lifecycle safety of tracking mechanisms by dynamically allocating atomic variables with ownership shared by the tracking site and the cleanup mechanism.
