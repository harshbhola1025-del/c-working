#include "kernel/horizon.hpp"
#include <iostream>

namespace Kernel {

Horizon::Horizon() {
    m_active_process_count = std::make_shared<std::atomic<uint32_t>>(0);
}
Horizon::~Horizon() = default;

void Horizon::Initialize() {
    std::cout << "[Horizon] Initializing Horizon OS Kernel..." << std::endl;
}

std::shared_ptr<KProcess> Horizon::CreateProcess(const std::string& name) {
    // SECURITY: Prevent Resource Exhaustion DoS by limiting active KProcesses.
    if (*m_active_process_count >= 64) {
        std::cerr << "[Horizon] Security limit reached: Cannot create more than 64 processes." << std::endl;
        return nullptr;
    }

    auto raw_process = new KProcess(m_next_process_id++, name);
    // Increment before shared_ptr construction to avoid underflow if bad_alloc occurs.
    (*m_active_process_count)++;

    auto counter = m_active_process_count;
    auto deleter = [counter](KProcess* p) {
        (*counter)--;
        delete p;
    };

    std::shared_ptr<KProcess> process(raw_process, deleter);
    process->Initialize();
    return process;
}

} // namespace Kernel
