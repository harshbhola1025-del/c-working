#pragma once

#include <cstdint>

namespace Kernel {

/**
 * Supervisor Call (SVC) Handler
 *
 * Horizon OS uses SVC instructions to allow user-mode applications
 * to request services from the kernel. This acts as the HLE
 * boundary between the emulated guest and the emulator host.
 */
class SvcHandler {
public:
    SvcHandler();
    ~SvcHandler();

    // Dispatches an SVC call based on the SVC ID (usually passed in immediate of SVC instruction)
    // Register states would be passed here (e.g. x0-x7 for args)
    void CallSvc(uint32_t svc_id);

private:
    void SvcSetHeapSize();
    void SvcSetMemoryPermission();
    void SvcSetMemoryAttribute();
    void SvcMapMemory();
    void SvcUnmapMemory();
    void SvcQueryMemory();
    void SvcExitProcess();
    void SvcCreateThread();
    void SvcStartThread();
    void SvcExitThread();
    void SvcSleepThread();
    void SvcGetThreadId();
    void SvcCloseHandle();
    void SvcWaitSynchronization();
    void SvcConnectToNamedPort();
    void SvcSendSyncRequest();
    void SvcGetProcessId();

    // ... many more SVCs
};

} // namespace Kernel
