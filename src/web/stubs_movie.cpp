// src/web/stubs_movie.cpp — stub de vídeo PHASE 01
// PHASE 06: radmovie (.rmv/Bink) → WebCodecs ou conversão no cliente
// O binário Xbox tem 16 seções BINK* (RISKS.md#R-06) — não decodificaremos Bink em WASM.
// Opções: (a) decodificar em WASM, (b) WebCodecs após conversão, (c) conversão única + cache OPFS
#include "stubs.h"
#include <cstdio>

void MovieStub::init() {
    printf("[MovieStub] init() — radmovie stub (PHASE 06; ?skipmovie suportado)\n");
}
void MovieStub::shutdown() { printf("[MovieStub] shutdown()\n"); }
