## 2024-06-30 - Guest-to-Host DoS via Unbounded Resources
**Vulnerability:** Unbounded thread creation in guest applications can exhaust host emulator resources (Memory/CPU), leading to a Denial of Service (DoS).
**Learning:** Emulators are inherently boundary layers. Trusting guest applications to behave reasonably without enforcing limits directly opens the host system up to resource exhaustion attacks.
**Prevention:** Always enforce hard limits on guest-allocated resources (threads, memory, handles) within the HLE/kernel translation layer.

## 2024-06-30 - Guest-to-Host DoS via Unbounded KProcess Creation
**Vulnerability:** Unbounded creation of `KProcess` objects in the Horizon kernel emulation could lead to memory exhaustion and Host DoS. Moreover, safely tracking active objects with an atomic counter requires avoiding Time-of-Check to Time-of-Use (TOCTOU) races and handling `std::shared_ptr` destruction safely.
**Learning:** When enforcing limits, atomic `fetch_add` should be used before allocation to prevent TOCTOU races, instead of doing `load` and then `fetch_add`. For safely decrementing resources when objects are destructed, `std::shared_ptr` custom deleters must capture shared state by value (e.g., `std::shared_ptr<std::atomic<T>>`) rather than by reference or capturing `this`, which avoids use-after-free vulnerabilities. Also, carefully wrap raw allocation in `try-catch` to cleanly handle allocation failures.
**Prevention:** Enforce a hard limit on `KProcess` allocations using a shared atomic counter, incrementing before allocation via `fetch_add`, and safely decrementing using a `std::shared_ptr` custom deleter that captures the atomic counter by value.
