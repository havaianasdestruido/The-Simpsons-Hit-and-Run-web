#pragma once
// src/web/platform.h — WebPlatform (PHASE 01 stub)
// Na PHASE 02 este arquivo vira a implementação real de radcore sobre
// POSIX/Emscripten: performance.now, sleep/yield, contadores, heap, etc.
// Ver ARCHITECTURE.md §9 e PLATFORM_DEPS.md §2.2

#include <cstdint>

class WebPlatform {
public:
    static void init();
    static void shutdown();
    static double nowMs();          // performance.now() wrapper
    static void sleepMs(int ms);    // emscripten_sleep quando ASYNCIFY (débito)
    static const char* name() { return "WebPlatform (Emscripten)"; }
};
