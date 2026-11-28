# cmake/Flags.cmake — flags-base do Emscripten (PHASE 01)
# Incluído quando EMSCRIPTEN é verdadeiro.
# Ver docs/TOOLCHAIN.md para decisões e tabela completa.

if(NOT EMSCRIPTEN)
    return()
endif()

# ---------------------------------------------------------------------------
# Flags de compilação (C/C++)
# ---------------------------------------------------------------------------

# Otimização: -O2 (debug/tune) / -O3 (release) — o jogo original usava /O2
# no Release (VS) e o orçamento de CPU do navegador exige O3+LTO.
if(CMAKE_BUILD_TYPE STREQUAL "Debug")
    add_compile_options(-O0 -g3 -gsource-map --source-map-base http://localhost:8000/)
    add_link_options(-O0 -g3 -gsource-map --source-map-base http://localhost:8000/)
else()
    add_compile_options(-O3)
    add_link_options(-O3)
endif()

# Portabilidade strict: desativar extensões que mudam FP determinism
# O arquivo ARCHITECTURE.md §9 mostra que a física depende de FP determinístico.
add_compile_options(-ffp-contract=off)
add_link_options(-ffp-contract=off)

# C++14 GNU — ver PHASE01_DEBT.md (throw specs, __int64, binary_function)
# O audit.py mediu 8 throw() specs, 4 binary_function, 1 __int64.
add_compile_options(-std=gnu++14)
add_compile_definitions(RAD_WIN32 RAD_PC RAD_EMSCRIPTEN __EMSCRIPTEN__=1)

# PCH do original (ForcedIncludeFiles=pchsrr2.h) — substituído por include
# explícito nos alvos que precisam dele; não forçamos PCH aqui para manter
# o build incremental simples.  Ver src/game/CMakeLists.txt para PCH opt-in.

# ---------------------------------------------------------------------------
# Flags de link Emscripten
# ---------------------------------------------------------------------------

# Essenciais (sempre)
add_link_options(
    -sWASM=1
    -sALLOW_MEMORY_GROWTH=1
    -sSTACK_SIZE=1MB
    -sINITIAL_MEMORY=32MB
    -sMAXIMUM_MEMORY=256MB
)

# O teto de heaps do jogo é ~26 MB (release) / ~41 MB (debug) — ver
# baseline/README.md e ARCHITECTURE.md §8.  Com 32 MB INITIAL + ALLOW_GROWTH
# até 256 MB temos folga ~10× sem pagar custo de memory64.
# Decisão wasm32 vs memory64: ver docs/TOOLCHAIN.md §2 — wasm32 basta.

# Exportes necessários
add_link_options(
    -sEXPORTED_RUNTIME_METHODS=['ccall','cwrap','UTF8ToString','stringToUTF8']
    -sEXPORTED_FUNCTIONS=['_main','_malloc','_free']
)

# Filesystem: WASMFS + OPFS preparation (PHASE 03)
# Na PHASE 01 ainda não usamos WASMFS; usamos MEMFS para o boot mínimo.
# As flags ficam documentadas aqui para a PHASE 03:
#   -sWASMFS=1 -sFORCE_FILESYSTEM=1 -lwasmfs_opfs -sWASMFS_CREATE_DIRECTORY

# ---------------------------------------------------------------------------
# WebGPU (PHASE 04) — opcional na PHASE 01
# ---------------------------------------------------------------------------
if(SHAR_ENABLE_WEBGPU)
    add_compile_options(-sUSE_WEBGPU=1)
    add_link_options(-sUSE_WEBGPU=1)
    message(STATUS "[Flags] WebGPU habilitado (-sUSE_WEBGPU=1)")
else()
    message(STATUS "[Flags] WebGPU desabilitado (PHASE 01: stub apenas)")
endif()

# ---------------------------------------------------------------------------
# Threads / pthreads (SharedArrayBuffer + COOP/COEP)
# ---------------------------------------------------------------------------
# O jogo não cria threads (RAD_PS2 não relevante; game/code tem 0
# radThreadCreateThread) mas radsound/radmovie podem.  Na PHASE 01
# mantemos threads OFF por padrão para não exigir COOP/COEP.
# Quando ON, o CI exige headers COOP/COEP via service worker.
if(SHAR_ENABLE_THREADS)
    add_compile_options(-pthread)
    add_link_options(
        -pthread
        -sPTHREAD_POOL_SIZE=4
        -sPROXY_TO_PTHREAD=1
        -sSHARED_MEMORY=1
    )
    message(STATUS "[Flags] pthreads=ON  POOL_SIZE=4  PROXY_TO_PTHREAD=1")
else()
    message(STATUS "[Flags] pthreads=OFF (sem COOP/COEP necessário na PHASE 01)")
endif()

# ---------------------------------------------------------------------------
# Asyncify — evitar; preferir emscripten_set_main_loop
# ---------------------------------------------------------------------------
# O loop original é while(!mExitNow) em Game::Run().  Na PHASE 02 ele vira
# emscripten_set_main_loop, que não precisa de ASYNCIFY.
# Só habilitar se algum loader síncrono exigir sleep bloqueante:
#   -sASYNCIFY=1 -sASYNCIFY_STACK_SIZE=8192
# Por ora, mantemos OFF e documentamos o débito.
# Ver docs/TOOLCHAIN.md §4 e RISKS.md#R-13.

# ---------------------------------------------------------------------------
# LTO / wasm-opt
# ---------------------------------------------------------------------------
if(CMAKE_BUILD_TYPE STREQUAL "Release")
    add_compile_options(-flto)
    add_link_options(-flto)
    # wasm-opt é invocado automaticamente pelo emcc em -O3
endif()

# ---------------------------------------------------------------------------
# Source maps / debug
# ---------------------------------------------------------------------------
if(CMAKE_BUILD_TYPE STREQUAL "Debug")
    add_link_options(-sASSERTIONS=1 -sSAFE_HEAP=1 -sSTACK_OVERFLOW_CHECK=1)
else()
    add_link_options(-sASSERTIONS=0)
endif()

message(STATUS "[Flags] Flags base aplicadas (BUILD_TYPE=${CMAKE_BUILD_TYPE})")
