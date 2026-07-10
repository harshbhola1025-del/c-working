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
    if (*m_active_processes >= 64) {
        std::cerr << "[Horizon] Security limit reached: Cannot create more than 64 processes" << std::endl;
        return nullptr;
    }

    auto raw_process = new KProcess(m_next_process_id++, name);

    // Increment before shared_ptr construction to handle potential bad_alloc exception safely
    // The custom deleter will be called if the constructor throws bad_alloc after allocating the control block.
    // However, if new KProcess throws, we don't increment. If shared_ptr constructor throws, the deleter handles decrementing.
    (*m_active_processes)++;

    auto process_tracker = m_active_processes;
    std::shared_ptr<KProcess> process(raw_process, [process_tracker](KProcess* p) {
        (*process_tracker)--;
        delete p;
    });

    process->Initialize();
    return process;
}

} // namespace Kernel
