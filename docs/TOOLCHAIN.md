# TOOLCHAIN — PHASE 01: Toolchain, build system e CI

> Este documento fecha as tarefas da PHASE 01 que exigem decisão explícita:
> versão do Emscripten, flags base, wasm32 vs memory64, COOP/COEP e lista de
> débitos de portabilidade.  Tudo aqui é verificável por CI (ver `tests/`).

---

## 1. Emscripten fixado

| Item | Valor | Onde verificar |
|------|-------|----------------|
| **Versão** | **3.1.68** | `emsdk_version.txt` + `build.yml` (`EMSDK_VERSION`) |
| Instalação | `mymindstorm/setup-emsdk@v14` com cache (`actions/cache@v4`) | `.github/workflows/build.yml` |
| Toolchain file | `cmake/ToolchainEmscripten.cmake` delega para `$EMSDK/upstream/emscripten/cmake/Modules/Platform/Emscripten.cmake` | `cmake/ToolchainEmscripten.cmake` |
| Atualização | Trocar em **dois lugares** (arquivo + workflow) e abrir PR com `emcc --version` no log | `docs/TOOLCHAIN.md` (este arquivo) |

**Por que 3.1.68?** É a última minor estável com WebGPU (`-sUSE_WEBGPU`) ainda atrás de flag e com pthreads maduro.  Versões 4.x mudam o binding de WebGPU; quando migrarmos, o preset `wasm-webgpu` será o primeiro a quebrar e sinalizará a mudança.

---

## 2. wasm32 vs memory64 — decisão PHASE 01

| Pergunta | Medição | Decisão |
|----------|---------|---------|
| Teto de heaps do jogo (Win32 release) | **25,96 MB** (`srrmemory.cpp` via `audit.py`) | — |
| Teto debug | 40,96 MB | — |
| Limite wasm32 | **4.096 MB** | — |
| Folga | **~100×** (release) / ~100× (debug) | — |
| Conclusão | **wasm32 basta; memory64 é desnecessário** | `RISKS.md#R-21` mitigado |

**Evidência reproduzível:**

```bash
python3 baseline/tools/audit.py
# heap Win32 top-level (release) : 25.96 MB
# heap Win32 top-level (debug)   : 40.96 MB
# limite wasm32                  : 4096 MB (folga ~100x)
```

O build usa `INITIAL_MEMORY=32MB` + `ALLOW_MEMORY_GROWTH=1` até `MAXIMUM_MEMORY=256MB` (folga 10× sem pagar custo de 64-bit pointers).  Migrar para memory64 só faria sentido se o streaming de assets exigisse buffers >4 GB — não esperado (ver `RISKS.md#R-05`).

Flags relevantes (ver `cmake/Flags.cmake`):

```
-sWASM=1 -sALLOW_MEMORY_GROWTH=1 -sINITIAL_MEMORY=32MB -sMAXIMUM_MEMORY=256MB -sSTACK_SIZE=1MB
```

---

## 3. Flags base e presets

| Preset | Flags | Quando usar |
|--------|-------|-------------|
| `wasm-release` | `-O3 -flto` + wasm-opt, `WASM=1`, `ALLOW_GROWTH=1` | **CI / Pages** (default) |
| `wasm-debug` | `-O0 -g3 -gsource-map -sASSERTIONS=1 -sSAFE_HEAP=1` | Desenvolvimento local |
| `wasm-threads` | `+ -pthread -sPTHREAD_POOL_SIZE=4 -sPROXY_TO_PTHREAD=1 -sSHARED_MEMORY=1` | PHASE 02+ (áudio streaming) |
| `wasm-webgpu` | `+ -sUSE_WEBGPU=1` | PHASE 04 (pddi/webgpu) |
| `native-debug` | toolchain nativo, `SHAR_WASM=OFF` | Validação de portabilidade sem Emscripten |

**Uso local (sem Emscripten, só para checar compilação de stubs):**

```bash
cmake --preset native-debug && cmake --build build/native-debug
```

**Uso com Emscripten:**

```bash
emcmake cmake --preset wasm-release
cmake --build build/wasm-release
python3 -m http.server -d build/wasm-release/dist 8000
# abrir http://localhost:8000
```

---

## 4. COOP/COEP — SharedArrayBuffer e pthreads

**Regra:** `SharedArrayBuffer` (necessário para `-pthread`) só existe em contexto **cross-origin isolated** (`COOP: same-origin` + `COEP: require-corp`).

| Item | Status PHASE 01 | PHASE 02+ |
|------|------------------|-----------|
| pthreads habilitado? | **Não** (`SHAR_ENABLE_THREADS=OFF` por padrão) | Sim, quando `radsound` precisar de thread de streaming |
| Headers COOP/COEP | Via **service worker** (`public/coi-serviceworker.js`) — GitHub Pages não permite headers custom | Idem, ou hospedagem com headers (ex.: Cloudflare Pages `_headers`) |
| Implementação | `coi-serviceworker.js` (fork de `gzuidhof/coi-serviceworker`) intercepta `fetch` e injeta `COEP: require-corp` + `COOP: same-origin` | — |
| Verificação | `crossOriginIsolated` no console deve ser `true` após reload quando pthreads ON | — |
| Fallback sem isolamento | `sharedArrayBuffer` ausente → o código cai para modo single-thread (PHASE 01 já funciona) | — |

O `loader.js` loga `crossOriginIsolated` em toda carga para diagnóstico.

---

## 5. Stubs temporários — como o link fecha sem a engine

A engine `game/libs/*` (12 libs, 253 headers) está ausente do repositório (`RISKS.md#R-01` — bloqueio estrutural).  A PHASE 01 **não tenta** reimplementar a engine; ela prova o toolchain com stubs:

```
src/stubs/
├── CMakeLists.txt          # 1 alvo por lib (radcore, pure3d, sim, scrooby, choreo, poser, ...)
├── stub_radcore.cpp        # cada .cpp tem um símbolo shar_stub_<lib>_init()
├── stub_pure3d.cpp
├── ...
└── include/
    ├── radcore/raddebug.hpp  (stub)
    ├── p3d/pure3d.hpp        (stub)
    ├── scrooby/page.h        (stub)
    └── ...
```

Quando `game/libs/radcore/inc/radobject.hpp` e `game/libs/pure3d/p3d/pure3d.hpp` existirem, o `CMakeLists.txt` raiz detecta (`SHAR_ENGINE_PRESENT`) e troca os stubs pelas libs reais (ver `src/game/CMakeLists.txt` para o build completo futuro).

**Invariante:** `cmake --preset wasm-release` **sempre** gera `shar.wasm` — com ou sem engine.

---

## 6. Correções de Clang / lista de débitos

O código foi escrito para MSVC 7.00 (VS .NET 2003) com extensões.  A lista completa de débitos e a estratégia para cada um está em `docs/PHASE01_DEBT.md`:

- `throw(std::bad_alloc)` / `throw()` (8 ocorrências) → compilar em `gnu++14` (mantém throw specs como warning)
- `std::binary_function` (4) → idem, ou polyfill quando migrar para C++17
- `__int64` (1) → extensão GNU, ok em `gnu++14`
- `#pragma error(...)` (2) → typo original, substituído por `#error` na camada web
- `__attribute__((aligned(16)))` (10) → já é Clang, manter

Nenhum desses bloqueia a PHASE 01 porque o build mínimo não compila `game/code/*`; o build completo (quando habilitado) já traz os `target_compile_options` necessários.

---

## 7. Deploy estático

| Item | Valor |
|------|-------|
| Site | 100% estático, só `index.html` + `canvas` fullscreen, sem UI extra |
| Hospedagem | GitHub Pages (via `actions/deploy-pages@v4` + fallback `peaceiris/actions-gh-pages@v4` para branch `gh-pages`) |
| Artefato | `shar.wasm` + `shar.js` (upload-artifact `shar-wasm-release-wasm`) |
| Cache | `actions/cache@v4` para emsdk (chave `emsdk-3.1.68-<os>`) |
| COOP/COEP | `coi-serviceworker.js` (Pages não tem headers) |

**Verificação pós-deploy:** abrir `https://<user>.github.io/<repo>/` no Chrome latest, abrir DevTools, confirmar `main() chamado` no console e `shar.wasm` com magic `\0asm`.

