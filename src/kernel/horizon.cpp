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
    size_t current = *m_active_processes;
    while (current < 64) {
        if (m_active_processes->compare_exchange_weak(current, current + 1)) {
            break;
        }
    }

    if (current >= 64) {
        std::cerr << "[Horizon] Security limit reached: Cannot create more than 64 active processes." << std::endl;
        return nullptr;
    }

    auto counter = m_active_processes;
    auto deleter = [counter](KProcess* p) {
        (*counter)--;
        delete p;
    };

    std::shared_ptr<KProcess> process(new KProcess(m_next_process_id++, name), deleter);
    process->Initialize();
    return process;
}

} // namespace Kernel
