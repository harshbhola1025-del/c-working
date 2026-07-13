#include "kernel/horizon.hpp"
#include <iostream>
#include <stdexcept>

namespace Kernel {

Horizon::Horizon() : m_active_processes(std::make_shared<std::atomic<size_t>>(0)) {}
Horizon::~Horizon() = default;

void Horizon::Initialize() {
    std::cout << "[Horizon] Initializing Horizon OS Kernel..." << std::endl;
}

std::shared_ptr<KProcess> Horizon::CreateProcess(const std::string& name) {
    // SECURITY: Prevent Guest-to-Host DoS via resource exhaustion by limiting processes
    const size_t MAX_PROCESSES = 256;

    // Atomically increment and check to prevent TOCTOU race conditions
    if (m_active_processes->fetch_add(1) >= MAX_PROCESSES) {
        m_active_processes->fetch_sub(1); // Revert the increment
        throw std::runtime_error("Maximum guest processes reached");
    }

    KProcess* raw_process = nullptr;
    try {
        raw_process = new KProcess(m_next_process_id++, name);
    } catch (...) {
        m_active_processes->fetch_sub(1); // Revert on allocation failure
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
