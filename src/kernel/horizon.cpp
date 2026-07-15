#include "kernel/horizon.hpp"
#include <iostream>

namespace Kernel {

Horizon::Horizon() : m_active_process_count(std::make_shared<std::atomic<uint32_t>>(0)) {}
Horizon::~Horizon() = default;

void Horizon::Initialize() {
    std::cout << "[Horizon] Initializing Horizon OS Kernel..." << std::endl;
}

std::shared_ptr<KProcess> Horizon::CreateProcess(const std::string& name) {
    // SECURITY: Limit process creation to prevent Guest-to-Host DoS via resource exhaustion.
    // Use fetch_add to prevent Time-of-Check to Time-of-Use (TOCTOU) race conditions.
    uint32_t current_count = m_active_process_count->fetch_add(1, std::memory_order_relaxed);
    if (current_count >= 64) { // Limit to 64 active processes
        m_active_process_count->fetch_sub(1, std::memory_order_relaxed);
        std::cerr << "[Horizon] Security limit reached: Cannot create more than 64 processes." << std::endl;
        return nullptr;
    }

    auto counter = m_active_process_count;
    auto deleter = [counter](KProcess* p) {
        delete p;
        counter->fetch_sub(1, std::memory_order_relaxed);
    };

    std::shared_ptr<KProcess> process;
    try {
        process = std::shared_ptr<KProcess>(new KProcess(m_next_process_id++, name), deleter);
    } catch (...) {
        m_active_process_count->fetch_sub(1, std::memory_order_relaxed);
        throw;
    }

    process->Initialize();
    return process;
}

} // namespace Kernel
