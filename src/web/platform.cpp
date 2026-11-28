// src/web/platform.cpp — WebPlatform PHASE 01
#include "platform.h"
#include <cstdio>
#if defined(__EMSCRIPTEN__)
#include <emscripten/emscripten.h>
#endif

void WebPlatform::init() {
    printf("[WebPlatform] init() — %s (PHASE 01 stub, PHASE 02 implementa radcore)\n", name());
#if defined(__EMSCRIPTEN__)
    printf("[WebPlatform] Emscripten runtime: STACK_SIZE=1MB INITIAL_MEMORY=32MB MAXIMUM_MEMORY=256MB\n");
#endif
}

void WebPlatform::shutdown() {
    printf("[WebPlatform] shutdown()\n");
}

double WebPlatform::nowMs() {
#if defined(__EMSCRIPTEN__)
    return emscripten_get_now();
#else
    return 0.0;
#endif
}

void WebPlatform::sleepMs(int ms) {
#if defined(__EMSCRIPTEN__)
    emscripten_sleep(ms);
#else
    (void)ms;
#endif
}
