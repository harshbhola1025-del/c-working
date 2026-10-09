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
    // Lists of processes, handles, shared memory, scheduler state, etc.

    // SECURITY: Track active processes to prevent DoS via unbounded process creation.
    std::shared_ptr<std::atomic<uint32_t>> m_active_process_count;
    static constexpr uint32_t MAX_PROCESSES = 64;
};

} // namespace Kernel
