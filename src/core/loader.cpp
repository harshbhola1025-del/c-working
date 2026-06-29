#include "core/loader.hpp"
#include <iostream>

namespace Core::Loader {

ExecutableLoader::ExecutableLoader() : m_entry_point(0) {
    // Allocate some mock memory for the guest (e.g., 64MB for basic testing)
    m_guest_memory.resize(64 * 1024 * 1024);
}

ExecutableLoader::~ExecutableLoader() = default;

bool ExecutableLoader::Load(const std::string& filepath) {
    std::cout << "Attempting to load executable: " << filepath << std::endl;

    // Naive extension check
    if (filepath.ends_with(".nro")) {
        return LoadNRO(filepath);
    } else if (filepath.ends_with(".nsp")) {
        return LoadNSP(filepath);
    }

    std::cerr << "Unsupported file format." << std::endl;
    return false;
}

bool ExecutableLoader::LoadNRO(const std::string& filepath) {
    std::cout << "[Loader] Mock loading NRO file: " << filepath << std::endl;
    // In a real scenario, we would read the NRO header, map the Text, RoData, and Data segments
    // into m_guest_memory at their respective virtual addresses, and set m_entry_point.
    m_entry_point = 0x7100000000; // Mock base address
    return true;
}

bool ExecutableLoader::LoadNSP(const std::string& filepath) {
    std::cout << "[Loader] Mock loading NSP file: " << filepath << std::endl;
    // In a real scenario, we would parse the NCA filesystem, extract the main NSO from the ExeFS,
    // decompress it, map it into guest memory, and parse NPDM for capabilities.
    m_entry_point = 0x08000000; // Mock base address
    return true;
}

uint64_t ExecutableLoader::GetEntryPoint() const {
    return m_entry_point;
}

} // namespace Core::Loader
