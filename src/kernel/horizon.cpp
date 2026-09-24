#include "kernel/horizon.hpp"
#include <iostream>

namespace Kernel {

Horizon::Horizon() : m_active_process_count(std::make_shared<std::atomic<uint32_t>>(0)) {}
Horizon::~Horizon() = default;

void Horizon::Initialize() {
    std::cout << "[Horizon] Initializing Horizon OS Kernel..." << std::endl;
}

std::shared_ptr<KProcess> Horizon::CreateProcess(const std::string& name) {
    // SECURITY: Limit process creation to prevent Guest-to-Host DoS via resource exhaustion.
    // Use fetch_add to prevent TOCTOU race conditions.
    if (m_active_process_count->fetch_add(1) >= MAX_PROCESSES) {
        m_active_process_count->fetch_sub(1);
        std::cerr << "[Security] Process creation failed: MAX_PROCESSES limit reached." << std::endl;
        return nullptr;
    }

    KProcess* raw_process = nullptr;
    try {
        raw_process = new KProcess(m_next_process_id++, name);
    } catch (...) {
        m_active_process_count->fetch_sub(1);
        throw;
    }

    // Capture the atomic counter by value (as a shared_ptr) in the custom deleter
    // so it safely outlives the Horizon instance if necessary.
    auto counter = m_active_process_count;
    std::shared_ptr<KProcess> process(raw_process, [counter](KProcess* p) {
        delete p;
        counter->fetch_sub(1);
    });

    process->Initialize();
    return process;
}

} // namespace Kernel
