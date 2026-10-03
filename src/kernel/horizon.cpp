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
    // Use atomic fetch_add to prevent Time-of-Check to Time-of-Use (TOCTOU) vulnerabilities.
    if (m_active_process_count->fetch_add(1) >= MAX_PROCESSES) {
        m_active_process_count->fetch_sub(1);
        std::cerr << "[Horizon] Security limit reached: Cannot create more than " << MAX_PROCESSES << " processes." << std::endl;
        return nullptr;
    }

    // Wrap raw allocation in try-catch to properly decrement if KProcess constructor throws
    KProcess* raw_process = nullptr;
    try {
        raw_process = new KProcess(m_next_process_id++, name);
    } catch (...) {
        m_active_process_count->fetch_sub(1);
        throw;
    }

    // Capture the atomic counter by value in the custom deleter via shared_ptr to prevent UAF
    auto count_ptr = m_active_process_count;
    auto process = std::shared_ptr<KProcess>(raw_process, [count_ptr](KProcess* p) {
        count_ptr->fetch_sub(1);
        delete p;
    });

    process->Initialize();
    return process;
}

} // namespace Kernel
