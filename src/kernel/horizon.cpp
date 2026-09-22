#include "kernel/horizon.hpp"
#include <iostream>

namespace Kernel {

Horizon::Horizon() : m_process_count(std::make_shared<std::atomic<size_t>>(0)) {}
Horizon::~Horizon() = default;

void Horizon::Initialize() {
    std::cout << "[Horizon] Initializing Horizon OS Kernel..." << std::endl;
}

std::shared_ptr<KProcess> Horizon::CreateProcess(const std::string& name) {
    // SECURITY: Prevent Guest-to-Host DoS via unbounded process creation and avoid TOCTOU race conditions.
    if (m_process_count->fetch_add(1) >= MAX_PROCESSES) {
        m_process_count->fetch_sub(1);
        std::cerr << "[Horizon] Security limit reached: Cannot create more than " << MAX_PROCESSES << " processes" << std::endl;
        return nullptr;
    }

    KProcess* raw_process = nullptr;
    try {
        raw_process = new KProcess(m_next_process_id++, name);
    } catch (...) {
        m_process_count->fetch_sub(1);
        throw;
    }

    // Capture m_process_count by value in deleter to avoid use-after-free
    auto process_count_ptr = m_process_count;
    auto process = std::shared_ptr<KProcess>(raw_process, [process_count_ptr](KProcess* p) {
        process_count_ptr->fetch_sub(1);
        delete p;
    });

    process->Initialize();
    return process;
}

} // namespace Kernel
