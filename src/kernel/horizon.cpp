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
    constexpr size_t MAX_PROCESSES = 64;
    if (m_process_count->fetch_add(1) >= MAX_PROCESSES) {
        m_process_count->fetch_sub(1);
        std::cerr << "[Horizon] Security limit reached: Cannot create more than " << MAX_PROCESSES << " processes." << std::endl;
        return nullptr;
    }

    KProcess* raw_process = nullptr;
    try {
        raw_process = new KProcess(m_next_process_id++, name);
    } catch (...) {
        m_process_count->fetch_sub(1);
        throw;
    }

    auto count_ptr = m_process_count;
    std::shared_ptr<KProcess> process(raw_process, [count_ptr](KProcess* p) {
        delete p;
        count_ptr->fetch_sub(1);
    });

    process->Initialize();
    return process;
}

} // namespace Kernel
