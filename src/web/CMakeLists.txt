# src/web — proof-of-toolchain mínimo (PHASE 01)
# Compila para shar.wasm via Emscripten e prova que:
#   - CMake + emcmake funcionam
#   - flags base (WASM, ALLOW_MEMORY_GROWTH, pthreads opcional) estão corretas
#   - index.html + loader.js + coi-serviceworker funcionam
#   - main() imprime no console (critério de saída da PHASE 01)

add_executable(shar
    main.cpp
    platform.cpp
    stubs_graphics.cpp
    stubs_audio.cpp
    stubs_movie.cpp
    stubs_input.cpp
    stubs_file.cpp
)

# Includes: o jogo real usaria game/code + engine libs; aqui usamos só stubs
target_include_directories(shar PRIVATE
    "${CMAKE_SOURCE_DIR}/src/stubs/include"
    "${CMAKE_SOURCE_DIR}/src/stubs/include/radcore"
    "${CMAKE_SOURCE_DIR}/src/web/include"
)

# Flags específicas do alvo
target_compile_definitions(shar PRIVATE
    RAD_WIN32
    RAD_PC
    RAD_EMSCRIPTEN
    SHAR_PHASE01=1
)

# Para fechar o link com as libs stub (mesmo que não usemos diretamente,
# elas provam que "um alvo por biblioteca estática" existe)
target_link_libraries(shar PRIVATE
    radcore
    radmath
    pure3d
    sim
    scrooby
    choreo
    poser
    radsound
    radmusic
    radmovie
    radscript
    radload
    radcontent
    pddi
)

# Saída: shar.js + shar.wasm no mesmo diretório
set_target_properties(shar PROPERTIES
    OUTPUT_NAME "shar"
    SUFFIX ".js"
    RUNTIME_OUTPUT_DIRECTORY "${CMAKE_BINARY_DIR}/dist"
)

# Link options adicionais do alvo (complementam cmake/Flags.cmake)
if(EMSCRIPTEN)
    target_link_options(shar PRIVATE
        --bind
        -sENVIRONMENT=web
        -sEXPORTED_RUNTIME_METHODS=['ccall','cwrap','UTF8ToString']
        -sINVOKE_RUN=1
        -lidbfs.js
    )

    # Para pthreads desabilitado na PHASE 01, não precisamos de COOP/COEP,
    # mas o loader já está preparado (coi-serviceworker.js).
    if(SHAR_ENABLE_THREADS)
        target_link_options(shar PRIVATE
            -sPTHREAD_POOL_SIZE=4
            -sPROXY_TO_PTHREAD=1
        )
    endif()

    # Quando WebGPU estiver habilitado (PRESET wasm-webgpu)
    if(SHAR_ENABLE_WEBGPU)
        target_link_options(shar PRIVATE -sUSE_WEBGPU=1)
    endif()
endif()

# Instalação para deploy (gh-pages)
install(FILES "${CMAKE_BINARY_DIR}/dist/shar.js"  DESTINATION "." OPTIONAL)
install(FILES "${CMAKE_BINARY_DIR}/dist/shar.wasm" DESTINATION "." OPTIONAL)

message(STATUS "[web] shar target configurado → ${CMAKE_BINARY_DIR}/dist/shar.{js,wasm}")
