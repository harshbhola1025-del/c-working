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
    if (m_active_processes.load() >= 64) {
        std::cerr << "[Horizon] Security limit reached: Cannot create more than 64 processes." << std::endl;
        return nullptr;
    }

    m_active_processes++;
    auto deleter = [&m_active_processes = this->m_active_processes](KProcess* ptr) {
        m_active_processes--;
        delete ptr;
    };
    std::shared_ptr<KProcess> process(new KProcess(m_next_process_id++, name), deleter);
    process->Initialize();
    return process;
}

} // namespace Kernel
