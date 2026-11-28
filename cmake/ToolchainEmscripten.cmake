# cmake/ToolchainEmscripten.cmake — wrapper fino sobre o toolchain do Emscripten
#
# Uso:
#   emcmake cmake -B build --preset wasm-release
#   # ou
#   emcmake cmake -DCMAKE_TOOLCHAIN_FILE=cmake/ToolchainEmscripten.cmake -DCMAKE_BUILD_TYPE=Release
#
# O emsdk expõe seu toolchain em $EMSDK/upstream/emscripten/cmake/Modules/Platform/Emscripten.cmake
# Delegamos para ele, mas fixamos políticas e flags-base da PHASE 01 aqui.
#
# Emscripten fixado: ver emsdk_version.txt (3.1.68).  O CI instala exatamente essa versão
# com cache; quebrar o pin exige revisão do docs/TOOLCHAIN.md.

cmake_minimum_required(VERSION 3.22)

# Se EMSDK não estiver no env, tenta localizar em lugares comuns
if(NOT DEFINED ENV{EMSDK} AND EXISTS "${CMAKE_CURRENT_LIST_DIR}/../emsdk/emsdk_env.sh")
    set(ENV{EMSDK} "${CMAKE_CURRENT_LIST_DIR}/../emsdk")
endif()

if(DEFINED ENV{EMSDK})
    set(EMSDK_ROOT "$ENV{EMSDK}")
else()
    # fallback: tenta emsdk do setup-emsdk action (cached)
    find_path(EMSDK_ROOT NAMES emcc emcc.py PATHS
        "$ENV{HOME}/emsdk"
        "/opt/emsdk"
        "C:/emsdk"
        NO_DEFAULT_PATH
    )
endif()

if(EMSDK_ROOT AND EXISTS "${EMSDK_ROOT}/upstream/emscripten/cmake/Modules/Platform/Emscripten.cmake")
    set(EMSCRIPTEN_TOOLCHAIN "${EMSDK_ROOT}/upstream/emscripten/cmake/Modules/Platform/Emscripten.cmake")
elseif(EXISTS "$ENV{EMSDK}/upstream/emscripten/cmake/Modules/Platform/Emscripten.cmake")
    set(EMSCRIPTEN_TOOLCHAIN "$ENV{EMSDK}/upstream/emscripten/cmake/Modules/Platform/Emscripten.cmake")
endif()

if(DEFINED EMSCRIPTEN_TOOLCHAIN)
    include("${EMSCRIPTEN_TOOLCHAIN}")
    message(STATUS "[Toolchain] Usando Emscripten toolchain: ${EMSCRIPTEN_TOOLCHAIN}")
else()
    # Se emcc estiver no PATH (setup-emsdk já ativou), o CMake detecta automaticamente
    message(STATUS "[Toolchain] EMSCRIPTEN_TOOLCHAIN não encontrado via EMSDK var — esperando emcc no PATH")
    # Não falha aqui: emcmake já define CMAKE_SYSTEM_NAME=Emscripten
endif()

# Políticas específicas da toolchain
set(CMAKE_SYSTEM_NAME Emscripten)

# Cross-compiling: não tentar executar binários wasm no host durante configure
set(CMAKE_CROSSCOMPILING_EMULATOR "node")

# Diretórios de busca: só no sysroot do emscripten
set(CMAKE_FIND_ROOT_PATH_MODE_PROGRAM NEVER)
set(CMAKE_FIND_ROOT_PATH_MODE_LIBRARY ONLY)
set(CMAKE_FIND_ROOT_PATH_MODE_INCLUDE ONLY)
set(CMAKE_FIND_ROOT_PATH_MODE_PACKAGE ONLY)
