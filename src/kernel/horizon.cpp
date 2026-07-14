#include "kernel/horizon.hpp"
#include <iostream>

namespace Kernel {

Horizon::Horizon() = default;
Horizon::~Horizon() = default;

void Horizon::Initialize() {
    std::cout << "[Horizon] Initializing Horizon OS Kernel..." << std::endl;
}

std::shared_ptr<KProcess> Horizon::CreateProcess(const std::string& name) {
    // SECURITY: Limit process creation to prevent Guest-to-Host DoS via resource exhaustion.
    // Use atomic fetch_add to prevent TOCTOU race conditions.
    if (m_active_processes->fetch_add(1) >= MAX_PROCESSES) {
        m_active_processes->fetch_sub(1);
        std::cerr << "[Horizon] Security limit reached: Cannot create more than " << MAX_PROCESSES << " processes" << std::endl;
        return nullptr;
    }

    auto counter = m_active_processes;
    KProcess* raw_process = nullptr;
    try {
        raw_process = new KProcess(m_next_process_id++, name);
    } catch (...) {
        counter->fetch_sub(1);
        throw;
    }

    // Custom deleter ensures process counter is decremented upon destruction
    std::shared_ptr<KProcess> process(raw_process, [counter](KProcess* p) {
        delete p;
        counter->fetch_sub(1);
    });

    process->Initialize();
    return process;
}

} // namespace Kernel
