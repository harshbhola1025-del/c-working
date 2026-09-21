## 2024-06-30 - Guest-to-Host DoS via Unbounded Resources
**Vulnerability:** Unbounded thread creation in guest applications can exhaust host emulator resources (Memory/CPU), leading to a Denial of Service (DoS).
**Learning:** Emulators are inherently boundary layers. Trusting guest applications to behave reasonably without enforcing limits directly opens the host system up to resource exhaustion attacks.
**Prevention:** Always enforce hard limits on guest-allocated resources (threads, memory, handles) within the HLE/kernel translation layer.

## 2024-09-21 - Guest-to-Host DoS via Process and Command List Exhaustion
**Vulnerability:** Guest applications can exhaust host emulator resources by creating an unlimited number of processes or submitting oversized command lists to the Vulkan backend, leading to a Denial of Service (DoS).
**Learning:** Proper bounds checking and atomic limits must be applied across all subsystems, and resources monitored via `std::shared_ptr` custom deleters must safely capture the atomic counter by value.
**Prevention:** Hard limits were implemented for `KProcess` creation (64 maximum) using `fetch_add` to prevent TOCTOU issues, and the Maxwell command buffer list size was clamped to 65536 in `ProcessCommandList`.
