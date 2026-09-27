#include "kernel/horizon.hpp"
#include <iostream>

namespace Kernel {

Horizon::Horizon() : m_active_processes(std::make_shared<std::atomic<uint32_t>>(0)) {}
Horizon::~Horizon() = default;

void Horizon::Initialize() {
    std::cout << "[Horizon] Initializing Horizon OS Kernel..." << std::endl;
}

std::shared_ptr<KProcess> Horizon::CreateProcess(const std::string& name) {
    // SECURITY: Limit process creation to prevent Guest-to-Host DoS via resource exhaustion.
    // Use TOCTOU-safe increment before checking/allocation.
    if (m_active_processes->fetch_add(1) >= MAX_PROCESSES) {
        m_active_processes->fetch_sub(1);
        std::cerr << "[Horizon] Security limit reached: Cannot create more than " << MAX_PROCESSES << " processes." << std::endl;
        return nullptr;
    }

    KProcess* raw_process = nullptr;
    try {
        raw_process = new KProcess(m_next_process_id++, name);
    } catch (...) {
        m_active_processes->fetch_sub(1);
        throw;
    }

    // Capture the counter securely to prevent use-after-free
    auto active_procs = m_active_processes;
    std::shared_ptr<KProcess> process(raw_process, [active_procs](KProcess* p) {
        delete p;
        active_procs->fetch_sub(1);
    });

    process->Initialize();
    return process;
}

} // namespace Kernel
