# Nintendo Switch Emulator Design & Implementation Guide

This document outlines the foundational architecture and proof-of-concept implementation details for building a Nintendo Switch emulator for Windows PCs from scratch using modern C++ (C++20).

## Phase 1: Project Architecture & Scaffolding

### Folder Structure
A robust and modular folder structure is crucial for separating the concerns of the various hardware components being emulated.

```text
SwitchEmu/
├── CMakeLists.txt
├── include/
│   ├── core/      # Loader, Memory Management (MMU), System Initialization
│   ├── cpu/       # CPU Backend (Interpreter/JIT definitions)
│   ├── gpu/       # GPU Emulator, NVN to Vulkan/OpenGL translation
│   ├── hle/       # High-Level Emulation (Horizon OS services, Kernel)
│   └── frontend/  # UI, Input Handling, Display Window
├── src/
│   ├── core/
│   ├── cpu/
│   ├── gpu/
│   ├── hle/
│   └── frontend/
└── tests/
```

### Core Modules Defined
1. **Frontend (UI/Input):** Manages the host window (e.g., using SDL2 or Qt), captures user inputs (keyboard, gamepads), and presents the rendered frames to the screen.
2. **HLE (High-Level Emulation) OS:** Emulates the Horizon OS kernel and services (nv, vi, time, hid). Instead of running the actual OS code, HLE implements the expected behavior of OS system calls and IPC (Inter-Process Communication).
3. **CPU Emulator Backend:** Translates and executes the Switch's ARM64 (AArch64) instructions on the host x86_64 CPU. Can be an interpreter (for debugging/simplicity) or a JIT compiler (for performance).
4. **GPU Emulator:** Intercepts drawing commands from the emulated guest and translates them from Nvidia's Maxwell/NVN API into a host graphics API (Vulkan or OpenGL).
5. **Memory Management (MMU):** Allocates and manages an isolated block of host memory that acts as the guest's RAM, translating guest virtual addresses to host virtual addresses.

### CMake Configuration (`CMakeLists.txt`)
```cmake
cmake_minimum_required(VERSION 3.20)
project(SwitchEmu VERSION 1.0.0 LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 20)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_EXTENSIONS OFF)

# Add include directories
include_directories(include)

# Find necessary packages (SDL2 for Frontend, Vulkan for GPU)
find_package(SDL2 REQUIRED)
find_package(Vulkan REQUIRED)

include_directories(${Vulkan_INCLUDE_DIRS} ${SDL2_INCLUDE_DIRS})

# Define sources (Add files as they are implemented)
set(SOURCES
    src/main.cpp
    # Add other sources here...
)

add_executable(SwitchEmu ${SOURCES})

# Link libraries
target_link_libraries(SwitchEmu PRIVATE ${Vulkan_LIBRARIES} ${SDL2_LIBRARIES})
```

---

## Phase 2: Memory Management & Emulated Memory (MMU)

### Emulated RAM Setup
The Nintendo Switch has 4GB of RAM (or more on devkits). We allocate this as a contiguous block of memory on the host. We use `mmap` (on POSIX) or `VirtualAlloc` (on Windows) to reserve this space, but for a simple proof of concept, a large heap allocation works.

```cpp
#include <cstdint>
#include <vector>
#include <stdexcept>
#include <iostream>

namespace Core {

class MemoryManager {
public:
    // Standard Switch model has 4GB RAM
    static constexpr size_t RAM_SIZE = 4ull * 1024 * 1024 * 1024;

    MemoryManager() {
        // Allocate contiguous memory for the guest RAM
        m_ram.resize(RAM_SIZE, 0);
        std::cout << "[MMU] Allocated 4GB of Guest RAM." << std::endl;
    }

    // Translate Guest Physical Address to Host Pointer
    uint8_t* GetPointer(uint64_t physical_address) {
        if (physical_address >= RAM_SIZE) {
            throw std::out_of_range("Physical address out of RAM bounds");
        }
        return &m_ram[physical_address];
    }

    // Template for reading memory
    template <typename T>
    T Read(uint64_t physical_address) {
        T value;
        // In a real emulator, check alignment and endianness (ARM64 is mostly little-endian)
        std::memcpy(&value, GetPointer(physical_address), sizeof(T));
        return value;
    }

    // Template for writing memory
    template <typename T>
    void Write(uint64_t physical_address, T value) {
        std::memcpy(GetPointer(physical_address), &value, sizeof(T));
    }

private:
    std::vector<uint8_t> m_ram;
    // In a full implementation, page tables would map virtual addresses to physical ones
};

} // namespace Core
```

### Memory Mapping and Page Tables (ARM64 to x86_64)
In a real system, the guest OS uses a Memory Management Unit (MMU) to map Guest Virtual Addresses (GVA) to Guest Physical Addresses (GPA).
* **Page Tables:** The emulator must traverse the guest's ARM64 page tables (Translation Table Base Register, TTBR) in software to resolve GVAs to GPAs.
* **Translation Lookaside Buffer (TLB):** To avoid traversing the page table for every memory access (which is slow), the emulator maintains a software TLB caching recent GVA -> GPA translations.
* **Fastmem (Page Fault Handling):** Advanced emulators map the guest's virtual memory space directly into the host's virtual memory space using OS memory mapping tools (`mmap`/`VirtualAlloc`). When the guest accesses memory, it just accesses host memory. If the page isn't mapped, it triggers a page fault (SIGSEGV/Access Violation) which the emulator intercepts, maps the correct memory, and resumes execution.

---

## Phase 3: CPU Emulation (ARM64 to x86_64)

### Interpreter Scaffolding
An interpreter reads ARM64 instructions one by one, decodes them, and executes the equivalent logic in C++. This is slow but highly accurate and easy to debug.

```cpp
#include <cstdint>
#include <iostream>
#include <array>

namespace CPU {

class Interpreter {
public:
    Interpreter(Core::MemoryManager& memory) : m_memory(memory) {
        m_registers.fill(0);
        m_pc = 0; // Set this to the entry point of the executable
    }

    void Step() {
        // 1. Fetch: Read the next instruction (32-bit for ARM64)
        uint32_t instruction = m_memory.Read<uint32_t>(m_pc);
        m_pc += 4;

        // 2. Decode & Execute
        DecodeAndExecute(instruction);
    }

private:
    Core::MemoryManager& m_memory;
    std::array<uint64_t, 31> m_registers; // X0-X30
    uint64_t m_pc; // Program Counter

    void DecodeAndExecute(uint32_t inst) {
        // Very basic decoding of a Data Processing (Immediate) instruction
        // In reality, this requires complex bitmasking and switch statements

        // Check if instruction is an ADD (immediate)
        // This is a simplified mock signature for demonstration
        if ((inst & 0x7F000000) == 0x11000000) {
            uint8_t rd = inst & 0x1F;             // Destination Register
            uint8_t rn = (inst >> 5) & 0x1F;      // Source Register
            uint16_t imm = (inst >> 10) & 0xFFF;  // 12-bit Immediate

            m_registers[rd] = m_registers[rn] + imm;
            std::cout << "[CPU] ADD X" << (int)rd << ", X" << (int)rn << ", #" << imm << std::endl;
        } else {
            // Unimplemented instruction
            std::cerr << "[CPU] Unimplemented Instruction: " << std::hex << inst << std::endl;
        }
    }
};

} // namespace CPU
```

### Open-Source JIT vs. Custom Emitter
For playable speeds, an interpreter is not enough. A JIT (Just-In-Time) compiler translates ARM64 blocks into native x86_64 code.

**Open-Source JIT (e.g., Dynarmic, Peachpie)**
* **Pros:** Huge time savings. These libraries are already highly optimized, tested, and handle edge cases (flags, floating-point rounding, exclusive monitors) accurately. Dynarmic, for example, is tailored specifically for emulators (like Yuzu and Citra).
* **Cons:** Less control over specific optimizations. Integrating a third-party library can complicate the build system and restrict the emulator's memory layout design.

**Custom x86_64 Emitter (e.g., using asmjit or Xbyak)**
* **Pros:** Total control. You can optimize specifically for your emulator's exact needs, tailor register allocation, and tightly integrate fastmem (memory access).
* **Cons:** Extremely time-consuming and error-prone. Replicating the exact behavior of ARM64 flags, NaN handling in floating-point operations, and SIMD (NEON) instructions takes years of effort.

---

## Phase 4: GPU (Graphics & Display)

### Intercepting NVN API Calls
The Switch uses a proprietary graphics API called NVN, communicating with the Maxwell GPU via command buffers.
1. The guest application writes a sequence of GPU commands (Draw, SetState, BindTexture) to guest memory.
2. The guest signals the GPU via HLE services (`nvdrv` / `vi`).
3. The emulator's GPU module intercepts this signal, reads the command buffer from guest memory, and decodes the Maxwell 3D commands.
4. The emulator translates these state changes and draw calls into equivalent desktop API calls (Vulkan or OpenGL) and dispatches them.

### Frontend Window Initialization (SDL2)
To display the rendered graphics, we need a host window context.

```cpp
#include <SDL2/SDL.h>
#include <iostream>
#include <stdexcept>

namespace Frontend {

class DisplayWindow {
public:
    DisplayWindow(int width, int height) : m_width(width), m_height(height) {}
    ~DisplayWindow() {
        if (m_window) SDL_DestroyWindow(m_window);
        SDL_Quit();
    }

    bool Initialize() {
        if (SDL_Init(SDL_INIT_VIDEO) < 0) {
            std::cerr << "[Frontend] SDL Initialization failed: " << SDL_GetError() << std::endl;
            return false;
        }

        // Create window with Vulkan support flag
        m_window = SDL_CreateWindow(
            "SwitchEmu Proof of Concept",
            SDL_WINDOWPOS_CENTERED, SDL_WINDOWPOS_CENTERED,
            m_width, m_height,
            SDL_WINDOW_VULKAN | SDL_WINDOW_SHOWN
        );

        if (!m_window) {
            std::cerr << "[Frontend] Window creation failed: " << SDL_GetError() << std::endl;
            return false;
        }

        std::cout << "[Frontend] SDL Window initialized successfully." << std::endl;
        return true;
    }

    void ProcessEvents(bool& is_running) {
        SDL_Event event;
        while (SDL_PollEvent(&event)) {
            if (event.type == SDL_QUIT) {
                is_running = false;
            }
        }
    }

private:
    SDL_Window* m_window = nullptr;
    int m_width;
    int m_height;
};

} // namespace Frontend
```

---

## Phase 5: File System & HLE

### Parsing Nintendo Switch Files
* **NCA (Nintendo Content Archive):** The core encrypted container for game data (ExeFS, RomFS). Parsing requires AES crypto keys to decrypt the headers and section data.
* **NSP (Nintendo Submission Package):** Essentially a FAT32-like TAR archive containing multiple NCAs and XML metadata (tickets, certificates). Used for eShop games.
* **XCI (NX Card Image):** A dump of a physical cartridge. It contains a root partition, update partition, and the game partition (which holds the NCAs).

To parse them, the emulator reads the magic bytes (e.g., `PFS0` for NSP), walks the file directory tables, decrypts the contents using provided keys, and extracts the `main` executable (NRO/NSO) and `RomFS` (assets).

### Stubbing HLE Functions (Horizon OS)
To boot a game, it will query the OS for services. High-Level Emulation (HLE) fakes these responses.

```cpp
#include <string>
#include <iostream>
#include <unordered_map>
#include <functional>

namespace HLE {

class ServiceManager {
public:
    using ServiceHandler = std::function<void()>;

    ServiceManager() {
        // Register stubbed services required for early boot
        RegisterService("time:s", [this]() { HandleTimeService(); });
        RegisterService("nvdrv",  [this]() { HandleNvDrvService(); });
        RegisterService("vi:u",   [this]() { HandleViService(); });
    }

    void RegisterService(const std::string& name, ServiceHandler handler) {
        m_services[name] = handler;
    }

    void CallService(const std::string& name) {
        if (m_services.find(name) != m_services.end()) {
            std::cout << "[HLE] Invoking service: " << name << std::endl;
            m_services[name]();
        } else {
            std::cerr << "[HLE] Unimplemented service called: " << name << std::endl;
        }
    }

private:
    std::unordered_map<std::string, ServiceHandler> m_services;

    void HandleTimeService() {
        // Stub: Just return a dummy tick count to bypass the check
        std::cout << "[HLE] Stubbed time:s - Returning dummy time." << std::endl;
    }

    void HandleNvDrvService() {
        // Stub: Fakes opening a connection to the Nvidia driver
        std::cout << "[HLE] Stubbed nvdrv - Opening dummy GPU context." << std::endl;
    }

    void HandleViService() {
        // Stub: Fakes display connection so the game thinks it has a screen
        std::cout << "[HLE] Stubbed vi:u - Creating dummy display layer." << std::endl;
    }
};

} // namespace HLE
```
By stubbing `time`, `nvdrv`, and `vi`, the game receives "Success" codes when querying the OS, allowing the CPU emulator to progress past the initialization logo and into the main rendering loop.
