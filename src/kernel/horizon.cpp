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
    if (m_active_processes->fetch_add(1) >= 64) {
        m_active_processes->fetch_sub(1);
        std::cerr << "[Horizon] Security limit reached: Cannot create more than 64 processes." << std::endl;
        return nullptr;
    }

    auto active_count = m_active_processes;
    KProcess* raw_process = nullptr;
    try {
        raw_process = new KProcess(m_next_process_id++, name);
    } catch (...) {
        active_count->fetch_sub(1);
        throw;
    }

    auto process = std::shared_ptr<KProcess>(raw_process, [active_count](KProcess* p) {
        delete p;
        active_count->fetch_sub(1);
    });

    process->Initialize();
    return process;
}

} // namespace Kernel
