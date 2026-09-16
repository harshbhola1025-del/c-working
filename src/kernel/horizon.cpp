#include "kernel/horizon.hpp"
#include <iostream>

namespace Kernel {

Horizon::Horizon() : m_active_process_count(std::make_shared<std::atomic<size_t>>(0)) {}
Horizon::~Horizon() = default;

void Horizon::Initialize() {
    std::cout << "[Horizon] Initializing Horizon OS Kernel..." << std::endl;
}

std::shared_ptr<KProcess> Horizon::CreateProcess(const std::string& name) {
    if (m_active_process_count->fetch_add(1) >= MAX_PROCESSES) {
        m_active_process_count->fetch_sub(1);
        throw std::runtime_error("Exceeded maximum active processes");
    }

    KProcess* raw_process = nullptr;
    try {
        raw_process = new KProcess(m_next_process_id++, name);
    } catch (...) {
        m_active_process_count->fetch_sub(1);
        throw;
    }

    auto counter = m_active_process_count;
    auto process = std::shared_ptr<KProcess>(raw_process, [counter](KProcess* p) {
        delete p;
        counter->fetch_sub(1);
    });

    process->Initialize();
    return process;
}

} // namespace Kernel
