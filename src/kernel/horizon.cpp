#include "kernel/horizon.hpp"
#include <iostream>

namespace Kernel {

Horizon::Horizon() : m_active_processes(std::make_shared<std::atomic<size_t>>(0)) {}
Horizon::~Horizon() = default;

void Horizon::Initialize() {
    std::cout << "[Horizon] Initializing Horizon OS Kernel..." << std::endl;
}

std::shared_ptr<KProcess> Horizon::CreateProcess(const std::string& name) {
    // SECURITY: Limit KProcess creation to prevent Guest-to-Host DoS via resource exhaustion.
    if (m_active_processes->fetch_add(1) >= 64) {
        m_active_processes->fetch_sub(1);
        std::cerr << "[Horizon] Security limit reached: Cannot create more than 64 processes." << std::endl;
        return nullptr;
    }

    auto active_procs = m_active_processes;
    auto deleter = [active_procs](KProcess* p) {
        active_procs->fetch_sub(1);
        delete p;
    };

    KProcess* raw_process = nullptr;
    try {
        raw_process = new KProcess(m_next_process_id++, name);
    } catch (...) {
        m_active_processes->fetch_sub(1);
        throw;
    }

    std::shared_ptr<KProcess> process(raw_process, deleter);

    process->Initialize();
    return process;
}

} // namespace Kernel
