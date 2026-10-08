#include "kernel/horizon.hpp"
#include <iostream>

namespace Kernel {

Horizon::Horizon() : m_active_processes(std::make_shared<std::atomic<uint32_t>>(0)) {}
Horizon::~Horizon() = default;

void Horizon::Initialize() {
    std::cout << "[Horizon] Initializing Horizon OS Kernel..." << std::endl;
}

std::shared_ptr<KProcess> Horizon::CreateProcess(const std::string& name) {
    // SECURITY: Prevent Guest-to-Host DoS by limiting process creation. Use fetch_add for TOCTOU safety.
    if (m_active_processes->fetch_add(1) >= 64) {
        m_active_processes->fetch_sub(1);
        std::cerr << "[Horizon] Security limit reached: Max processes created." << std::endl;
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
    std::shared_ptr<KProcess> process(raw_process, [counter](KProcess* p) {
        counter->fetch_sub(1);
        delete p;
    });

    process->Initialize();
    return process;
}

} // namespace Kernel
