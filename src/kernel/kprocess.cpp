#include "kernel/kprocess.hpp"
#include <iostream>

namespace Kernel {

KProcess::KProcess(uint64_t process_id, const std::string& name)
    : m_process_id(process_id), m_name(name) {
}

KProcess::~KProcess() = default;

void KProcess::Initialize() {
    std::cout << "[KProcess] Initialized process: " << m_name << " (ID: " << m_process_id << ")" << std::endl;
}

std::shared_ptr<KThread> KProcess::CreateThread(uint64_t entry_point) {
    auto thread = std::make_shared<KThread>(shared_from_this(), entry_point);
    m_threads.push_back(thread);
    std::cout << "[KProcess] Created thread " << thread->GetThreadId() << " for process " << m_name << std::endl;
    return thread;
}

} // namespace Kernel
