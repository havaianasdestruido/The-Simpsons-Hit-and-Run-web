// src/web/stubs_audio.cpp — stub de áudio PHASE 01
// PHASE 06: radsound/radmusic → Web Audio API + AudioWorklet
//   - Decodificação de .rsd/.rcf em C++ (WASM) → ring buffer → Worklet
//   - Streaming de música/diálogos, 3D positional, volume/pan, autoplay policy
#include "stubs.h"
#include <cstdio>
#if defined(__EMSCRIPTEN__)
#include <emscripten/emscripten.h>
#endif

void AudioStub::init() {
    printf("[AudioStub] init() — WebAudio stub (PHASE 06 o implementará)\n");
#if defined(__EMSCRIPTEN__)
    EM_ASM({
        try {
            const ctx = new (window.AudioContext || window.webkitAudioContext)();
            console.log('[AudioStub] AudioContext criado: state=' + ctx.state + ' sampleRate=' + ctx.sampleRate);
            console.log('[AudioStub] (PHASE 01 stub confirma autoplay policy: será retomado no gesto de seleção de assets da PHASE 03)');
            ctx.close();
        } catch(e) {
            console.log('[AudioStub] AudioContext não disponível (esperado sem gesto do usuário): ' + e.message);
        }
    });
#endif
}
void AudioStub::shutdown() { printf("[AudioStub] shutdown()\n"); }
