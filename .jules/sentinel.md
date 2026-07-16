## 2024-06-30 - Guest-to-Host DoS via Unbounded Resources
**Vulnerability:** Unbounded thread creation in guest applications can exhaust host emulator resources (Memory/CPU), leading to a Denial of Service (DoS).
**Learning:** Emulators are inherently boundary layers. Trusting guest applications to behave reasonably without enforcing limits directly opens the host system up to resource exhaustion attacks.
**Prevention:** Always enforce hard limits on guest-allocated resources (threads, memory, handles) within the HLE/kernel translation layer.

## 2024-07-16 - Guest-to-Host DoS via Unbounded Process Creation
**Vulnerability:** Unbounded process creation (KProcess) in the Horizon OS Kernel emulation can exhaust host emulator resources, leading to a Denial of Service (DoS) and potential memory leaks if not tracked correctly across lifetimes.
**Learning:** Object tracking using simple member variables or weak references across boundaries (like from Kernel to Process) is unsafe if the Process outlives the Kernel. TOCTOU vulnerabilities can also occur during concurrent resource allocation.
**Prevention:** 1. Enforce hard limits on guest-allocated processes using thread-safe counters. 2. Prevent TOCTOU issues by using atomic `fetch_add` to increment before check, reverting on failure. 3. Ensure memory safety in long-lived resources by wrapping tracking counters in `std::shared_ptr<std::atomic<T>>` and passing them to custom deleters by value, guaranteeing the counter outlives any active processes.
