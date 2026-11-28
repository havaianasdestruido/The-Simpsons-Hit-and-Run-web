// src/web/stubs_graphics.cpp — stub gráfico PHASE 01
// PHASE 04: pddi/webgpu (GPUAdapter, swapchain, pipelines, ring buffers)
// PHASE 05: ubershader WGSL + culling + batching + qualidade configurável
// Aqui apenas validamos que o canvas existe; o render real é feito por JS
// no mainLoop() como prova de integração JS↔WASM.

#include "stubs.h"
#include <cstdio>
#if defined(__EMSCRIPTEN__)
#include <emscripten/emscripten.h>
#endif

void GraphicsStub::init() {
    printf("[GraphicsStub] init() — backend WebGPU stub (PHASE 04 o implementará)\n");
#if defined(__EMSCRIPTEN__)
    EM_ASM({
        if (navigator.gpu) {
            console.log('[GraphicsStub] WebGPU disponível — pronto para PHASE 04');
        } else {
            console.log('[GraphicsStub] WebGPU indisponível nesta PHASE — usando 2D canvas fallback');
        }
    });
#endif
}

void GraphicsStub::shutdown() { printf("[GraphicsStub] shutdown()\n"); }
void GraphicsStub::beginFrame() {}
void GraphicsStub::endFrame() {}
