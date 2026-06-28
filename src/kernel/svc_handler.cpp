#include "kernel/svc_handler.hpp"
#include <iostream>

namespace Kernel {

SvcHandler::SvcHandler() = default;
SvcHandler::~SvcHandler() = default;

void SvcHandler::CallSvc(uint32_t svc_id) {
    std::cout << "[SVC] Called SVC 0x" << std::hex << svc_id << std::dec << std::endl;
    switch (svc_id) {
        case 0x01: SvcSetHeapSize(); break;
        case 0x02: SvcSetMemoryPermission(); break;
        case 0x03: SvcSetMemoryAttribute(); break;
        case 0x04: SvcMapMemory(); break;
        case 0x05: SvcUnmapMemory(); break;
        case 0x06: SvcQueryMemory(); break;
        case 0x07: SvcExitProcess(); break;
        case 0x08: SvcCreateThread(); break;
        case 0x09: SvcStartThread(); break;
        case 0x0A: SvcExitThread(); break;
        case 0x0B: SvcSleepThread(); break;
        case 0x0C: SvcGetThreadId(); break;
        case 0x0F: SvcCloseHandle(); break;
        case 0x18: SvcWaitSynchronization(); break;
        case 0x1F: SvcConnectToNamedPort(); break;
        case 0x21: SvcSendSyncRequest(); break;
        case 0x29: SvcGetProcessId(); break;
        default:
            std::cerr << "[SVC] Unimplemented SVC 0x" << std::hex << svc_id << std::dec << std::endl;
            break;
    }
}

void SvcHandler::SvcSetHeapSize() { std::cout << "SvcSetHeapSize stub" << std::endl; }
void SvcHandler::SvcSetMemoryPermission() { std::cout << "SvcSetMemoryPermission stub" << std::endl; }
void SvcHandler::SvcSetMemoryAttribute() { std::cout << "SvcSetMemoryAttribute stub" << std::endl; }
void SvcHandler::SvcMapMemory() { std::cout << "SvcMapMemory stub" << std::endl; }
void SvcHandler::SvcUnmapMemory() { std::cout << "SvcUnmapMemory stub" << std::endl; }
void SvcHandler::SvcQueryMemory() { std::cout << "SvcQueryMemory stub" << std::endl; }
void SvcHandler::SvcExitProcess() { std::cout << "SvcExitProcess stub" << std::endl; }
void SvcHandler::SvcCreateThread() { std::cout << "SvcCreateThread stub" << std::endl; }
void SvcHandler::SvcStartThread() { std::cout << "SvcStartThread stub" << std::endl; }
void SvcHandler::SvcExitThread() { std::cout << "SvcExitThread stub" << std::endl; }
void SvcHandler::SvcSleepThread() { std::cout << "SvcSleepThread stub" << std::endl; }
void SvcHandler::SvcGetThreadId() { std::cout << "SvcGetThreadId stub" << std::endl; }
void SvcHandler::SvcCloseHandle() { std::cout << "SvcCloseHandle stub" << std::endl; }
void SvcHandler::SvcWaitSynchronization() { std::cout << "SvcWaitSynchronization stub" << std::endl; }
void SvcHandler::SvcConnectToNamedPort() { std::cout << "SvcConnectToNamedPort stub" << std::endl; }
void SvcHandler::SvcSendSyncRequest() { std::cout << "SvcSendSyncRequest stub" << std::endl; }
void SvcHandler::SvcGetProcessId() { std::cout << "SvcGetProcessId stub" << std::endl; }

} // namespace Kernel
