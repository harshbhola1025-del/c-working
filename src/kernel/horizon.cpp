#include "kernel/horizon.hpp"
#include <iostream>

namespace Kernel {

Horizon::Horizon() : m_active_process_count(std::make_shared<std::atomic<uint32_t>>(0)) {}
Horizon::~Horizon() = default;

void Horizon::Initialize() {
    std::cout << "[Horizon] Initializing Horizon OS Kernel..." << std::endl;
}

std::shared_ptr<KProcess> Horizon::CreateProcess(const std::string& name) {
    // SECURITY: Limit KProcess creation to prevent Guest-to-Host DoS via resource exhaustion.
    // Use atomic fetch_add for TOCTOU prevention.
    const uint32_t MAX_PROCESSES = 64;
    uint32_t current_count = m_active_process_count->fetch_add(1, std::memory_order_relaxed);

    if (current_count >= MAX_PROCESSES) {
        m_active_process_count->fetch_sub(1, std::memory_order_relaxed);
        std::cerr << "[Horizon] Security limit reached: Cannot create more than " << MAX_PROCESSES << " processes." << std::endl;
        return nullptr;
    }

    KProcess* raw_process = nullptr;
    try {
        raw_process = new KProcess(m_next_process_id++, name);
    } catch (...) {
        m_active_process_count->fetch_sub(1, std::memory_order_relaxed);
        throw;
    }

    // Capture the atomic counter by value in the custom deleter to prevent use-after-free
    auto process = std::shared_ptr<KProcess>(raw_process, [counter = m_active_process_count](KProcess* p) {
        delete p;
        counter->fetch_sub(1, std::memory_order_relaxed);
    });

    process->Initialize();
    return process;
}

} // namespace Kernel
