#include "kernel/horizon.hpp"
#include <iostream>
#include <stdexcept>

namespace Kernel {

Horizon::Horizon() = default;
Horizon::~Horizon() = default;

void Horizon::Initialize() {
    std::cout << "[Horizon] Initializing Horizon OS Kernel..." << std::endl;
}

std::shared_ptr<KProcess> Horizon::CreateProcess(const std::string& name) {
    // SECURITY: Enforce hard limit on guest processes to prevent DoS via resource exhaustion.
    // Use atomic fetch_add to prevent TOCTOU race conditions.
    if (m_active_processes->fetch_add(1) >= MAX_PROCESSES) {
        m_active_processes->fetch_sub(1);
        throw std::runtime_error("Exceeded maximum process limit");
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
        delete p;
        counter->fetch_sub(1);
    });

    process->Initialize();
    return process;
}

} // namespace Kernel
