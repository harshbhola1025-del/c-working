#pragma once

#include "kernel/kthread.hpp"
#include <cstdint>
#include <vector>
#include <memory>
#include <string>

namespace Kernel {

class KProcess : public std::enable_shared_from_this<KProcess> {
public:
    KProcess(uint64_t process_id, const std::string& name);
    ~KProcess();

    void Initialize();
    std::shared_ptr<KThread> CreateThread(uint64_t entry_point);

    uint64_t GetProcessId() const { return m_process_id; }
    const std::string& GetName() const { return m_name; }

private:
    uint64_t m_process_id;
    std::string m_name;
    std::vector<std::shared_ptr<KThread>> m_threads;

    // In a real implementation, this would hold page tables, capabilities (NPDM),
    // handle tables for IPC, memory regions, etc.
};

} // namespace Kernel
