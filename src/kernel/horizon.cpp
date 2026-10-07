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

    size_t current_processes = m_active_processes->fetch_add(1);
    if (current_processes >= MAX_PROCESSES) {
        m_active_processes->fetch_sub(1);
        std::cerr << "[Horizon] Security limit reached: Cannot create more than " << MAX_PROCESSES << " processes." << std::endl;
        return nullptr;
    }

    uint64_t process_id = m_next_process_id++;
    KProcess* raw_process = nullptr;
    try {
        raw_process = new KProcess(process_id, name);
    } catch (...) {
        m_active_processes->fetch_sub(1);
        throw;
    }

    auto counter = m_active_processes;
    auto deleter = [counter](KProcess* p) {
        delete p;
        counter->fetch_sub(1);
    };

    std::shared_ptr<KProcess> process(raw_process, deleter);
    process->Initialize();
    return process;
}

} // namespace Kernel
