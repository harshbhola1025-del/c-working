#include "kernel/horizon.hpp"
#include <iostream>

namespace Kernel {

Horizon::Horizon() {
    m_active_process_count = std::make_shared<std::atomic<size_t>>(0);
}
Horizon::~Horizon() = default;

void Horizon::Initialize() {
    std::cout << "[Horizon] Initializing Horizon OS Kernel..." << std::endl;
}

std::shared_ptr<KProcess> Horizon::CreateProcess(const std::string& name) {
    // SECURITY: Limit process creation to prevent Guest-to-Host DoS via resource exhaustion.
    if (*m_active_process_count >= 64) {
        std::cerr << "[Horizon] SECURITY: Hard limit reached! Cannot create more than 64 processes. DoS protection active." << std::endl;
        return nullptr;
    }

    auto* raw_process = new KProcess(m_next_process_id++, name);

    // SECURITY: Increment resource counter *before* constructing shared_ptr for exception safety.
    ++(*m_active_process_count);

    // SECURITY: Custom deleter captures counter by value, preventing use-after-free if process outlives Kernel.
    std::shared_ptr<KProcess> process(raw_process, [counter = m_active_process_count](KProcess* p) {
        --(*counter);
        delete p;
    });

    process->Initialize();
    return process;
}

} // namespace Kernel
