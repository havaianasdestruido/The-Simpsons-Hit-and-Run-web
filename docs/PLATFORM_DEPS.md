# PLATFORM_DEPS — inventário de dependências de plataforma e estratégia (PHASE 00)

> **Critério de saída da PHASE 00:** *"todas as dependências de plataforma listadas
> e cada uma com estratégia definida (substituir, emular ou remover)."*
> Este documento é essa lista. Cada linha tem: **onde**, **quantas ocorrências**,
> **estratégia** (Substituir / Emular / Remover / Manter) e **fase** em que será feita.
>
> Legenda de estratégia:
> - **SUBSTITUIR** — função nativa nova (WebGPU, WebAudio, WebInput…).
> - **EMULAR** — implementação de compatibilidade na camada `platform/`.
> - **REMOVER** — não é preciso no navegador; apagar/`#if 0` atrás de `#ifdef`.
> - **MANTER** — portável, sem ação.
>
> Notas de plataforma usadas: `RAD_WIN32` = alvo do port (PC); `RAD_PS2`, `RAD_GAMECUBE`, `RAD_XBOX` = ramos que devem ficar **fora** do build do navegador.

---

## 1. Bibliotecas da engine (todas ausentes do repositório)

| Biblioteca | Usos no `game/code` | Headers exigidos | Estratégia | Fase |
|---|---|---|---|---|
| `pure3d` (cena, `.p3d`, animação, inventário) | 1.424 `p3d::`, 517 `tEntity`, 431 `tDrawable`, 275 `tShader`, 225 `tSprite` | 109 | **Obter o código-fonte** e compilar para wasm (é RadEngine/Pure3D pública em parte). **Não** reescrever do zero. | 01 (bloqueia 04–05) |
| `pddi` (interface gráfica + impl. D3D8 em DLL) | 78 símbolos `pddi*`, 66 enums `PDDI_*`, 33 chamadas `pddi->*` distintas | 11 | **SUBSTITUIR a implementação** por backend WebGPU, mantendo a **interface** `pddi` intacta | 04–05 |
| `sim` (`simcollision`/`simcommon`/`simphysics`) | 808 `sim::`, `simState`, `simCollisionObject` | 34 | Obter fonte; portar (só portabilidade) | 01, 08 |
| `radcore` (arquivo, memória, thread, tempo, objeto, debug) | `radFile*` 168 · `radMemory*` 180 · `radTime*` 168 · `radDbg*` | 30 | Obter fonte; **reimplementar só os backends de SO** (memória/thread/tempo/arquivo) | 01–02 |
| `radmath` (`rmt::`) | 5.585 | 11 | Obter fonte; portar (math puro) | 01 |
| `radsound` (+ `radmusic`) | 167 `radSound*` | 4 + 4 | Obter fonte; **SUBSTITUIR** HAL por WebAudio | 06 |
| `radmovie` (player Bink `.rmv`) | 18 `radMovie*` | 1 | **SUBSTITUIR** por WebCodecs / decodificador; depende de R-06 | 06 |
| `radscript` + typelib (`srrtypes.typ`) | 5 `radScript*`, interpretador de `.mfk` | 5 | Obter fonte; typelib é **gerada no pre-link por `ridl.exe`** (binário Windows ausente) → precisa rodar sob wine ou reimplementar o `ridl` | 01, 08 |
| `radload` | 26 | — | Obter fonte; portar | 01 |
| `radcontent` | 1.373 refs (`.d`) | 7 | Obter fonte; portar | 01 |
| `scrooby` (GUI) | 1.965 `Scrooby`, `page.h`, `screen.h`, `group.h`, `text.h`, `sprite.h`, `layer.h` | 23 (include **sem** prefixo, via `libs/scrooby/inc`) | Obter fonte; portar | 01, 05 |
| `choreo` (animação/locomotion) | 136 `choreo::` | 18 | Obter fonte; portar | 01, 08 |
| `poser` (pose/esqueleto) | 273 `tPose` | 7 | Obter fonte; portar | 01, 08 |
| **`radbuild/makefile`** (build system) | `include $(ROOTDIR)\radbuild\makefile` nos builds GC/PS2 | — | **REMOVER** — substituído por CMake (PHASE 01) | 01 |

> **Decisão explícita da PHASE 00:** a estratégia para a engine **não é** "reimplementar
> do zero". Reconstruir 253 headers a partir de ~1.532 `#include` distintos seria uma reescrita
> não verificável. A única estratégia viável é **obter o fonte da RadEngine/Pure3D** e,
> sobre ele, trocar *apenas* os backends de plataforma (`pddi`→WebGPU, `radsound`→WebAudio,
> `radmovie`→WebCodecs, `radcore`→POSIX/Emscripten). Ver `RISKS.md#R-01`/`R-02`.

---

## 2. Headers de sistema e dependências de SO

### 2.1 Windows / Xbox

| Dependência | Arquivos | Ocorrências | Estratégia | Fase |
|---|---|---|---|---|
| `<windows.h>` | `main/game.cpp:33`, `main/win32platform.h:20`, `memory/memoryutilities.cpp:19` | 3 arquivos | **EMULAR** — `platform/web/platform.h`; `main/win32platform.*` sai do build | 02 |
| `<dinput.h>` (DirectInput 8) | `input/Gamepad.cpp`, `Keyboard.cpp`, `Mouse.cpp`, `SteeringWheel.cpp`, `forceeffect.h`, `usercontrollerWin32.cpp` | 6 arquivos, `DIEFFECT` 1 | **SUBSTITUIR** — `input/web/*` (KeyboardEvent/Pointer Lock/Gamepad API) | 07 |
| `<crtdbg.h>` | `memory/memoryutilities.cpp`, `memory/srrmemory.cpp` | 2 | **REMOVER** (asserts de debug do CRT) | 02 |
| `<malloc.h>` | `memory/memoryutilities.cpp`, `memory/srrmemory.cpp` (PS2), `mission/ufo/ufo.cpp` | 3 | **MANTER** — Emscripten fornece `<malloc.h>` | 02 |
| `<xtl.h>`, `<typeinfo.h>` | ramos `RAD_XBOX` | 2 | **REMOVER** (fora do build) | 01 |
| `<dolphin.h>`, `<dolphin/*.h>` | ramos `RAD_GAMECUBE` | 7 headers | **REMOVER** | 01 |
| `<eekernel.h> <eetypes.h> <libcdvd.h> <libgraph.h> <libpad.h> <libscf.h> <libsn.h> <libmtap.h> <liblgdev.h> <sifcmd.h> <sifdev.h> <sifrpc.h>` | ramos `RAD_PS2` | 12 headers | **REMOVER** | 01 |

> ⚠️ Esses headers de console só aparecem dentro de `#ifdef RAD_PS2`/`RAD_GAMECUBE`/`RAD_XBOX`, portanto **não bloqueiam** o build `RAD_WIN32`-equivalente.

### 2.2 APIs de sistema chamadas diretamente (não via engine)

| API | Arquivo:linha | Estratégia | Fase |
|---|---|---|---|
| `CreateWindow` / `RegisterClass` / `WndProc` / `AdjustWindowRect` / `GetSystemMetrics` / `LoadIcon` / `ShowCursor` / `SetCursor` | `main/win32platform.cpp` (1.500–1.800) | **SUBSTITUIR** — canvas fullscreen | 02 |
| `CreateMutex` + `FindWindow` + `SetForegroundWindow` (instância única) | `main/win32platform.cpp:266-292` | **REMOVER** | 02 |
| `PeekMessage` / `TranslateMessage` / `DispatchMessage` | `main/game.cpp:505-529` | **REMOVER** — o loop do navegador é o driver | 02 |
| `SetTimer` / `KillTimer` / `WM_TIMER` | `main/win32platform.cpp:1750,1961`, mouse-tracking | **REMOVER** | 02/07 |
| `GetCursorPos` / `SetCursorPos` / `ClipCursor` | `main/win32platform.cpp` | **SUBSTITUIR** — Pointer Lock | 07 |
| `MessageBox` | 5 usos (erros fatais) | **EMULAR** — overlay HTML/log | 02 |
| `GlobalMemoryStatus` / `MEMORYSTATUS` | `memory/memoryutilities.cpp:464,567` | **EMULAR** — teto fixo configurável | 02 |
| `LoadLibrary`/`GetProcAddress` p/ carregar `pddidx8*.dll` | `main/win32platform.cpp:157-165`, `tContextInitData::PDDIlib` | **REMOVER** — link estático ao backend WebGPU | 04 |
| `radDbgComTargetInitialize(WinSocket, …)` (debug-comm TCP) | `main/win32platform.cpp:425` | **REMOVER** — ou WebSocket opcional p/ o console | 02 |
| `radDebugConsoleCreate` (janela de console Win32) | `console/console.cpp:300` | **EMULAR** — console HTML/DevTools | 02 |
| `GetLastError` / `ERROR_ALREADY_EXISTS` | `main/win32platform.cpp:267` | **REMOVER** | 02 |

### 2.3 Bibliotecas de link (`.vcproj`)

```
dsound.lib  dxguid.lib  winmm.lib  dinput8.lib  wsock32.lib  odbc32.lib  odbccp32.lib
```
| Lib | Origem | Estratégia |
|---|---|---|
| `dsound.lib` | DirectSound (via `radsound_win32`) | **SUBSTITUIR** (WebAudio) |
| `dxguid.lib` | GUIDs DirectX | **REMOVER** |
| `winmm.lib` | `timeGetTime`/timers | **REMOVER** (`performance.now`) |
| `dinput8.lib` | DirectInput | **SUBSTITUIR** (Gamepad/Keyboard APIs) |
| `wsock32.lib` | só debug-comm | **REMOVER** |
| `odbc32.lib` / `odbccp32.lib` | legado do template do projeto | **REMOVER** |

### 2.4 Toolchain / flags de build MSVC

| Item | Evidência | Estratégia | Fase |
|---|---|---|---|
| VS .NET 2003 solution (`.vcproj Version="7.00"`) + upgrade VS2013 (`.vcxproj`) | `game/build/win32/SRR2.*` | **REMOVER** — CMake gera Ninja/Make | 01 |
| PCH forçado (`/FIpchsrr2.h`) | `SRR2.vcproj`, `SRR2.log` | **EMULAR** — `target_precompile_headers()` | 01 |
| `/MTd` (CRT estático debug), `/GS`, `/EHsc`, `/GR`, `/fp:precise` | `SRR2.log` | traduzir para clang (`-fexceptions -frtti -ffp-contract=off`) | 01 |
| `pre-link: ridl.exe -I… -O..\cd\pc\sound\typ\srrtypes.typ` | `SRR2.vcproj` | **EMULAR** — gerar typelib sem o binário (wine ou reimplementação) | 01/08 |
| `#pragma warning`, `#pragma error` (inválido), `throw()` specs, `std::binary_function`, `__int64` | ver `ARCHITECTURE.md §5` | ajustes cirúrgicos atrás de `#ifdef __EMSCRIPTEN__` | 01 |
| `__attribute__((aligned(16)))` | `render/IntersectManager/IntersectManager.cpp` | **MANTER** (já é GCC/Clang) | 01 |
| Builds PS2 (make + `files.txt`), GC (Metrowerks), Xbox | `game/build/{ps2,gc,xbox}` | **REMOVER** do escopo | 01 |

---

## 3. Dependências de dados / conteúdo

| Conteúdo | Presente? | Estratégia | Fase |
|---|---|---|---|
| `.p3d` de cenário (níveis) | ⚠️ 1.784 (subconjunto do pipeline) | Lidos do **usuário** (regra do projeto); `.p3d` do repo servem de amostra para testes | 03 |
| `.p3d` de front-end / personagens / carros | ❌ 0 | do **usuário** | 03 |
| `.rcf` (cement libraries) | ❌ 0 | do **usuário**; **formato a engenheirar** | 03 |
| `.rsd` | ❌ 0 | do **usuário** | 03/06 |
| `.rmv` (Bink) | ❌ 0 | do **usuário** + conversão/WebCodecs | 06 |
| `.mfk` | ⚠️ 104 (levels 1–2 + general) | do **usuário** (levels 3–7) | 08 |
| Texturas `.bmp/.tga/.png` | ❌ 0 (já embutidas nos `.p3d`) | — | 03 |
| Saves / `simpsons.ini` | gerados em runtime | **SUBSTITUIR** por OPFS/IndexedDB | 03/08 |
| Fontes | ✅ `defaultfont.h` (8×8) + `ADLIBN.TTF` | **MANTER** | 05 |

---

## 4. Formato por formato: onde é lido e o que precisa ser feito

| Formato | Leitor atual | Estado | Ação |
|---|---|---|---|
| `.p3d` | `tChunkFile` + `P3DFileHandler` + 20 `*Loader` | engine ausente | **ler** do FS do usuário via `radFile` → `tChunkFile` (interface mantida); formato **já validado** em 1.784 arquivos (ver `ARCHITECTURE.md §10.1`) |
| `.rcf` | `radFileRegisterCementLibrary` (`LoadingManager`, máx. **10** libs fora do Xbox / **15** no Xbox) | formato desconhecido | **engenheirar** do arquivo real: tabela de diretório + offsets + tamanho comprimido, "cement file" da Radical |
| `.rsd` | `radSoundRsdFileDataSourceCreate` | formato desconhecido | engenheirar (descritor de clipe: codec, canais, taxa, offset/tamanho no `.rcf`) |
| `.rmv` | `IRadMoviePlayer` (radmovie) | Bink proprietário | **não decodificar Bink in-WASM**; ver `RISKS.md#R-06` |
| `.mfk` | `missionscriptloader.cpp` (5.678 l.) + `radscript` | texto, mas **API de script** vem da typelib gerada | precisa da typelib `srrtypes.typ` → resolver `ridl` |
| `.typ` | gerado por `ridl.exe` no pre-link | binário ausente | rodar `ridl` sob wine (Windows-only) ou reimplementar o gerador |
| `.ini` | `GameConfigManager` via `radFile*Sync` | portável | mapear para OPFS |
| saves | `MemoryCardManager` (ramos por plataforma) | portável no ramo Win32 | mapear para IndexedDB, manter formato |

---

## 5. Ordem de substituição (o que a PHASE 01–02 precisa tocar primeiro)

```
[pddi DLL] ─► backend WebGPU           (PHASE 04/05)
[radsound] ─► WebAudio/AudioWorklet    (PHASE 06)
[radmovie] ─► WebCodecs                (PHASE 06)
[dinput]   ─► Web Input                (PHASE 07)
[Win32]    ─► platform/web (canvas, loop, tempo, memória)  (PHASE 02)
[radFile]  ─► OPFS/WASMFS              (PHASE 03)
[radscript/ridl] ─► typelib + interp.  (PHASE 08)
```

**Nada disso pode começar antes de a engine (item §1) existir no build.** Essa é a
conclusão operacional da PHASE 00 — ver `RISKS.md#R-01`.
