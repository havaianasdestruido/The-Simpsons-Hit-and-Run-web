cmake_minimum_required(VERSION 3.22)

# ---------------------------------------------------------------------------
# PHASE 01 — Toolchain, build system e CI
# Este CMake substitui as soluções Visual Studio .NET 2003 (.vcproj) e os
# makefiles de PS2/GC/Xbox.  Cada biblioteca da engine vira um alvo estático
# + um executável final (shar.wasm).  Quando as 12 libs da engine estão
# ausentes (R-01), o build cai para o "proof-of-toolchain" mínimo que prova
# que C++ → WASM via Emscripten funciona.
# ---------------------------------------------------------------------------

project(SHAR
    VERSION 0.1.0
    DESCRIPTION "The Simpsons Hit & Run – Web (Emscripten/WebGPU)"
    LANGUAGES C CXX
)

# ---------------------------------------------------------------------------
# Opções
# ---------------------------------------------------------------------------
option(SHAR_WASM               "Build para WebAssembly (Emscripten)" ON)
option(SHAR_ENABLE_FULL_GAME   "Tentar compilar todo game/code/* (requer engine libs)" OFF)
option(SHAR_ENABLE_WEBGPU      "Habilitar backend WebGPU no wasm" OFF)
option(SHAR_ENABLE_THREADS     "Habilitar pthreads (SharedArrayBuffer + COOP/COEP)" OFF)
option(SHAR_ENABLE_TESTS       "Compilar e registrar testes unitários" ON)

# ---------------------------------------------------------------------------
# Padrão C++ — o código original foi escrito para MSVC 7.00 (VS .NET 2003)
# com C++98 + extensões.  Usamos gnu++14 para acomodar __int64, throw()
# specs e binary_function sem quebrar Clang/Emscripten.
# Ver docs/TOOLCHAIN.md §3 e PHASE01_DEBT.md
# ---------------------------------------------------------------------------
set(CMAKE_CXX_STANDARD 14)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_EXTENSIONS ON)   # permite __int64 como extensão GNU
set(CMAKE_C_STANDARD 11)
set(CMAKE_C_STANDARD_REQUIRED ON)

# Warnings
add_compile_options(-Wall -Wextra -Wno-unknown-pragmas)

# ---------------------------------------------------------------------------
# Detecção Emscripten
# ---------------------------------------------------------------------------
if(SHAR_WASM AND DEFINED ENV{EMSDK})
    message(STATUS "[SHAR] Emscripten SDK detectado em $ENV{EMSDK}")
endif()

if(EMSCRIPTEN)
    message(STATUS "[SHAR] Compilando com Emscripten ${EMSCRIPTEN_VERSION}")
    include(cmake/Flags.cmake)
endif()

# ---------------------------------------------------------------------------
# Estrutura de diretórios do jogo (extraída de SRR2.vcproj / SRR2.vcxproj)
# ---------------------------------------------------------------------------
# Include paths originais do projeto Win32 (PLATFORM_DEPS.md §2.4):
#   ..\\..\\libs\\radcore\\inc
#   ..\\..\\libs\\radmovie\\inc
#   ..\\..\\libs\\radsound\\inc
#   ..\\..\\libs\\radscript\\inc
#   ..\\..\\libs\\radmusic\\inc
#   ..\\..\\libs\\pure3d          (contém pddi)
#   ..\\..\\libs\\scrooby\\inc
#   ..\\..\\libs\\scrooby\\src
#   ..\\..\\libs\\radmath
#   ..\\..\\libs\\sim
#   ..\\..\\libs\\poser\\inc
#   ..\\..\\libs\\choreo\\inc
#   ..\\..\\libs\\radcontent\\inc
#   ..\\..\\code                (jogo)
#   ..\\..\\radcontent

# Decisão wasm32 vs memory64 — PHASE 01 (ver docs/TOOLCHAIN.md §2 e RISKS.md#R-21):
# Teto Win32 release ~25,96 MB → wasm32 com 4 GB (4096 MB) tem folga 100×.
# memory64 só se streaming >4 GB (não esperado) → mantemos wasm32.
set(SHAR_GAME_CODE_DIR "${CMAKE_SOURCE_DIR}/game/code")
set(SHAR_ENGINE_LIBS_DIR "${CMAKE_SOURCE_DIR}/game/libs")

# Verifica se a engine está presente (R-01)
if(EXISTS "${SHAR_ENGINE_LIBS_DIR}/radcore/inc/radobject.hpp"
   AND EXISTS "${SHAR_ENGINE_LIBS_DIR}/pure3d/p3d/pure3d.hpp")
    set(SHAR_ENGINE_PRESENT ON)
    message(STATUS "[SHAR] Engine libs encontradas em ${SHAR_ENGINE_LIBS_DIR} — habilitando build completo")
else()
    set(SHAR_ENGINE_PRESENT OFF)
    message(STATUS "[SHAR] Engine libs AUSENTES (R-01, esperado na PHASE 01) — build mínimo proof-of-toolchain")
endif()

# ---------------------------------------------------------------------------
# Alvos por biblioteca estática (1 alvo por lib + executável final)
# Quando a engine está ausente, cada lib vira um stub que fecha o link
# e permite que o CI valide o toolchain.
# ---------------------------------------------------------------------------

# Lista das 12 bibliotecas do include path original + auxiliares
set(SHAR_ENGINE_LIBS
    radcore
    radmath
    pure3d      # abriga pddi
    sim         # simcommon/simcollision/simphysics
    scrooby
    choreo
    poser
    radsound
    radmusic
    radmovie
    radscript
    radload
    radcontent
)

# Diretório de stubs (sempre existe)
add_subdirectory(src/stubs)

if(SHAR_ENGINE_PRESENT AND SHAR_ENABLE_FULL_GAME)
    # Build completo: inclui o código real do jogo
    add_subdirectory(src/game)          # agrupa game/code/* em libs por área
    add_subdirectory(src/platform/web)  # platform/web substitui win32platform.*
else()
    # Build mínimo (PHASE 01): prova que Emscripten + CMake funcionam
    add_subdirectory(src/web)
endif()

# ---------------------------------------------------------------------------
# Testes (rodam em Node via Emscripten)
# ---------------------------------------------------------------------------
if(SHAR_ENABLE_TESTS)
    enable_testing()
    add_subdirectory(tests)
endif()

# ---------------------------------------------------------------------------
# Instalação / artefatos
# ---------------------------------------------------------------------------
# O CI publica shar.wasm + shar.js como artifacts e faz deploy para gh-pages.
# Localmente: cmake --install build --prefix dist
install(DIRECTORY "${CMAKE_SOURCE_DIR}/public/"
        DESTINATION "."
        FILES_MATCHING PATTERN "*.html" PATTERN "*.js" PATTERN "*.json" PATTERN "*.wasm")

message(STATUS "[SHAR] Configurado: WASM=${SHAR_WASM}  ENGINE=${SHAR_ENGINE_PRESENT}  WEBGPU=${SHAR_ENABLE_WEBGPU}  THREADS=${SHAR_ENABLE_THREADS}  MODE=${CMAKE_BUILD_TYPE}")
