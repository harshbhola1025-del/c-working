#include "kernel/horizon.hpp"
#include <iostream>

namespace Kernel {

Horizon::Horizon() : m_process_count(std::make_shared<std::atomic<uint32_t>>(0)) {}
Horizon::~Horizon() = default;

void Horizon::Initialize() {
    std::cout << "[Horizon] Initializing Horizon OS Kernel..." << std::endl;
}

std::shared_ptr<KProcess> Horizon::CreateProcess(const std::string& name) {
    // SECURITY: Limit process creation to prevent Guest-to-Host DoS via resource exhaustion.
    if (m_process_count->fetch_add(1) >= 64) {
        m_process_count->fetch_sub(1);
        std::cerr << "[Horizon] Security limit reached: Cannot create more than 64 processes." << std::endl;
        return nullptr;
    }

    KProcess* raw_process = nullptr;
    try {
        raw_process = new KProcess(m_next_process_id++, name);
    } catch (...) {
        m_process_count->fetch_sub(1);
        throw;
    }

    auto counter_ptr = m_process_count;
    auto process = std::shared_ptr<KProcess>(raw_process, [counter_ptr](KProcess* p) {
        counter_ptr->fetch_sub(1);
        delete p;
    });

    process->Initialize();
    return process;
}

} // namespace Kernel
