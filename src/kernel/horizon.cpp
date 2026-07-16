#include "kernel/horizon.hpp"
#include <iostream>

namespace Kernel {

Horizon::Horizon() = default;
Horizon::~Horizon() = default;

void Horizon::Initialize() {
    std::cout << "[Horizon] Initializing Horizon OS Kernel..." << std::endl;
}

std::shared_ptr<KProcess> Horizon::CreateProcess(const std::string& name) {
    // SECURITY: Limit active processes to prevent Guest-to-Host DoS
    if (m_active_processes->fetch_add(1, std::memory_order_relaxed) >= MAX_PROCESSES) {
        m_active_processes->fetch_sub(1, std::memory_order_relaxed);
        std::cerr << "[Horizon] Security limit reached: Cannot create more than " << MAX_PROCESSES << " processes." << std::endl;
        return nullptr;
    }

    KProcess* raw_process = nullptr;
    try {
        raw_process = new KProcess(m_next_process_id++, name);
    } catch (...) {
        m_active_processes->fetch_sub(1, std::memory_order_relaxed);
        throw;
    }

    auto active_procs = m_active_processes;
    auto process = std::shared_ptr<KProcess>(raw_process, [active_procs](KProcess* p) {
        delete p;
        active_procs->fetch_sub(1, std::memory_order_relaxed);
    });

    process->Initialize();
    return process;
}

} // namespace Kernel
