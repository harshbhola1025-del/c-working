## 2024-06-30 - Guest-to-Host DoS via Unbounded Resources
**Vulnerability:** Unbounded thread creation in guest applications can exhaust host emulator resources (Memory/CPU), leading to a Denial of Service (DoS).
**Learning:** Emulators are inherently boundary layers. Trusting guest applications to behave reasonably without enforcing limits directly opens the host system up to resource exhaustion attacks.
**Prevention:** Always enforce hard limits on guest-allocated resources (threads, memory, handles) within the HLE/kernel translation layer.

## 2024-10-01 - Guest-to-Host DoS via Unbounded Process Creation
**Vulnerability:** Unbounded process creation in guest applications can exhaust host emulator resources, leading to a Denial of Service (DoS).
**Learning:** Similar to thread creation, process creation must be strictly bounded in the HLE kernel translation layer to prevent guest applications from maliciously exhausting host resources. Furthermore, when implementing these bounds, the atomic state tracking must outlive instances to avoid use-after-free vulnerabilities.
**Prevention:** Always enforce hard limits on guest-allocated processes within the HLE/kernel translation layer using safe atomic state tracking.
