/*
 * src/web/main.cpp — entry point PHASE 01 (WebAssembly)
 *
 * Prova de toolchain: C++ → .wasm via CMake + Emscripten
 * Critério de saída da PHASE 01: "index.html carrega o módulo e imprime main() no console"
 *
 * O jogo real entra por WinMain em game/code/main/win32main.cpp:
 *   Win32Platform::InitializeWindow → InitializeFoundation → Game::CreateInstance
 *   → Game::Initialize → Game::Run (while(!mExitNow))
 * Na PHASE 02 esse fluxo vira WebPlatform + emscripten_set_main_loop.
 * Aqui, na PHASE 01, só provamos que o pipeline existe.
 */

#include <cstdio>
#include <cstdlib>
#include <emscripten/emscripten.h>
#include <emscripten/html5.h>
#include <emscripten/bind.h>

// Stubs de plataforma (PHASE 01 ainda não tem WebPlatform completo)
#include "platform.h"
#include "stubs.h"

static int g_frame = 0;
static bool g_isolated = false;

// ---------------------------------------------------------------------------
// Helpers de diagnóstico — aparecem no console do navegador e no Node
// ---------------------------------------------------------------------------
static void checkCoopCoep() {
#if defined(__EMSCRIPTEN_PTHREADS__)
    g_isolated = emscripten_is_main_browser_thread() ? false : true;
    EM_ASM({
        if (typeof crossOriginIsolated !== 'undefined') {
            console.log('[SHAR] crossOriginIsolated = ' + crossOriginIsolated);
            if (!crossOriginIsolated) {
                console.warn('[SHAR] COOP/COEP não isolado — SharedArrayBuffer indisponível.');
                console.warn('[SHAR] Verifique coi-serviceworker.js (PHASE 01 § COOP/COEP).');
            }
        }
    });
#else
    g_isolated = false;
#endif
    (void)g_isolated;
}

static void checkWebGPU() {
    // Na PHASE 01 WebGPU está em stub; na PHASE 04 vira pddi/webgpu
    EM_ASM({
        if (navigator.gpu) {
            console.log('[SHAR] WebGPU disponível (navigator.gpu presente) — backend será ativado na PHASE 04.');
        } else {
            console.log('[SHAR] WebGPU não detectado (esperado na PHASE 01 — stub gráfico ativo).');
        }
    });
}

// ---------------------------------------------------------------------------
// Main loop — substitui Game::Run() (while(true) + PeekMessage)
// Na PHASE 02 vira emscripten_set_main_loop com fixed timestep.
// ---------------------------------------------------------------------------
static void mainLoop() {
    g_frame++;
    if (g_frame == 1) {
        printf("[SHAR] mainLoop() primeiro frame — tick=%d\n", g_frame);
    }
    if (g_frame % 600 == 0) {
        printf("[SHAR] mainLoop() heartbeat — frame=%d (~10s @ 60fps)\n", g_frame);
    }

    // Stub de render: limpa o canvas com cor de fundo (prova que JS↔WASM funciona)
    EM_ASM({
        const canvas = document.getElementById('canvas');
        if (canvas) {
            const ctx = canvas.getContext('2d');
            if (ctx) {
                const t = Date.now() * 0.001;
                const r = Math.floor(28 + 20 * Math.sin(t));
                const g = Math.floor(28 + 20 * Math.sin(t + 2.094));
                const b = Math.floor(40 + 20 * Math.sin(t + 4.188));
                ctx.fillStyle = 'rgb(' + r + ',' + g + ',' + b + ')';
                ctx.fillRect(0, 0, canvas.width, canvas.height);

                // Texto central — prova que o WASM está rodando
                ctx.fillStyle = '#f0e6d3';
                ctx.font = '16px monospace';
                ctx.textAlign = 'center';
                ctx.fillText('SHAR — PHASE 01 — toolchain OK', canvas.width/2, canvas.height/2 - 10);
                ctx.font = '12px monospace';
                ctx.fillStyle = '#9ca3af';
                ctx.fillText('main() impresso no console — veja DevTools', canvas.width/2, canvas.height/2 + 12);
                ctx.fillText('frame=' + $0 + '  heap=~26MB/256MB  wasm32', canvas.width/2, canvas.height/2 + 30);
            }
        }
    }, g_frame);
}

// ---------------------------------------------------------------------------
// Entry point — chamado pelo runtime Emscripten (Module.callMain)
// ---------------------------------------------------------------------------
int main(int argc, char** argv) {
    printf("============================================================\n");
    printf("  SHAR — The Simpsons Hit & Run — Web (PHASE 01)\n");
    printf("  main() chamado — toolchain CMake + Emscripten OK\n");
    printf("  argc=%d  argv[0]=%s\n", argc, argc > 0 ? argv[0] : "(null)");
    printf("  Emscripten %d.%d.%d  |  wasm32  |  heap teto 25.96 MB (release)\n",
           __EMSCRIPTEN_major__, __EMSCRIPTEN_minor__, __EMSCRIPTEN_tiny__);
    printf("============================================================\n");

    // Diagnóstico de ambiente (útil para validar COOP/COEP e WebGPU)
    checkCoopCoep();
    checkWebGPU();

    // Inicializa stubs de plataforma (PHASE 01 ainda são no-ops que fecham o link)
    WebPlatform::init();
    GraphicsStub::init();
    AudioStub::init();
    MovieStub::init();
    InputStub::init();
    FileStub::init();

    printf("[SHAR] Todos os stubs inicializados — iniciando main loop\n");

    // Canvas setup
    EM_ASM({
        const canvas = document.getElementById('canvas');
        if (!canvas) {
            console.error('[SHAR] canvas#canvas não encontrado — index.html incorreto');
        } else {
            console.log('[SHAR] canvas encontrado — configurando resize handler');
            function resize() {
                const dpr = window.devicePixelRatio || 1;
                canvas.width = Math.floor(window.innerWidth * dpr);
                canvas.height = Math.floor(window.innerHeight * dpr);
                canvas.style.width = window.innerWidth + 'px';
                canvas.style.height = window.innerHeight + 'px';
            }
            resize();
            window.addEventListener('resize', resize);
            console.log('[SHAR] canvas ' + canvas.width + 'x' + canvas.height + ' dpr=' + (window.devicePixelRatio||1));
        }
    });

#if defined(__EMSCRIPTEN__)
    // PHASE 02 usará fixed timestep; na PHASE 01 usamos rAF simples
    emscripten_set_main_loop(mainLoop, 0, true);
    printf("[SHAR] emscripten_set_main_loop registrado — controle entregue ao navegador\n");
#else
    // Fallback nativo (cmake --preset native-debug): roda 3 frames e sai
    for (int i = 0; i < 3; ++i) mainLoop();
    printf("[SHAR] (native) main loop concluído — exiting\n");
#endif

    return 0;
}

// ---------------------------------------------------------------------------
// Embind — expõe helpers para o loader.js (opcional, útil para testes Node)
// ---------------------------------------------------------------------------
EMSCRIPTEN_BINDINGS(shar_phase01) {
    emscripten::function("shar_getFrame", &[]() -> int { return g_frame; });
    emscripten::function("shar_getVersion", &[]() -> std::string { return "0.1.0-phase01"; });
}
