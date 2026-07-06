#include "kernel/horizon.hpp"
#include <iostream>

namespace Kernel {

Horizon::Horizon() : m_active_process_count(std::make_shared<std::atomic<size_t>>(0)) {}
Horizon::~Horizon() = default;

void Horizon::Initialize() {
    std::cout << "[Horizon] Initializing Horizon OS Kernel..." << std::endl;
}

std::shared_ptr<KProcess> Horizon::CreateProcess(const std::string& name) {
    // SECURITY: Limit process creation to prevent Guest-to-Host DoS via resource exhaustion.
    if (*m_active_process_count >= 64) {
        std::cerr << "[Horizon] Security limit reached: Cannot create more than 64 active processes." << std::endl;
        return nullptr;
    }

    auto counter = m_active_process_count;
    auto* raw_process = new KProcess(m_next_process_id++, name);

    // Increment before shared_ptr construction so if it throws std::bad_alloc,
    // the deleter will correctly decrement it.
    (*m_active_process_count)++;

    std::shared_ptr<KProcess> process(raw_process, [counter](KProcess* p) {
        (*counter)--;
        delete p;
    });

    process->Initialize();
    return process;
}

} // namespace Kernel
