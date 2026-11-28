# src/stubs — stubs temporários para as 12 libs da engine ausentes (R-01)
# Cada lib vira um alvo INTERFACE ou STATIC com headers stub que fecham o link.
# Na PHASE 01 esses stubs permitem que o toolchain CI valide o build WASM
# mesmo sem a RadEngine fonte.  Serão substituídos pelas libs reais quando
# R-01 for resolvido (ver docs/TOOLCHAIN.md §5).

# Diretório onde geramos headers stub que espelham o include path original
set(STUB_INCLUDE_DIR "${CMAKE_SOURCE_DIR}/src/stubs/include")
file(MAKE_DIRECTORY "${STUB_INCLUDE_DIR}")

# Função auxiliar: cria uma lib stub com um .cpp mínimo
function(shar_add_stub_lib name)
    add_library(${name} STATIC "${CMAKE_CURRENT_SOURCE_DIR}/stub_${name}.cpp")
    target_include_directories(${name} PUBLIC
        "${STUB_INCLUDE_DIR}"
        "${CMAKE_SOURCE_DIR}/src/stubs/include/${name}"
    )
    target_compile_definitions(${name} PUBLIC RAD_WIN32 RAD_PC RAD_EMSCRIPTEN)
    set_target_properties(${name} PROPERTIES
        OUTPUT_NAME ${name}
        ARCHIVE_OUTPUT_DIRECTORY "${CMAKE_BINARY_DIR}/lib"
    )
endfunction()

shar_add_stub_lib(radcore)
shar_add_stub_lib(radmath)
shar_add_stub_lib(pure3d)
shar_add_stub_lib(sim)
shar_add_stub_lib(scrooby)
shar_add_stub_lib(choreo)
shar_add_stub_lib(poser)
shar_add_stub_lib(radsound)
shar_add_stub_lib(radmusic)
shar_add_stub_lib(radmovie)
shar_add_stub_lib(radscript)
shar_add_stub_lib(radload)
shar_add_stub_lib(radcontent)

# pddi é parte de pure3d mas o SRR2.vcproj linkava via DLL dinâmica;
# na web vira backend estático (PHASE 04).  Stub aqui fecha o link.
add_library(pddi STATIC "${CMAKE_CURRENT_SOURCE_DIR}/stub_pddi.cpp")
target_include_directories(pddi PUBLIC "${STUB_INCLUDE_DIR}")
target_compile_definitions(pddi PUBLIC RAD_WIN32 RAD_PC RAD_EMSCRIPTEN)

message(STATUS "[Stubs] 13 libs stub configuradas (12 engine + pddi)")
