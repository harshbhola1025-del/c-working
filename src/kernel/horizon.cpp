#include "kernel/horizon.hpp"
#include <iostream>

namespace Kernel {

Horizon::Horizon() : m_active_processes(std::make_shared<std::atomic<size_t>>(0)) {}
Horizon::~Horizon() = default;

void Horizon::Initialize() {
    std::cout << "[Horizon] Initializing Horizon OS Kernel..." << std::endl;
}

std::shared_ptr<KProcess> Horizon::CreateProcess(const std::string& name) {
    // SECURITY: Limit process creation to prevent Guest-to-Host DoS via resource exhaustion.
    size_t active_count = m_active_processes->fetch_add(1);
    if (active_count >= 64) {
        m_active_processes->fetch_sub(1);
        std::cerr << "[Horizon] Security limit reached: Cannot create more than 64 processes." << std::endl;
        return nullptr;
    }

    KProcess* raw_process = nullptr;
    try {
        raw_process = new KProcess(m_next_process_id++, name);
    } catch (...) {
        m_active_processes->fetch_sub(1);
        throw;
    }

    auto counter_ptr = m_active_processes;
    std::shared_ptr<KProcess> process(raw_process, [counter_ptr](KProcess* p) {
        delete p;
        counter_ptr->fetch_sub(1);
    });

    process->Initialize();
    return process;
}

} // namespace Kernel
