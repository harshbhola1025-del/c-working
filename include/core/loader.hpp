#pragma once

#include <string>
#include <vector>
#include <cstdint>
#include <span>

namespace Core::Loader {

/**
 * Nintendo Switch Executable Formats:
 *
 * 1. NRO (Nintendo Relocatable Object):
 *    - Used mainly for homebrew and some dynamically loaded applets.
 *    - Position-independent code.
 *    - Structure:
 *      - Header (NRO0 magic)
 *      - Text segment (Executable code)
 *      - RoData segment (Read-only data)
 *      - Data segment (Initialized and uninitialized data, bss)
 *
 * 2. NSP (Nintendo Submission Package) / NCA (Nintendo Content Archive):
 *    - Used for commercial games and updates.
 *    - Contains metadata (NPDM), RomFS (assets), and ExeFS (executable binaries).
 *    - ExeFS contains NSO (Nintendo Shared Object) files.
 *    - NSO structure is similar to NRO but compressed (usually LZ4) and non-relocatable by default.
 *
 * Memory Mapping & Host CPU Translation (AArch64 -> Host e.g. x86_64 or ARM64):
 *
 * The emulator must map the guest address space into host memory.
 *
 * 1. Memory Space:
 *    - Guest applications operate in a 39-bit or 36-bit virtual address space.
 *    - We use a Page Table or Fast Memory approach (allocating a huge contiguous block in host memory
 *      if the host is 64-bit and mapping it via mmap/VirtualAlloc).
 *
 * 2. Executable Translation (CPU Emulation):
 *    - Interpreter: Reads AArch64 instructions one by one, decodes, and executes equivalent C++ logic.
 *      Slow, but good for debugging and accuracy.
 *
 *    - JIT (Just-In-Time) Compilation:
 *      - As the guest code is executed, basic blocks (sequences of instructions ending in a branch)
 *        are translated from AArch64 into host machine code (x86_64, host AArch64).
 *      - The translated blocks are cached in a JIT Cache.
 *      - When execution reaches an address, we check if the block is compiled. If yes, jump to host code.
 *        If not, compile it, store it, and jump.
 *      - Requires careful handling of instruction cache invalidation (SVCs or JIT flushes).
 *      - Memory accesses within JIT must be mapped to the emulator's memory system. Fastmem can directly
 *        access the host pointers, otherwise a fallback to memory access functions is needed.
 *
 *    - AOT (Ahead-Of-Time) Compilation (Optional/Advanced):
 *      - Translates the entire NRO/NSO into a host executable format before running.
 *      - Harder due to indirect branches and dynamic code generation, but allows for significant optimizations.
 */

class ExecutableLoader {
public:
    ExecutableLoader();
    ~ExecutableLoader();

    // Loads an NRO or NSP/NCA file into the emulator memory space.
    bool Load(const std::string& filepath);

    // Get the entry point address for the loaded executable (Guest Virtual Address).
    uint64_t GetEntryPoint() const;

private:
    uint64_t m_entry_point;
    std::vector<uint8_t> m_guest_memory; // Simplified mock guest memory

    bool LoadNRO(const std::string& filepath);
    bool LoadNSP(const std::string& filepath);
};

} // namespace Core::Loader
