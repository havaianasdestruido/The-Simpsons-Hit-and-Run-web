// src/web/stubs_file.cpp — stub de filesystem PHASE 01
// PHASE 03: radFile (cement library .rcf, .p3d) → WASMFS + OPFS/IndexedDB
//   - File System Access API (showDirectoryPicker) + fallback webkitdirectory
//   - Normalização de caminhos Windows (\, drives U:/T:/D:, case-insensitive)
//   - Persistência de saves/configs/keybinds em IndexedDB
#include "stubs.h"
#include <cstdio>
#if defined(__EMSCRIPTEN__)
#include <emscripten/emscripten.h>
#endif

void FileStub::init() {
    printf("[FileStub] init() — WASMFS/OPFS stub (PHASE 03 o implementará)\n");
#if defined(__EMSCRIPTEN__)
    EM_ASM({
        console.log('[FileStub] OPFS disponível: ' + (navigator.storage && navigator.storage.getDirectory ? 'sim' : 'não'));
        console.log('[FileStub] File System Access API (showDirectoryPicker): ' + (window.showDirectoryPicker ? 'sim' : 'não — fallback input webkitdirectory'));
        // Teste de persistência mínima: localStorage como proxy do IndexedDB futuro
        try {
            localStorage.setItem('shar.phase01', 'toolchain-ok');
            console.log('[FileStub] localStorage teste OK: ' + localStorage.getItem('shar.phase01'));
        } catch(e) { console.warn('[FileStub] storage indisponível: ' + e.message); }
    });
#endif
}
void FileStub::shutdown() { printf("[FileStub] shutdown()\n"); }
