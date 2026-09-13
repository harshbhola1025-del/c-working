## 2024-06-30 - Guest-to-Host DoS via Unbounded Resources
**Vulnerability:** Unbounded thread creation in guest applications can exhaust host emulator resources (Memory/CPU), leading to a Denial of Service (DoS).
**Learning:** Emulators are inherently boundary layers. Trusting guest applications to behave reasonably without enforcing limits directly opens the host system up to resource exhaustion attacks.
**Prevention:** Always enforce hard limits on guest-allocated resources (threads, memory, handles) within the HLE/kernel translation layer.

## 2024-10-27 - TOCTOU and Resource Tracking Issues in KProcess Creation
**Vulnerability:** Guest applications could potentially exhaust host resources by exploiting Time-of-Check to Time-of-Use (TOCTOU) conditions during `KProcess` creation. Additionally, tracking resources manually without tying them safely to the object's lifecycle leads to potential use-after-free conditions.
**Learning:** Checking resource limits and subsequently incrementing tracked counters must be performed atomically. Resource tracking variables used within custom deleters (`std::shared_ptr`) must outlive the instances they manage, usually achieved by encapsulating the tracking counter itself in a `std::shared_ptr` and capturing it by value. Finally, raw object allocations must be wrapped in `try-catch` blocks and manual decrement logic should exist to handle allocation failures before the object becomes managed.
**Prevention:** Use atomic operations (`fetch_add`) to safely implement limits and prevent TOCTOU race conditions. Wrap shared atomic tracking counters in a `std::shared_ptr<std::atomic<T>>` for custom deleters to capture by value.
