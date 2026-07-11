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

    // Increment before shared_ptr creation to guarantee exception safety for the custom deleter.
    (*m_active_process_count)++;

    auto custom_deleter = [counter = m_active_process_count](KProcess* p) {
        if (counter) {
            (*counter)--;
        }
        delete p;
    };

    KProcess* raw_process = nullptr;
    try {
        raw_process = new KProcess(m_next_process_id++, name);
    } catch (...) {
        (*m_active_process_count)--;
        throw;
    }

    // If std::shared_ptr throws, custom_deleter handles the cleanup and decrement.
    std::shared_ptr<KProcess> process(raw_process, custom_deleter);

    process->Initialize();
    return process;
}

} // namespace Kernel
