#include "kernel/horizon.hpp"
#include <iostream>
#include <stdexcept>

namespace Kernel {

Horizon::Horizon() = default;
Horizon::~Horizon() = default;

void Horizon::Initialize() {
    std::cout << "[Horizon] Initializing Horizon OS Kernel..." << std::endl;
}

std::shared_ptr<KProcess> Horizon::CreateProcess(const std::string& name) {
    // SECURITY: Prevent TOCTOU race conditions by using atomic fetch_add before checking the limit
    uint32_t current_processes = m_active_processes->fetch_add(1, std::memory_order_acquire);
    if (current_processes >= MAX_PROCESSES) {
        m_active_processes->fetch_sub(1, std::memory_order_release);
        throw std::runtime_error("Maximum process limit reached");
    }

    KProcess* raw_process = nullptr;
    try {
        raw_process = new KProcess(m_next_process_id++, name);
    } catch (...) {
        m_active_processes->fetch_sub(1, std::memory_order_release);
        throw;
    }

    // SECURITY: Safely track resources with custom deleter capturing atomic counter by value
    auto active_processes = m_active_processes;
    auto process = std::shared_ptr<KProcess>(raw_process, [active_processes](KProcess* p) {
        delete p;
        active_processes->fetch_sub(1, std::memory_order_release);
    });

    process->Initialize();
    return process;
}

} // namespace Kernel
