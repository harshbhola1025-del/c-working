#pragma once

#include "kernel/kprocess.hpp"
#include "kernel/svc_handler.hpp"
#include <memory>
#include <atomic>

namespace Kernel {

/**
 * Represents the global state of the Horizon OS Kernel.
 */
class Horizon {
public:
    Horizon();
    ~Horizon();

    void Initialize();

    std::shared_ptr<KProcess> CreateProcess(const std::string& name);

    SvcHandler& GetSvcHandler() { return m_svc_handler; }

private:
    uint64_t m_next_process_id = 1;
    SvcHandler m_svc_handler;

    // SECURITY: Limit process creation to prevent Guest-to-Host DoS via resource exhaustion
    static constexpr size_t MAX_PROCESSES = 256;
    std::shared_ptr<std::atomic<size_t>> m_process_count;

    // Lists of processes, handles, shared memory, scheduler state, etc.
};

} // namespace Kernel
