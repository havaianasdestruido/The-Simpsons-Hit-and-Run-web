# src/platform/web — placeholder para a PHASE 02
# Na PHASE 02, win32platform.cpp (72 KB) será substituído por este diretório:
#   web/platform.cpp (radTime, radFile, radThread sobre Emscripten)
#   web/window.cpp   (canvas, resize, DPR, fullscreen)
#   web/memory.cpp   (radMemory heaps → Emscripten heap)
# Na PHASE 01 só documentamos a intenção.

add_library(shar_platform_web INTERFACE)
target_include_directories(shar_platform_web INTERFACE "${CMAKE_CURRENT_SOURCE_DIR}")
message(STATUS "[platform/web] Placeholder PHASE 02 — ver ARCHITECTURE.md §9 e PLATFORM_DEPS.md §2.2")
