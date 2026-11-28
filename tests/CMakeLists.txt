# tests — unit tests que rodam em Node (via Emscripten) e nativo
# PHASE 01: smoke test do loader + validação do .p3d parser sample

if(EMSCRIPTEN)
    # Teste wasm: compila um executável mínimo que roda em Node com -sEXIT_RUNTIME
    add_executable(test_smoke_wasm test_smoke.cpp)
    target_link_libraries(test_smoke_wasm PRIVATE radcore)
    set_target_properties(test_smoke_wasm PROPERTIES
        OUTPUT_NAME "test_smoke"
        SUFFIX ".js"
        RUNTIME_OUTPUT_DIRECTORY "${CMAKE_BINARY_DIR}/tests"
    )
    target_link_options(test_smoke_wasm PRIVATE
        -sEXIT_RUNTIME=1
        -sENVIRONMENT=node
        -sINVOKE_RUN=1
    )
    add_test(NAME smoke_wasm
        COMMAND node "${CMAKE_BINARY_DIR}/tests/test_smoke.js"
    )

    # Teste do parser P3D sample (valida baseline 1.784/1.784 do audit.py)
    add_executable(test_p3d_wasm test_p3d.cpp)
    target_include_directories(test_p3d_wasm PRIVATE "${CMAKE_SOURCE_DIR}/src/stubs/include")
    set_target_properties(test_p3d_wasm PROPERTIES
        OUTPUT_NAME "test_p3d"
        SUFFIX ".js"
        RUNTIME_OUTPUT_DIRECTORY "${CMAKE_BINARY_DIR}/tests"
    )
    target_link_options(test_p3d_wasm PRIVATE -sEXIT_RUNTIME=1 -sENVIRONMENT=node)
    add_test(NAME p3d_wasm COMMAND node "${CMAKE_BINARY_DIR}/tests/test_p3d.js")

    message(STATUS "[tests] Testes WASM configurados (node)")
else()
    # Fallback nativo: compila os mesmos testes com toolchain nativo
    # Útil para validar lógica sem Emscripten
    if(EXISTS "${CMAKE_CURRENT_SOURCE_DIR}/test_smoke.cpp")
        add_executable(test_smoke_native test_smoke.cpp)
        add_test(NAME smoke_native COMMAND test_smoke_native)
    endif()
    message(STATUS "[tests] Testes nativos configurados")
endif()

# Teste JS puro (não precisa compilar C++): valida loader + audit baseline
# Roda sempre, independente do toolchain
find_program(NODE_EXEC node nodejs)
if(NODE_EXEC)
    add_test(NAME loader_js
        COMMAND ${NODE_EXEC} "${CMAKE_CURRENT_SOURCE_DIR}/test_loader.mjs"
    )
    add_test(NAME audit_baseline
        COMMAND ${NODE_EXEC} "${CMAKE_CURRENT_SOURCE_DIR}/test_audit.mjs"
    )
    message(STATUS "[tests] Testes JS configurados (node=${NODE_EXEC})")
endif()
