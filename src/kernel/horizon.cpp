#include "kernel/horizon.hpp"
#include <iostream>

namespace Kernel {

Horizon::Horizon() = default;
Horizon::~Horizon() = default;

void Horizon::Initialize() {
    std::cout << "[Horizon] Initializing Horizon OS Kernel..." << std::endl;
}

std::shared_ptr<KProcess> Horizon::CreateProcess(const std::string& name) {
    // SECURITY: Enforce hard limit on guest processes to prevent DoS via resource exhaustion.
    if (m_process_count->fetch_add(1, std::memory_order_relaxed) >= 64) {
        m_process_count->fetch_sub(1, std::memory_order_relaxed);
        return nullptr;
    }

    auto count_ptr = m_process_count;
    KProcess* raw_process = nullptr;
    try {
        raw_process = new KProcess(m_next_process_id++, name);
    } catch (...) {
        count_ptr->fetch_sub(1, std::memory_order_relaxed);
        throw;
    }

    auto process = std::shared_ptr<KProcess>(raw_process, [count_ptr](KProcess* p) {
        delete p;
        count_ptr->fetch_sub(1, std::memory_order_relaxed);
    });

    process->Initialize();
    return process;
}

} // namespace Kernel
