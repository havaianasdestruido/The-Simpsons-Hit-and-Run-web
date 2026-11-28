// src/web/stubs_input.cpp — stub de input PHASE 01
// PHASE 07: DirectInput/XInput → Web Input
//   - Teclado: KeyboardEvent.code (layout independente)
//   - Mouse: Pointer Lock API
//   - Gamepad: Gamepad API + rumble + presets Xbox/PS
//   - Remapeamento persistido em IndexedDB

#include "stubs.h"
#include <cstdio>
#if defined(__EMSCRIPTEN__)
#include <emscripten/emscripten.h>
#endif

void InputStub::init() {
    printf("[InputStub] init() — Web Input stub (PHASE 07 o implementará)\n");
#if defined(__EMSCRIPTEN__)
    EM_ASM({
        console.log('[InputStub] Gamepad API disponíveis: ' + (navigator.getGamepads ? 'sim' : 'não'));
        console.log('[InputStub] Keyboard.lock suportado: ' + (navigator.keyboard && navigator.keyboard.lock ? 'sim' : 'não'));
        // Registra listeners mínimos para provar que o JS do stub funciona
        window.addEventListener('keydown', (e) => {
            if (e.code === 'F12' || e.code === 'F5') return; // não interceptar devtools/refresh
            console.debug('[InputStub] keydown code=' + e.code);
        }, { once: true });
        window.addEventListener('click', () => {
            console.log('[InputStub] click detectado — gesto do usuário OK (necessário para AudioContext na PHASE 06)');
        }, { once: true });
    });
#endif
}
void InputStub::shutdown() { printf("[InputStub] shutdown()\n"); }
