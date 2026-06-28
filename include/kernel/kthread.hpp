#pragma once

#include <cstdint>
#include <memory>
#include <vector>

namespace Kernel {

class KProcess;

class KThread {
public:
    KThread(std::shared_ptr<KProcess> parent_process, uint64_t entry_point);
    ~KThread();

    void Start();
    void Stop();
    void RunStep(); // Mock execution step

    uint64_t GetThreadId() const { return m_thread_id; }
    uint64_t GetPC() const { return m_pc; }

private:
    uint64_t m_thread_id;
    uint64_t m_pc; // Program Counter
    std::shared_ptr<KProcess> m_parent_process;
    bool m_is_running;
};

} // namespace Kernel
