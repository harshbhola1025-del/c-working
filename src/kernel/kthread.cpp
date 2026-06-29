#include "kernel/kthread.hpp"
#include "kernel/kprocess.hpp"
#include <iostream>

namespace Kernel {

static uint64_t g_next_thread_id = 1;

KThread::KThread(std::shared_ptr<KProcess> parent_process, uint64_t entry_point)
    : m_thread_id(g_next_thread_id++), m_pc(entry_point), m_parent_process(parent_process), m_is_running(false) {
}

KThread::~KThread() = default;

void KThread::Start() {
    std::cout << "[KThread] Starting thread " << m_thread_id << " at PC 0x" << std::hex << m_pc << std::dec << std::endl;
    m_is_running = true;
}

void KThread::Stop() {
    std::cout << "[KThread] Stopping thread " << m_thread_id << std::endl;
    m_is_running = false;
}

void KThread::RunStep() {
    if (m_is_running) {
        // In a real emulator, this would trigger the CPU core interpreter or JIT
        // to execute instructions starting from m_pc for a certain timeslice.
        m_pc += 4; // Mock instruction fetch
    }
}

} // namespace Kernel
