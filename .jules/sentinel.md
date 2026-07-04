## 2024-06-30 - Guest-to-Host DoS via Unbounded Resources
**Vulnerability:** Unbounded thread creation in guest applications can exhaust host emulator resources (Memory/CPU), leading to a Denial of Service (DoS).
**Learning:** Emulators are inherently boundary layers. Trusting guest applications to behave reasonably without enforcing limits directly opens the host system up to resource exhaustion attacks.
**Prevention:** Always enforce hard limits on guest-allocated resources (threads, memory, handles) within the HLE/kernel translation layer.

## 2024-07-04 - Guest-to-Host DoS via Unbounded Resources in Peripherals
**Vulnerability:** Unbounded resource allocations such as excessive process creation in the Horizon OS or arbitrarily large GPU command lists can exhaust host memory and CPU, leading to Denial of Service (DoS).
**Learning:** Security limits in an emulator must extend beyond just threads. The HLE kernel translation layer must govern all system entities (e.g., processes), and hardware abstractions (like the Maxwell3D GPU) must enforce reasonable boundaries on input command lists.
**Prevention:** Enforce strict hard limits on all dynamically allocated resources and unbounded inputs from the guest, spanning from kernel structures to peripheral operations like video command processing.
