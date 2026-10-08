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
    // Use fetch_add to prevent TOCTOU race conditions.
    uint32_t current_processes = m_active_processes->fetch_add(1, std::memory_order_relaxed);
    if (current_processes >= MAX_PROCESSES) {
        m_active_processes->fetch_sub(1, std::memory_order_relaxed);
        std::cerr << "[Horizon] Security limit reached: Cannot create more than " << MAX_PROCESSES << " processes" << std::endl;
        return nullptr;
    }

    KProcess* raw_process = nullptr;
    try {
        raw_process = new KProcess(m_next_process_id++, name);
    } catch (...) {
        m_active_processes->fetch_sub(1, std::memory_order_relaxed);
        throw;
    }

    // Capture the shared atomic counter by value to avoid use-after-free if Horizon outlives KProcess.
    auto atomic_counter = m_active_processes;
    auto deleter = [atomic_counter](KProcess* p) {
        delete p;
        atomic_counter->fetch_sub(1, std::memory_order_relaxed);
    };

    std::shared_ptr<KProcess> process(raw_process, deleter);
    process->Initialize();
    return process;
}

} // namespace Kernel
