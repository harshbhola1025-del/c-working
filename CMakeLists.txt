cmake_minimum_required(VERSION 3.20)
project(SwitchEmu VERSION 1.0.0 LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 20)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_EXTENSIONS OFF)

# Add include directories
include_directories(include)

# Find Vulkan
find_package(Vulkan REQUIRED)
include_directories(${Vulkan_INCLUDE_DIRS})

# Define sources
set(SOURCES
    src/main.cpp
    src/core/loader.cpp
    src/kernel/horizon.cpp
    src/kernel/kprocess.cpp
    src/kernel/kthread.cpp
    src/kernel/svc_handler.cpp
    src/video/vulkan_backend.cpp
    src/audio/audio_renderer.cpp
)

# Add executable
add_executable(SwitchEmu ${SOURCES})

# Link libraries
target_link_libraries(SwitchEmu PRIVATE ${Vulkan_LIBRARIES})
