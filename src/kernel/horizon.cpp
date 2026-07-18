#include "kernel/horizon.hpp"
#include <iostream>

namespace Kernel {

Horizon::Horizon() : m_active_processes(std::make_shared<std::atomic<uint32_t>>(0)) {}
Horizon::~Horizon() = default;

void Horizon::Initialize() {
    std::cout << "[Horizon] Initializing Horizon OS Kernel..." << std::endl;
}

std::shared_ptr<KProcess> Horizon::CreateProcess(const std::string& name) {
    // SECURITY: Limit process creation to prevent Guest-to-Host DoS via resource exhaustion.
    uint32_t current_count = m_active_processes->fetch_add(1);
    if (current_count >= 64) {
        m_active_processes->fetch_sub(1);
        std::cerr << "[Horizon] Security limit reached: Cannot create more than 64 processes." << std::endl;
        return nullptr;
    }

    auto counter = m_active_processes;
    auto deleter = [counter](KProcess* p) {
        delete p;
        counter->fetch_sub(1);
    };

    KProcess* raw_process = nullptr;
    try {
        raw_process = new KProcess(m_next_process_id++, name);
    } catch (...) {
        counter->fetch_sub(1);
        throw;
    }

    std::shared_ptr<KProcess> process(raw_process, deleter);
    process->Initialize();
    return process;
}

} // namespace Kernel
