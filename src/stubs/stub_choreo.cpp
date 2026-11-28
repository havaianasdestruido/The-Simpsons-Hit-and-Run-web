// src/stubs/stub_choreo.cpp — stub PHASE 01 para fechar o link
// Quando a engine real (game/libs/choreo) estiver presente, este arquivo é
// excluído do build (SHAR_ENGINE_PRESENT).  Ver docs/TOOLCHAIN.md §5.

#include <cstdio>

#if defined(__EMSCRIPTEN__)
#include <emscripten/emscripten.h>
#endif

extern "C" void shar_stub_choreo_init() {
    // Marcador para o linker: prova que a lib stub foi linkada
    // O console log confirma no build WASM que cada stub está presente.
}
