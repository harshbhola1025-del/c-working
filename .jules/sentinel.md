## 2024-06-30 - Guest-to-Host DoS via Unbounded Resources
**Vulnerability:** Unbounded thread creation in guest applications can exhaust host emulator resources (Memory/CPU), leading to a Denial of Service (DoS).
**Learning:** Emulators are inherently boundary layers. Trusting guest applications to behave reasonably without enforcing limits directly opens the host system up to resource exhaustion attacks.
**Prevention:** Always enforce hard limits on guest-allocated resources (threads, memory, handles) within the HLE/kernel translation layer.

## 2024-09-12 - Guest-to-Host DoS via Process Exhaustion and Use-After-Free
**Vulnerability:** Unbounded process creation allows guest applications to exhaust host resources. Incorrectly tracking these resources using custom deleters with `this` captures can result in Use-After-Free (UAF) vulnerabilities if the resource outlives its tracking object. Furthermore, TOC-TOU race conditions can happen when tracking limits.
**Learning:** Atomic limits must be checked and managed via atomic operators like `fetch_add`/`fetch_sub` to avoid TOC-TOU vulnerabilities. When implementing custom deleters for resources that might outlive the scope that tracks them, passing a shared atomic counter by value prevents UAF vulnerabilities. Wrapping object allocation inside a try/catch prevents tracking leaks in the event of `std::bad_alloc`.
**Prevention:** Track limits properly using atomics to prevent TOCTOU. Wrap tracking variables in `std::shared_ptr` to avoid UAF in custom deleters.
