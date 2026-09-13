## 2024-06-30 - Guest-to-Host DoS via Unbounded Resources
**Vulnerability:** Unbounded thread creation in guest applications can exhaust host emulator resources (Memory/CPU), leading to a Denial of Service (DoS).
**Learning:** Emulators are inherently boundary layers. Trusting guest applications to behave reasonably without enforcing limits directly opens the host system up to resource exhaustion attacks.
**Prevention:** Always enforce hard limits on guest-allocated resources (threads, memory, handles) within the HLE/kernel translation layer.
## 2024-05-24 - Unbounded Kernel Process Creation
**Vulnerability:** The kernel allowed the creation of an unlimited number of processes (`Horizon::CreateProcess`), leading to a potential Guest-to-Host DoS via memory/resource exhaustion.
**Learning:** High-level kernel emulators must implement explicit tracking and hard limits on guest resources (like processes and threads). When tracking these active objects with `std::shared_ptr` custom deleters, the reference-counted tracker itself (`m_process_count`) needs to outlive the kernel instance, hence the `std::shared_ptr<std::atomic<T>>` design. Furthermore, atomic `fetch_add` should be used instead of a `load()` / increment combo to avoid TOCTOU race conditions when allocating limits.
**Prevention:** Always enforce bounded tracking for dynamic guest kernel objects, ensuring TOCTOU safety via atomics, and encapsulate limit trackers in shared memory for safely outliving parent context in custom deleters.
