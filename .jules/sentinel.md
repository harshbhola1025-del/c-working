## 2024-06-30 - Guest-to-Host DoS via Unbounded Resources
**Vulnerability:** Unbounded thread creation in guest applications can exhaust host emulator resources (Memory/CPU), leading to a Denial of Service (DoS).
**Learning:** Emulators are inherently boundary layers. Trusting guest applications to behave reasonably without enforcing limits directly opens the host system up to resource exhaustion attacks.
**Prevention:** Always enforce hard limits on guest-allocated resources (threads, memory, handles) within the HLE/kernel translation layer.

## 2024-07-08 - Counter Underflow Risk During std::shared_ptr Throw
**Vulnerability:** When a custom deleter uses a counter variable (e.g. tracking active processes), incrementing it after a `std::shared_ptr` fails to allocate its control block causes the deleter to execute without an associated increment. This leads to an underflow, potentially exposing an integer overflow in the counter and rendering the limit checks ineffective.
**Learning:** `std::shared_ptr`'s standard guarantees mean its custom deleter will be unconditionally called if its constructor throws (e.g. `std::bad_alloc`). If a process limit counter is used and it's decremented inside the custom deleter, the counter MUST be incremented before the `std::shared_ptr` constructor is called. Furthermore, custom deleters must not capture `this` or other instance-bound references if they could outlive the kernel context.
**Prevention:** Increment tracking counters *before* constructing `std::shared_ptr` instances that decrement them in their custom deleters. Use isolated standard library shared pointers to track counts across deleters instead of capturing context pointers to prevent use-after-free.
