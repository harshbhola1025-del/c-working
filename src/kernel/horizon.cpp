#include "kernel/horizon.hpp"
#include <iostream>

namespace Kernel {

Horizon::Horizon() {
    m_active_processes = std::make_shared<std::atomic<uint32_t>>(0);
}
Horizon::~Horizon() = default;

void Horizon::Initialize() {
    std::cout << "[Horizon] Initializing Horizon OS Kernel..." << std::endl;
}

std::shared_ptr<KProcess> Horizon::CreateProcess(const std::string& name) {
    // SECURITY: Limit KProcess creation to prevent Guest-to-Host DoS via resource exhaustion.
    if (m_active_processes->fetch_add(1) >= 64) {
        m_active_processes->fetch_sub(1);
        std::cerr << "[Horizon] Security limit reached: Maximum process count exceeded." << std::endl;
        return nullptr;
    }

    KProcess* raw_process = nullptr;
    try {
        raw_process = new KProcess(m_next_process_id++, name);
    } catch (...) {
        m_active_processes->fetch_sub(1);
        throw;
    }

    auto counter = m_active_processes;
    auto process = std::shared_ptr<KProcess>(raw_process, [counter](KProcess* p) {
        delete p;
        counter->fetch_sub(1);
    });

    process->Initialize();
    return process;
}

} // namespace Kernel
