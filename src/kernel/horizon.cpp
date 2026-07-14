#include "kernel/horizon.hpp"
#include <iostream>
#include <atomic>
#include <stdexcept>

namespace Kernel {

// SECURITY: Hard limit to prevent Guest-to-Host DoS attacks via resource exhaustion
constexpr uint32_t MAX_ACTIVE_PROCESSES = 256;
static std::atomic<uint32_t> s_active_processes{0};

Horizon::Horizon() = default;
Horizon::~Horizon() = default;

void Horizon::Initialize() {
    std::cout << "[Horizon] Initializing Horizon OS Kernel..." << std::endl;
}

std::shared_ptr<KProcess> Horizon::CreateProcess(const std::string& name) {
    // SECURITY: TOCTOU-safe limit check
    if (s_active_processes.fetch_add(1) >= MAX_ACTIVE_PROCESSES) {
        s_active_processes.fetch_sub(1);
        throw std::runtime_error("Process limit exceeded");
    }

    // SECURITY: Capture-less deleter to prevent use-after-free if process outlives kernel
    auto deleter = [](KProcess* p) {
        delete p;
        s_active_processes.fetch_sub(1);
    };

    KProcess* raw_process = nullptr;
    try {
        raw_process = new KProcess(m_next_process_id++, name);
    } catch (...) {
        // Decrement counter if construction throws, preventing permanent resource leak
        s_active_processes.fetch_sub(1);
        throw;
    }

    std::shared_ptr<KProcess> process(raw_process, deleter);
    process->Initialize();
    return process;
}

} // namespace Kernel
