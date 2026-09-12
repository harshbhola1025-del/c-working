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
    // Use fetch_add to increment before checking to prevent TOCTOU.
    uint32_t count = m_active_process_count->fetch_add(1, std::memory_order_relaxed);
    if (count >= 64) {
        m_active_process_count->fetch_sub(1, std::memory_order_relaxed);
        std::cerr << "[Horizon] Security limit reached: Cannot create more than 64 processes." << std::endl;
        return nullptr;
    }

    KProcess* raw_process = nullptr;
    try {
        raw_process = new KProcess(m_next_process_id++, name);
    } catch (...) {
        m_active_process_count->fetch_sub(1, std::memory_order_relaxed);
        throw;
    }

    // Capture the shared counter by value to prevent use-after-free if the Horizon instance is destroyed.
    auto process = std::shared_ptr<KProcess>(raw_process, [counter = m_active_process_count](KProcess* p) {
        delete p;
        counter->fetch_sub(1, std::memory_order_relaxed);
    });

    process->Initialize();
    return process;
}

} // namespace Kernel
