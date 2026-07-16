#include "kernel/horizon.hpp"
#include <iostream>

namespace Kernel {

Horizon::Horizon() : m_active_process_count(std::make_shared<std::atomic<size_t>>(0)) {}
Horizon::~Horizon() = default;

void Horizon::Initialize() {
    std::cout << "[Horizon] Initializing Horizon OS Kernel..." << std::endl;
}

std::shared_ptr<KProcess> Horizon::CreateProcess(const std::string& name) {
    // SECURITY: Limit KProcess creation to prevent Guest-to-Host DoS via resource exhaustion.
    constexpr size_t MAX_PROCESSES = 64;

    // Prevent TOCTOU race conditions by using atomic fetch_add
    if (m_active_process_count->fetch_add(1) >= MAX_PROCESSES) {
        m_active_process_count->fetch_sub(1);
        std::cerr << "[Horizon] Security limit reached: Cannot create more than " << MAX_PROCESSES << " processes." << std::endl;
        return nullptr;
    }

    auto counter_ptr = m_active_process_count;
    KProcess* raw_process = nullptr;
    try {
        raw_process = new KProcess(m_next_process_id++, name);
    } catch (...) {
        counter_ptr->fetch_sub(1);
        throw;
    }

    auto process = std::shared_ptr<KProcess>(raw_process, [counter_ptr](KProcess* p) {
        delete p;
        counter_ptr->fetch_sub(1);
    });

    process->Initialize();
    return process;
}

} // namespace Kernel
