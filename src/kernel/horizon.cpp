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
    if (m_active_process_count->fetch_add(1) >= 64) {
        m_active_process_count->fetch_sub(1);
        std::cerr << "[Horizon] Security limit reached: Cannot create more than 64 processes" << std::endl;
        return nullptr;
    }

    KProcess* raw_process = nullptr;
    try {
        raw_process = new KProcess(m_next_process_id++, name);
    } catch (...) {
        m_active_process_count->fetch_sub(1);
        return nullptr;
    }

    auto process = std::shared_ptr<KProcess>(raw_process, [counter = m_active_process_count](KProcess* p) {
        delete p;
        counter->fetch_sub(1);
    });
    process->Initialize();
    return process;
}

} // namespace Kernel
