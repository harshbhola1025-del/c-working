#include "kernel/horizon.hpp"
#include <iostream>

namespace Kernel {

Horizon::Horizon() : m_active_process_count(std::make_shared<std::atomic<size_t>>(0)) {}
Horizon::~Horizon() = default;

void Horizon::Initialize() {
    std::cout << "[Horizon] Initializing Horizon OS Kernel..." << std::endl;
}

std::shared_ptr<KProcess> Horizon::CreateProcess(const std::string& name) {
    // SECURITY: Limit process creation to prevent Guest-to-Host DoS via resource exhaustion
    if (m_active_process_count->load() >= MAX_PROCESSES) {
        std::cerr << "[Horizon] Process creation failed: MAX_PROCESSES reached" << std::endl;
        return nullptr;
    }

    // Increment before construction to avoid counter underflow if constructor throws std::bad_alloc
    m_active_process_count->fetch_add(1);

    auto counter = m_active_process_count;
    auto deleter = [counter](KProcess* p) {
        delete p;
        counter->fetch_sub(1);
    };

    KProcess* raw_process = nullptr;
    try {
        raw_process = new KProcess(m_next_process_id++, name);
    } catch (...) {
        counter->fetch_sub(1);
        throw;
    }

    std::shared_ptr<KProcess> process(raw_process, deleter);
    process->Initialize();
    return process;
}

} // namespace Kernel
