#include "kernel/horizon.hpp"
#include <iostream>

namespace Kernel {

Horizon::Horizon() : m_active_processes(std::make_shared<std::atomic<size_t>>(0)) {}
Horizon::~Horizon() = default;

void Horizon::Initialize() {
    std::cout << "[Horizon] Initializing Horizon OS Kernel..." << std::endl;
}

std::shared_ptr<KProcess> Horizon::CreateProcess(const std::string& name) {
    // SECURITY: Limit active process creation to prevent Guest-to-Host DoS via resource exhaustion.
    // Use TOCTOU-safe fetch_add to increment before checking.
    size_t current = m_active_processes->fetch_add(1, std::memory_order_relaxed);
    if (current >= MAX_PROCESSES) {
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

    // Capture the counter by value in the custom deleter
    auto active_procs = m_active_processes;
    auto process = std::shared_ptr<KProcess>(raw_process, [active_procs](KProcess* ptr) {
        delete ptr;
        active_procs->fetch_sub(1, std::memory_order_relaxed);
    });

    process->Initialize();
    return process;
}

} // namespace Kernel
