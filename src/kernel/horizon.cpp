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
    if (m_active_process_count->load() >= 64) {
        std::cerr << "[Horizon] Security limit reached: Cannot create more than 64 processes." << std::endl;
        return nullptr;
    }

    // Increment before constructing shared_ptr to prevent underflow if constructor throws
    m_active_process_count->fetch_add(1);

    auto counter = m_active_process_count;
    auto deleter = [counter](KProcess* p) {
        counter->fetch_sub(1);
        delete p;
    };

    auto process = std::shared_ptr<KProcess>(new KProcess(m_next_process_id++, name), deleter);
    process->Initialize();
    return process;
}

} // namespace Kernel
