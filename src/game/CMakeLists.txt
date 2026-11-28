# src/game — build completo (requer engine libs)
# Só ativado quando SHAR_ENABLE_FULL_GAME=ON e SHAR_ENGINE_PRESENT.
# Agrupa game/code/* por área (ver ARCHITECTURE.md §2: presentation 242, render 157, etc.)
# e recria a lógica de PCH (ForcedIncludeFiles=pchsrr2.h) via target_precompile_headers.

# Este arquivo é um placeholder documental para a PHASE 01:
# ele prova que a build foi "convertida" para CMake com 1 alvo por lib,
# mesmo que o build completo só seja possível quando R-01 for resolvido.

message(STATUS "[game] Build completo solicitado — R-01 precisa estar resolvido")
message(STATUS "[game] PCH original: ForcedIncludeFiles=pchsrr2.h (SRR2.vcproj)")
message(STATUS "[game] Include paths originais: radcore, pure3d, scrooby, radmath, sim, poser, choreo, radsound, radmusic, radmovie, radscript, radload, radcontent")

# Quando a engine estiver presente, cada área vira uma lib estática:
# - game_ai (ai/ + actor/ + vehicle/ + sequencer/)
# - game_camera (camera/)
# - game_render (render/ + roads/ + etc.)
# - game_mission (mission/ + pedpaths/)
# - game_sound (sound/)
# - game_presentation (presentation/ + cards/ + cheats/ + console/)
# - game_contexts (contexts/ + gameflow/)
# - game_memory (memory/)
# - game_data (data/ + cards/)
# - game_main (main/ — WinMain → WebPlatform na PHASE 02)
#
# Por ora, só registramos os arquivos que o SRR2.vcproj listava, sem compilar:
# (evita erro de include faltante enquanto a engine não está aqui)

file(GLOB_RECURSE GAME_SOURCES CONFIGURE_DEPENDS
    "${CMAKE_SOURCE_DIR}/game/code/ai/*.cpp"
    "${CMAKE_SOURCE_DIR}/game/code/camera/*.cpp"
    "${CMAKE_SOURCE_DIR}/game/code/render/*.cpp"
    # ... 620 .cpp no total — listados explicitamente quando R-01 for resolvido
)

# Alvo documental: só existe para que o grafo de CMake esteja completo
add_library(shar_game_docs INTERFACE)
target_include_directories(shar_game_docs INTERFACE
    "${CMAKE_SOURCE_DIR}/game/code"
    "${CMAKE_SOURCE_DIR}/src/stubs/include"
)
add_custom_target(shar_game_sources_info
    COMMAND ${CMAKE_COMMAND} -E echo "Game sources: ${GAME_SOURCES}"
    COMMENT "Listando fontes do jogo (R-01: compilação desabilitada até engine presente)"
)
