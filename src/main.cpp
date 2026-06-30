#include <iostream>
#include <memory>
#include <thread>
#include <chrono>

#include "core/loader.hpp"
#include "kernel/horizon.hpp"
#include "video/vulkan_backend.hpp"
#include "audio/audio_renderer.hpp"

using namespace std::chrono_literals;

class SwitchEmulator {
public:
    SwitchEmulator() {
        m_kernel = std::make_unique<Kernel::Horizon>();
        m_video = std::make_unique<Video::VulkanBackend>();
        m_audio = std::make_unique<Audio::AudioRenderer>();
        m_loader = std::make_unique<Core::Loader::ExecutableLoader>();
    }

    bool Initialize(const std::string& rom_path) {
        std::cout << "--- Nintendo Switch Emulator Initialization ---" << std::endl;

        m_kernel->Initialize();

        if (!m_video->Initialize()) {
            std::cerr << "Failed to initialize Video Backend." << std::endl;
            return false;
        }

        if (!m_audio->Initialize()) {
            std::cerr << "Failed to initialize Audio Renderer." << std::endl;
            return false;
        }

        if (!m_loader->Load(rom_path)) {
            std::cerr << "Failed to load ROM: " << rom_path << std::endl;
            return false;
        }

        // Set up the initial process and thread based on loaded ROM
        m_main_process = m_kernel->CreateProcess("MainApplication");
        m_main_thread = m_main_process->CreateThread(m_loader->GetEntryPoint());

        if (!m_main_thread) {
            std::cerr << "Failed to create main thread." << std::endl;
            return false;
        }

        return true;
    }

    void Run() {
        std::cout << "--- Starting Emulation ---" << std::endl;
        m_main_thread->Start();

        // Main emulation loop
        m_running = true;
        while (m_running) {
            // 1. CPU Execution Step (Mock)
            m_main_thread->RunStep();

            // 2. Mock a system call from the guest every few steps
            static int step_counter = 0;
            if (++step_counter % 10 == 0) {
                m_kernel->GetSvcHandler().CallSvc(0x08); // Mock SvcCreateThread
            }

            // 3. Video Processing (Mock pushing commands)
            if (step_counter % 60 == 0) {
                m_video->ProcessCommandList({0x00000000, 0x11111111}); // Mock command list
                m_video->Present();
            }

            // 4. Audio Processing (Mock sending updates)
            if (step_counter % 30 == 0) {
                m_audio->UpdateAudio({0x01, 0x02, 0x03});
            }

            // Slow down the loop for demonstration purposes
            std::this_thread::sleep_for(10ms);

            // Exit after some steps
            if (step_counter >= 100) {
                m_running = false;
            }
        }

        m_main_thread->Stop();
        std::cout << "--- Emulation Stopped ---" << std::endl;
    }

private:
    std::unique_ptr<Kernel::Horizon> m_kernel;
    std::unique_ptr<Video::VulkanBackend> m_video;
    std::unique_ptr<Audio::AudioRenderer> m_audio;
    std::unique_ptr<Core::Loader::ExecutableLoader> m_loader;

    std::shared_ptr<Kernel::KProcess> m_main_process;
    std::shared_ptr<Kernel::KThread> m_main_thread;

    bool m_running = false;
};

int main(int argc, char** argv) {
    if (argc < 2) {
        std::cerr << "Usage: " << argv[0] << " <path_to_nro_or_nsp>" << std::endl;
        // For testing, we will proceed with a dummy path
        std::cout << "Proceeding with dummy game..." << std::endl;
    }

    std::string rom_path = (argc >= 2) ? argv[1] : "dummy_game.nro";

    SwitchEmulator emulator;
    if (emulator.Initialize(rom_path)) {
        emulator.Run();
    } else {
        std::cerr << "Emulator failed to start." << std::endl;
        return 1;
    }

    return 0;
}
