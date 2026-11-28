# ARCHITECTURE — auditoria da árvore real do repositório (PHASE 00)

> Documento de auditoria, não de plano. Todo número aqui foi **medido** na árvore
> do repositório no commit base `be8e56b` (`main`) e pode ser reproduzido com os
> comandos listados no fim de cada seção (`§ Reproduzir`).
> Itens que **não** puderam ser verificados estão marcados como **hipótese**.

---

## 1. Resumo executivo

| Pergunta | Resposta medida |
|---|---|
| O que o repositório contém? | O **código de gameplay** (`game/code/`, 1.256 arquivos, ~393 mil linhas) + **artefatos de build antigos** + ferramentas DCC. |
| O que ele **não** contém? | **Todas as bibliotecas da engine**: os **12** diretórios do include path do projeto (`radcore` — que contém `radload` —, `radmovie`, `radsound`, `radscript`, `radmusic`, `pure3d` — que contém `pddi` —, `scrooby`, `radmath`, `sim` — com `simcommon`/`simcollision`/`simphysics` —, `poser`, `choreo`, `radcontent`) **e o build system da engine** (`game/libs/radbuild/makefile`). |
| Existe build nativo de referência reproduzível? | **Não.** Há *objetos* e *executáveis* antigos, mas nenhum binário foi gerado a partir desta árvore (ver §7 — o único `.exe` completo é de Xbox, de 2003, e os objetos de `win32/Release` são de um checkout com `headtoheadmanager.cpp` que não existe aqui). |
| Os assets do jogo estão no repositório? | **Parcialmente e de forma enviesada.** 1.824 arquivos `.p3d` (379,2 MB em `game/build/art` + 1,5 MB em `tools/`) são **saída intermediária do pipeline de arte** (`game/build/art/WORK/{EL,STORE}`), **não** o conteúdo do disco do jogo. Faltam front-end, personagens, carros, texturas-fonte, áudio (`.rcf`) e vídeo (`.rmv`): 0 arquivos `.rcf/.rsd/.rmv` rastreados. |
| Dá para compilar o jogo para WASM a partir deste repo, sozinho? | **Não.** Faltam **155 headers da engine** distintos exigidos por `#include` (253 caminhos distintos vistos nos `.d` de dependência), 12 bibliotecas e o build system da engine. PHASE 01 é **bloqueada** por PHASE 00 até essa questão ser resolvida (ver `RISKS.md#R-01`). |

**Consequência de planejamento:** as fases 01–10 do `PHASES.md` assumem uma árvore com engine. A realidade medida exige, antes de qualquer `.wasm`, uma decisão explícita sobre **de onde vem a engine** (`RISKS.md`, R-01/R-02) e sobre **de onde vêm os assets** (R-04/R-05).

---

## 2. Árvore real de diretórios

```
The-Simpsons-Hit-and-Run-web/
├── PHASES.md                  roteiro (10 fases)
├── README.md                  readme original do leak (não descreve o port)
├── .gitignore                 ignora documents/, Art/, game/libs, game/cd/*, exportart*
├── docs/                      ← criado nesta fase
├── baseline/                  ← criado nesta fase (referência de imagem)
│
├── game/
│   ├── code/                  ★ código do JOGO (o único código-fonte de verdade)
│   │   ├── ai/                atores, comportamentos, sequencer, IA de veículo
│   │   ├── atc/               "ambient traffic controller"? (1 loader + manager)
│   │   ├── camera/            23 câmeras (chase, follow, rail, static, ...)
│   │   ├── cards/             cartas colecionáveis
│   │   ├── cheats/            sistema de cheats
│   │   ├── console/           console de debug in-game + comandos
│   │   ├── constants/         enums e chunk-ids do jogo (srrchunks.h)
│   │   ├── contexts/          máquina de estados do jogo (bootup/FE/gameplay/...)
│   │   ├── data/              save/memcard, config (.ini), mundo persistente
│   │   ├── debug/             profiler, debug info
│   │   ├── events/            event manager
│   │   ├── font/              defaultfont.h (gerado do ADLIBN.TTF) + buildfont.bat
│   │   ├── gameflow/          orquestração de contexto (timestep!)
│   │   ├── input/             camada de input (DirectInput no win32)
│   │   ├── interiors/         interiores
│   │   ├── loading/           handlers de arquivo + loading manager
│   │   ├── main/              entrypoints e plataformas (win32/ps2/gc/xbox)
│   │   ├── memory/            heaps, srrmemory (new/delete global), pools
│   │   ├── meta/              locators, trigger volumes
│   │   ├── mission/           missões, objetivos, condições, rewards, charactersheet
│   │   ├── pedpaths/          pathfinding de pedestres
│   │   ├── presentation/      GUI (scrooby), HUD, FMV player
│   │   ├── render/            DSG, culling, loaders, particles, render flow
│   │   ├── roads/             malha viária
│   │   ├── sound/             radsound em cima: player, diálogo, música, SFX
│   │   ├── stateprop/         state props (.p3d)
│   │   ├── supersprint/       mini-game bônus
│   │   └── worldsim/          física de veículos/personagens, tráfego, moedas
│   │
│   └── build/                 ★ artefatos históricos, NÃO um build funcional
│       ├── win32/             SRR2.sln/.vcproj/.vcxproj (VS .NET 2003 → 2013),
│       │                      + Debug/ Release/ Tune/ com .obj .sbr .pch .sdf
│       ├── ps2/               Makefile + files.txt + Debug/*.o *.d
│       ├── gc/                makefile + files.txt (build Metrowerks)
│       ├── xbox/              Debug/ Release/ com SRR2xd.exe (10,9 MB) e SRR2xr.exe (3,6 MB)
│       ├── art/               pipeline de arte (Perl + bat) + WORK/
│       │   ├── WORK/EL/PC/    760 .p3d — "export list" (peças individuais de cenário)
│       │   ├── WORK/STORE/PC/ 1.024 .p3d — saída por nível (B00..B07, L01B..L07) + fx
│       │   └── WORK/TEMP/     104 .mfk (scripts de missão) + logs
│       ├── guard/ nightly/ tools/  scripts de build/mail/CI da Radical
│       └── VCMacros.txt VNETMacros.txt
│
└── tools/                     ferramentas DCC (Maya 4.0 plugins, exporters)
    ├── MayaTools/             scripts + plugins Maya (SimpsonsArt)
    ├── globalcode/            utilitários compartilhados (GLExt, Maya handles)
    ├── worldbuilder/ trackeditor/   editores de cenário (MFC/Win32)
    ├── statepropbuilder/      builder de state props (+ dll da engine)
    ├── ArtChecker/ DSGmaker/ SectorTable/ CreateSetChunk/ objectsnapper/
    └── tools.sln/.dsw/...     soluções antigas
```

### Contagens reais

| Item | Contagem |
|---|---|
| Arquivos rastreados | **7.586** |
| Tamanho rastreado | **145.801.259 bytes (~139 MiB)** |
| `game/code` — `.cpp` / `.h` / `.hpp` / `.c` | 620 / 629 / 6 / 1 |
| `game/code` — linhas de código | **393.557** (contado por arquivo; `cat … \| wc -l` dá 393.314 porque **243** arquivos não terminam com quebra de linha) |
| `game/code` por área (arquivos) | presentation 242 · render 157 · sound 148 · mission 126 · worldsim 106 · ai 78 · camera 65 |
| `game/build` — arquivos | 5.865 |
| `game/build/win32` — tamanho | 643 MB (`.obj`, `.sbr`, `.pch`, `.ipch`, `.sdf`) |
| `game/build/xbox` — tamanho | 317 MB (inclui `.pdb`, `.ilk`, `.exe`) |
| `game/build/art` — tamanho | 371 MB (`.p3d` + `.mfk`) |
| `tools/` — linhas | 38.683 |

`§ Reproduzir`
```bash
git ls-files | wc -l
git ls-files game/code | grep -E '\.(cpp|h|hpp|c)$' | xargs cat | wc -l
du -sh game/build/* tools/*
```

---

## 3. Camadas: o que existe x o que a engine deveria fornecer

O `game/code` é a camada **`src/` do jogo**, a mais alta. Tudo abaixo dela está ausente do repositório.

| Camada alvo (PHASES.md) | Diretório esperado | Presente? | Evidência |
|---|---|---|---|
| `game/` (`src/`) — gameplay | `game/code/` | ✅ | 620 `.cpp` |
| `scrooby` — GUI/frontend | `game/libs/scrooby/{inc,src}` | ❌ | 1.965 usos de `Scrooby`/`tScrooby`; 23 headers em `.d` |
| `choreo` — animação de personagem | `game/libs/choreo/inc` | ❌ | 136 `choreo::`; 18 headers |
| `poser` — pose/esqueleto | `game/libs/poser/inc` | ❌ | 273 `tPose`; 7 headers |
| `sim` — física/colisão | `game/libs/sim/{simcollision,simcommon,simphysics}` | ❌ | 808 `sim::`; 1.403+1.362+337 refs em `.d`; 34 headers |
| `pure3d` — engine de cena | `game/libs/pure3d/p3d` + `pure3d/pddi` | ❌ | 1.424 `p3d::`; 110 headers (5.764 refs) |
| `pddi` — **backend gráfico** | `game/libs/pure3d/pddi` (implementação em DLL `pddidx8*.dll`) | ❌ | 66 enums `PDDI_*`; 78 símbolos `pddi*`; DLL não está no repo |
| `radcore` — SO/memória/threads/arquivo | `game/libs/radcore/inc` | ❌ | 30 headers; `radFile*` 168 usos, `radMemory*` 180 |
| `radmath` — matemática | `game/libs/radmath` | ❌ | 5.585 usos de `rmt::`; 11 headers |
| `radsound` / `radmusic` | `game/libs/radsound`, `radmusic` | ❌ | 167 `radSound*`; 4+4 headers |
| `radmovie` — vídeo | `game/libs/radmovie/inc` | ❌ | 18 `radMovie*`; 1 header |
| `radscript` — typelib de script | `game/libs/radscript/inc` | ❌ | 5 `radScript*`; 5 headers |
| `radload` | `game/libs/radload` | ❌ | 26 `radLoad*` |
| `radcontent` | `game/libs/radcontent` | ❌ | 1.373 refs em `.d` |
| **build system da engine** | `game/libs/radbuild/makefile` | ❌ | `include $(ROOTDIR)\radbuild\makefile` (gc/ps2) |

### Headers da engine exigidos pelo código do jogo

**155 headers distintos** são `#include`ados pelo `game/code` e não existem no repositório. Desses, **48** são `rad*`/`scrooby` e **107** são `p3d/`+`pddi/`+`sim*/`+`choreo/`+`poser/`+`radmath/`+`radload/`+`radmusic/`. A lista reconstruída dos 156 arquivos `.d` do PS2/GC (dependências reais do compilador) tem **253 caminhos** sob `libs/`:

```
pure3d    110 headers   (p3d/*.hpp, p3d/anim/*, p3d/effects/*, constants/chunkids.hpp, ...)
sim        34           (simcollision/*, simcommon/*, simphysics/*)
radcore    30           (radfile.hpp, radmemory.hpp, radthread.hpp, radtime.hpp, radobject.hpp, ...)
scrooby    23           (page.h, screen.h, group.h, text.h, sprite.h, layer.h, ...)
choreo     18
radmath    11
poser       7
radcontent  7
radscript   5
radmusic    4
radsound    4
radmovie    1
```
(As 23 do `scrooby` aparecem no `game/code` como `#include <page.h>`, `<screen.h>`, `<text.h>`, `<sprite.h>`, `<group.h>`, `<layer.h>` — *sem* o prefixo `scrooby/`, porque o include path do `.vcproj` aponta para `libs/scrooby/inc` diretamente. Isso importa para reconstruir o include path em CMake — ver `PLATFORM_DEPS.md`.)

`§ Reproduzir`
```bash
python3 baseline/tools/audit.py                                    # 155 headers da engine ausentes
cat $(git ls-files '*.d') | grep -oP '\.\./\.\./libs/[^ \\]+' \
  | sed 's|\.\./\.\./libs/||' | sort -u | wc -l                    # 253 caminhos
```

---

## 4. Dependências de plataforma (resumo — detalhe em `PLATFORM_DEPS.md`)

| Dependência | Onde | # refs | Estratégia definida |
|---|---|---|---|
| `windows.h` (Win32: janela, timer, cursor, mutex) | `main/game.cpp`, `main/win32platform.*`, `memory/memoryutilities.cpp`, `presentation/language.cpp` | 4 arquivos | **Emular** — camada `platform/` nova (canvas + rAF) |
| `dinput.h` (DirectInput 8, force feedback) | `input/{Gamepad,Keyboard,Mouse,SteeringWheel,forceeffect,usercontrollerWin32}` | 6 arquivos | **Substituir** — KeyboardEvent/PointerLock/Gamepad API |
| DirectSound (via `radsound_win32.hpp`) | `radsound` (ausente) | 1 menção direta | **Substituir** — WebAudio em `radsound` reimplementado |
| Direct3D 8 (via `pddidx8*.dll`) | `main/win32platform.cpp:159-165` | DLL carregada em runtime | **Substituir** — backend WebGPU |
| Bink (`.rmv`) | `radmovie` (ausente) + código do FMVPlayer | 60 literais `.rmv` | **Substituir** (WebCodecs/conversão) — ver `RISKS.md#R-06` |
| `dsound.lib dxguid.lib winmm.lib dinput8.lib wsock32.lib odbc32.lib odbccp32.lib` | `SRR2.vcproj` (linker) | 7 libs | **Remover**; `wsock32` só era usado pelo debug-comm (remover) |
| Debug comm por socket (`radDbgComTargetInitialize(WinSocket, ...)`) | `main/win32platform.cpp:425` | 1 | **Remover** (ou trocar por `console`/DevTools) |
| `GlobalMemoryStatus` / `MEMORYSTATUS` | `memory/memoryutilities.cpp:464,567` | 2 | **Emular** (`performance.memory` / heurística fixa) |
| `LoadLibrary`/`GetProcAddress` p/ PDDI | `win32platform.cpp` (via `tContextInitData::PDDIlib`) | — | **Remover** (link estático ao backend WebGPU) |

---

## 5. Premissas de MSVC antigo (VS .NET 2003, `Version="7.00"`)

O `.vcproj` é `VisualStudioProject Version="7.00"` (VS .NET 2003) e foi migrado para `.vcxproj` em 2013 (VS 2013, `PlatformToolset v120`, ver `SRR2.log`: `/Od /MTd /GS /EHsc /fp:precise /Zc:forScope /GR`). Medições:

| Premissa | # ocorrências | Observação / risco Clang |
|---|---|---|
| `ForcedIncludeFiles=pchsrr2.h` (PCH obrigatório) | 1 | `pchsrr2.h` inclui `<p3d/pure3d.hpp>`, `raddebug.hpp`, `raddebugwatch.hpp`. Em CMake: recriar PCH ou remover `-include`. |
| `#pragma warning(push/disable/pop)` | 2 blocos (`game.cpp`, `leakdetection.cpp`) | Clang ignora com `-Wunknown-pragmas`; usar `-Wno-...` em CMake. |
| `#pragma error(...)` | 2 (`memoryutilities.cpp:475,535`) | **Não é padrão MSVC** (é typo de autor); Clang ignora — substituir por `#error` na camada nova. |
| `throw(std::bad_alloc)` / `throw()` em `operator new/delete` | 8 | Removido no C++17; com `-std=c++14` funciona com warning. Em C++17+: **erro**. → compilar em **C++14** ou editar. |
| `std::binary_function` | 4 (`render/Culling/WorldScene.cpp`) | Removido no C++17. — idem acima. |
| `__int64` | 1 (`main/globaltypes.h:27`) | GCC/Clang aceitam como extensão em `-std=gnu++14`; em `-std=c++14` estrito: erro. |
| `unsigned long` como 64 bits (PS2) | `globaltypes.h:21` | Só no ramo PS2, mas **é uma premissa de largura de tipo** (LP64 vs LLP64). |
| `__attribute__((aligned(16)))` | 10 (`render/IntersectManager/IntersectManager.cpp`) | Já é GCC/Clang; MSVC não compila esse arquivo — ou seja, *este arquivo já não compilava no Win32 da Radical*. |
| `_MSC_VER > 1000` guard | 1 (`input/inputPointList.h`) | Define `#pragma once` — inofensivo. |
| `#include <malloc.h>`, `<crtdbg.h>`, `<typeinfo.h>` | `memory/memoryutilities.cpp`, `memory/srrmemory.cpp`, `mission/ufo/ufo.cpp` | `<malloc.h>` não existe em Clang/Emscripten → `<cstdlib>`/`<malloc.h>` do emscripten. `<typeinfo.h>` só no ramo Xbox. |
| `LPSTR / HINSTANCE / HWND / DWORD / WORD / HANDLE` | `main/*` | Só nos arquivos de plataforma, que serão substituídos. |
| Compilação em `-fpermissive` necessária? | — | **Não medido** (a engine não compila aqui). Ver `RISKS.md#R-03`. |
| Extensões modernas usadas | `dynamic_cast` 202, `virtual` 2.841, `reinterpret_cast` 142 | Todas C++98; sem problema. |
| `goto` | 2 | Ilegal em C++ só quando "salta" inicialização; compilar e checar. |
| `register` / `alloca(` | **0 / 0** (só em comentários) | Nenhum débito. |
| `__asm` / `__declspec` / `__stdcall` | **0 / 0 / 0** | Nenhum débito. |
| `_alloca` | 1 (`__int64` linha, falso positivo) | — |

### STL

Uso **muito contido** (bom sinal para o port): 38 arquivos incluem algum header STL; 72 usos de `std::*`; `<vector>` é o mais comum (19). Não há STLport, não há `auto_ptr`, não há iostreams em uso real (`std::cout` 1x, em código de debug). A estratégia do jogo é **alocadores de STL com heap de jogo** (`memory/stlallocators.h`, `std::vector` com allocator `GMA_*`), o que é portável.

`§ Reproduzir`
```bash
grep -rhoP 'throw\(|binary_function|__int64|__attribute__|#pragma \w+' game/code | sort | uniq -c
grep -rl '#include <windows.h>\|#include <dinput.h>' game/code
```

---

## 6. Premissas de 32 bits, endianness, alinhamento e layout

| Tema | Medição | Estratégia |
|---|---|---|
| Arquitetura | Alvo único real = **Win32/x86** (PS2 MIPS, GC PowerPC, Xbox x86). `TargetMachine=1`, `/MACHINE:I386`, `/fixed:no`. | wasm32 (32 bits, LE) é o **alvo mais próximo** do Win32/x86: mesma largura de ponteiro, mesma endianness. |
| Ponteiros ↔ inteiros | `reinterpret_cast` 131 (142 brutos, 11 em comentários); nenhuma conversão ponteiro→`int` encontrada no `game/code` além de `tUid` (64-bit id, não ponteiro). | Cai para 4 bytes em wasm32 igual ao Win32. **Ok.** |
| `sizeof(long)` | Win32 = 4; wasm32 = 4 | **Igual.** Nenhum código assume `long`=8 fora do ramo PS2 (`globaltypes.h`). |
| `simpsonsUInt64` | `unsigned long` (PS2) / `unsigned long long` (GC) / `unsigned __int64` (Xbox+Win32) | Trocar `__int64` por `uint64_t` (1 linha) ou compilar em `gnu++14`. |
| `tUidUnaligned` | `main/tuidunaligned.h/.cpp` (79 linhas) — par de `unsigned` para **não** paddar classes | Independente de arquitetura; validar com `static_assert(alignof == 4)`. |
| endianness | Windows/PS2/Xbox = LE; GC = BE. **Não há macro de endianness no código de jogo** (nenhum `RAD_LITTLE_ENDIAN`, `BYTE_SWAP`). | Duas ocorrências de `PCM_BIGENDIAN` em `sound/soundrenderer/*` (formato de áudio, não da plataforma). Sem débito de swap no jogo — mas o **conversor de `.p3d`** precisa respeitar `.p3d` BE (GC) se o usuário fornecer assets de GC. |
| Alinhamento 16 | `__attribute__((aligned(16)))` em 10 vetores SIMD do raycaster (`render/IntersectManager/IntersectManager.cpp`) | Manter; wasm respeita `alignas(16)`. Confirmar com `-Wcast-align`. |
| Structs lidas direto de arquivo | O jogo **não** lê `.p3d` diretamente: delega a `tChunkFile` (engine ausente) via `loading/p3dfilehandler.cpp` e `*Loader::Load(tChunkFile*)` (76 usos). | O parser `.p3d` reimplementado é o **único** ponto que lê binário. Ver `PLATFORM_DEPS.md#formats`. |
| Structs `packed` | **0** `#pragma pack` | Nenhum débito. |
| Heaps com limite rígido | Ver §8. | Em wasm32 há 4 GiB; sem problema. |

---

## 7. Build de referência: o que existe e por que **não** serve

| Artefato | Veredito | Evidência |
|---|---|---|
| `game/build/xbox/Release/SRR2xr.exe` (3.649.632 B) | **Binário Xbox real de 2003**, não executável em nenhum alvo útil. PE `machine=0x14c`, `timestamp=1057374345` (**2003-07-05**), 29 seções: `.text` 2,16 MB, `D3D`, **17 seções `BINK*`/`BINKDATA`**, `XGRPH`, `DSOUND` (1,16 MB), `XPP`, `.rdata`, `.data`, `DOLBY`, `.tls`, `.reloc`. | Certifica **o que** o jogo linkava (D3D8 + Bink + DirectSound), **não** reproduz a build. |
| `game/build/xbox/Debug/SRR2xd.exe` (10.979.776 B) | Debug Xbox, idem. | — |
| `game/build/win32/Release/*.obj` (523) e `Tune/*.obj` (520) | **Inúteis como referência** e **inconsistentes** com a árvore: entre os objetos há `headtoheadmanager.obj` e `headtoheadmission.obj` **sem** `.cpp` correspondente, e **99 `.cpp`** do `game/code` não têm `.obj` (todos os `all*.cpp`, os `*platform.cpp` de PS2/GC/Xbox, `guiscreenhudmap.cpp`, `guiscreenmultiselect*.cpp`, `footprint.cpp`, `PersistentSectors.cpp`, etc.). Além disso o link **falhou** (`BuildLog.htm`: `error PRJ0019`). | Não há `SRR2wd.exe`/`.pdb` final; `win32/Debug` tem só 15 `.obj`. |
| `game/build/ps2/Debug/*.o` + `*.d` | Objetos PS2 (EE GCC 2.95.3) de build interrompida. | Servem como **fonte de verdade do grafo de dependências** (usados em §3). |
| `game/build/win32/Debug/SRR2.sdf` (83 MB), `ipch/` (51 MB) | Lixo de IDE. | Não é build. |
| `docs/` de design | **Ausentes** por decisão do autor do leak (`documents/` no `.gitignore`). | Sem especificação original de formatos. |

**Veredito:** não existe **build nativo de referência reproduzível** nesta árvore, e ele **não pode ser produzido** sem recuperar as 12 bibliotecas da engine (e o `radbuild`). Portanto:

- A "baseline" da PHASE 00 é **documental / de assets**, não de execução (`baseline/README.md`).
- A comparação visual da PHASE 05 tem, por ora, **uma única fonte**: o próprio jogo original rodando na máquina do usuário (é ele quem fornece assets, por decisão do projeto). Isso precisa ser ratificado como método — `RISKS.md#R-08`.

---

## 8. Memória: heaps, alocadores e orçamento

`game/code/memory/srrmemory.{h,cpp}` substitui **`operator new/delete` globais** e cria **heaps nomeados** (`GameMemoryAllocator`, enum com 24 entradas, sendo 20 heaps reais + 3 pseudo-alocadores de busca + 1 alias) com budgets por plataforma. Medido para **RAD_WIN32** (`srrmemory.cpp:1644-1672`), em MB base (o `FUDGE` = **2.0 em debug/tune**, **1.0 em release**; `CLO_LARGEHEAPS` = 1.5):

| Heap | MB (Win32 base) | Papel |
|---|---|---|
| `GMA_DEFAULT` | 0.1 (rel) / 0.4 (dbg) | só FTech core |
| `GMA_TEMP` | 1.0 | carregamento (anti-fragmentação) |
| `GMA_PERSISTENT` | 1.65 | tudo que nunca é liberado |
| `GMA_MUSIC` | 0.2 | música |
| `GMA_AUDIO_PERSISTENT` | 2.7 | radsound persistente |
| `GMA_LEVEL` (pai) | 20.01 | sub-heaps do nível |
| └ `LEVEL_ZONE` / `LEVEL_HUD` / `LEVEL_AUDIO_INGAME` | 8.0 / 2.5 / 0.05 | mundo / HUD / áudio |
| └ `LEVEL_FE` / `LEVEL_AUDIO_FE` / `LEVEL_MOVIE` | 5.0 / 0.05 / 3.94 | front-end / áudio FE / vídeo |
| `GMA_DEBUG` | 5.0 | debug/watch |
| `GMA_SPECIAL` | 10.0 | uso especial |
| **Teto de topo (release)** | **≈ 25,96 MB** | soma dos heaps de topo |
| **Teto de topo (debug)** | **≈ 40,96 MB** | idem (o script `baseline/tools/audit.py` reproduz) |

Implicações para o navegador:
- O orçamento de heap do jogo é **~26 MB (release)**. A escolha **wasm32** (4 GiB) tem folga de **~100×** sobre o teto de heaps do jogo. **memory64 não é necessário** para o jogo; só se o streaming de assets exigir buffers >4 GiB (não esperado).
- 355 `new (GMA_*)` + 30 `delete (GMA_*)` = **placement new/delete com heap explícito**. A camada reimplementada precisa manter esses overloads ou o link/memória quebra.
- `radMemoryCreateDougLeaHeap` / `radMemoryCreateTrackingHeap` (6 menções) são a API que precisa ser reimplementada; `radMemoryMonitor*` (14) é o leak-tracker — em wasm usar `--memory-profiler` ou instrumentação própria.
- `Memory::GetTotalMemoryFree()` usa `GlobalMemoryStatus` no Win32 e `OSCheckHeap`/`GetLargestFreeBlock` nos consoles → **precisa de uma implementação Emscripten** (`memory/memoryutilities.cpp:464,472,568`).
- `operator new` em `srrmemory.cpp` **nunca retorna `nullptr`** e não usa `std::nothrow`; `radMemorySetOutOfMemoryCallback` é o caminho de erro → mapear para `abort()` com mensagem útil + `device.lost` quando aplicável.

---

## 9. Threads e loop

| Item | Medição | Nota |
|---|---|---|
| Threads criadas pelo jogo | **0** (`radThreadCreateThread` não é usado no `game/code`) | Só `radThreadInitialize/Terminate` (4) e `radThreadSleep` (~6, majoritariamente comentado) e **um** `radThreadCreateLocalStorage` (`memory/srrmemory.cpp:771`). |
| TLS | `IRadThreadLocalStorage` para a heap-stack **por thread** (`srrmemory.cpp:756-772`) | Único uso real. Em Emscripten: `pthread_key_create`/`__thread`. |
| Loading assíncrono | **Não usa thread**: é um **polling** (`p3d::loadManager->SwitchTask()` em `game.cpp:594`) servido no loop principal + `radFileService()`. | **Boa notícia**: sem `-sPTHREAD` obrigatório no caminho crítico de loading. |
| Áudio | `SoundManager::Update()` chamado no loop (`game.cpp:578`); `radsound` decide se usa thread (ausente). | Presumir que `radsound_win32` usava DirectSound com buffer próprio (streaming thread). **Hipótese.** |
| Loop principal | `Game::Run()` = `while(!mExitNow)` (`game.cpp:488`), **sem frame limiter**, com `radTimeGetMilliseconds()` para `elapsed`. `WM_QUIT` → `CONTEXT_EXIT`. | Substituir por `emscripten_set_main_loop`/rAF; manter `elapsed` injetado. |
| Timestep | **Variável** (`elapsed` em ms repassado a `GameFlow::OnTimerDone`/`RenderFlow::OnTimerDone`); clamp `>1000 → 20` só em não-release (`renderflow.cpp:219-224`). | O `PHASES.md` fala em *fixed timestep* — **não existe hoje**. Decidir em PHASE 02 se preservamos `elapsed` variável (fidelidade) ou fixamos 1/60 com acumulador. **Risco de determinismo** em `RISKS.md#R-09`. |
| Frame rate alvo | Comentário `DemoProfiler(1850) // about a minute at 30 fps` (`game.cpp:257`) e estatística `fps` em `game.cpp:211-214` | O jogo foi feito para **30 FPS**. 60 FPS muda física se o timestep for por frame; ver R-09. |
| Pausa/erro | `mpPlatform->PausedForErrors()`, `IsControllerError()` tratados no loop | Mapear para estados do navegador (aba oculta → pausar áudio e não acumular `elapsed`). |

---

## 10. Formatos de arquivo

### 10.1 `.p3d` — Pure3D (cena/geometria/textura)

- 1.824 arquivos **rastreados**; **1.784** estão em `game/build/art` (379.220.381 bytes; 17–164 por nível) e 40 em `tools/` (1,5 MB).
- Magic: `'P3D'` + `0xFF` (`0xFF443350` LE). Header: `chunkId`(4) + `headerLen`(4, =12) + `fileSize`(4). Em seguida, **lista plana de chunks** em que cada chunk é `{id, dataSize, totalSize}` — **`totalSize` só é maior que `dataSize` quando há filhos**. (Verificado por `baseline/tools/audit.py`: **1.784/1.784** arquivos têm `fileSize == bytes reais` e caminham exatamente até EOF no nível de topo.)
- IDs de topo observados (nos 1.784): `0x00007000` (1.774×, "Root"), `0x19000` (Textura, 3), `0x03000001` (FENCELINE do jogo, 7). Ao descer em `0x7030`, aparecem `0x11000` (Shader), `0x10000` (Mesh), `0x7010000`/`0x7011000` (chunks **do jogo** — `ENTITY_DSG`/`STATIC_PHYS_DSG`), `0x121000`, `0x15800/0x15801` etc.
- **Texturas já estão "cozidas" nos `.p3d`**: o chunk `0x19000` carrega nome estilo `Pwrplnt_pit_b.bmp`, dimensões e os **bytes de mip** (ex.: 64×64, 8 bpp, dados `0x4800` = 18.432 B). Ou seja, **não há `.bmp/.tga/.png` de asset no repo** (só 41 ícones de ferramenta) — o `.bmp` é só o nome histórico.
- **Atenção de fidelidade:** esses `.p3d` são **saída do pipeline de arte** (ver `art/templates/*.PC`), não o conteúdo do disco de venda (que fica em `.rcf` "cement libraries"). Formato idêntico, mas o **conjunto** é parcial: **faltam front-end (0 `.p3d` de `frontend`/`scrooby`), personagens (0), carros (0)** — só `STORE/PC/{levels,fx}` e `EL/PC/l01..l07` (peças de cenário).

### 10.2 `.rcf` — "cement library" (pacote)

- **0 arquivos no repo.** Referenciado em 14 nomes: `art.rcf` (PS2), `dialog.rcf` + `dialog{f,g,s,i}0?.rcf`, `music00..03.rcf`, `music.rcf`, `carsound.rcf`, `ambience.rcf`, `nis.rcf`, `soundfx.rcf`, `scripts.rcf`.
- API: `radFileRegisterCementLibrary[Sync]`, `LoadingManager::RegisterCementLibrary` (MAX_CEMENT_LIBRARIES), `CementFileHandler`. Índice + arquivos comprimidos por "cement".
- Formato **não documentado no repo** (sem `documents/`). Precisa ser **engenheirado a partir do arquivo do usuário** — `RISKS.md#R-05`.

### 10.3 `.rsd` — descritor de som (radsound)

- **0 arquivos no repo**; 5 literais no código (`sound/accept.rsd`, `sound/scroll.rsd`). O `.rsd` é texto/binário que descreve um clipe em um `.rcf`.

### 10.4 `.rmv` — vídeo (Bink)

- **0 arquivos no repo.** 19 nomes distintos (`vuglogo`, `radlogo`, `foxlogo`, `gracie`, `intro`, `fmv1a`, `fmv2..8`, `demo`), 60 literais (Win32 usa `movies\*.rmv`; Xbox `D:\movies\*.rmv`).
- O binário de Xbox confirma o codec: seções `BINK`, `BINK32`, `BINK32A`, `BINK16`, `BINK4444`, `BINK5551`, `BINKYUY2`, `BINK16MX`, `BINK16X2`, `BINK16M`, `BINK32MX`, `BINK32X2`, `BINK32M`, `BINKDATA`. **Bink é proprietário/licenciado** → decisão em `RISKS.md#R-06`.

### 10.5 `.mfk` — scripts de missão (texto!)

- **104 arquivos** (274.125 B), só `level01` (48) e `level02` (54) + `general` (2). Faltam levels 3–7.
- São **texto puro**, com uma linguagem de comando própria: `AddStage`, `CloseStage`, `AddObjective`, `CloseObjective`, `AddCondition`, `AddBehaviour`, `AddPed`, `AddNPC`, `AddCollectible`, `GagBegin/GagSet*/GagEnd`, `BindReward`, `LoadP3DFile`, `LoadDisposableCar`, `SetConversationCam`, `AddSpawnPointByLocatorScript`, ... (**147 comandos** distintos observados, medidos por `baseline/tools/audit.py`).
- Interpretados por `mission/missionscriptloader.cpp` (**5.678 linhas** — o 2º maior arquivo do jogo) sobre o **`radscript`** + typelib `srrtypes.typ` gerada por `ridl.exe` num *pre-link* do `.vcproj`.
- Caminhos de asset nos scripts vêm com `\` do Windows (ex.: `"art\cars\famil_v.p3d"`). Os `.mfk` do repo, porém, usam `\` escapado em `"..."` — tratar na camada de FS.

### 10.6 `simpsons.ini` — configuração

- 1 literal (`data/config/gameconfigmanager.cpp:30`), lido/escrito por **`radFileOpenSync` + `ReadSync`/`WriteSync`** no "drive" padrão. Portable → mapear para OPFS/IndexedDB (`PHASE 03`).

### 10.7 Saves (memcard)

- `data/memcard/memorycardmanager.cpp` (1.100+ linhas) com ramos por plataforma (`RAD_PS2`/`RAD_XBOX`/`RAD_GAMECUBE`/`RAD_WIN32`) e "drives" `U:`, `T:`, `D:`. No Win32 usa **arquivos** no drive do jogo (pasta de saves), não cartão.
- Formatos de save proprietários por plataforma; o de Win32 é o único relevante para o port.

### 10.8 Fontes

- Bitmap: `font/defaultfont.h` (8×8 ADLIB, incluído em `main/win32platform.cpp:145`) + `ADLIBN.TTF` + `buildfont.bat`.
- GUI/scrooby usa **texture fonts** (`.p3d`).

`§ Reproduzir` — inventário `.p3d`/`.mfk`
```bash
git ls-files '*.p3d' | wc -l ; git ls-files '*.p3d' | xargs du -cb | tail -1
git ls-files '*.mfk' | wc -l
git ls-files | grep -ciP '\.(rcf|rsd|rmv)$'   # 0
```

---

## 11. Matriz de "o que cada subsistema do jogo precisa"

| Subsistema | Arquivos | Depende de | Reimplementação necessária |
|---|---|---|---|
| Contextos/GameFlow | `contexts/` (35), `gameflow/` (3) | `Game`, `RenderFlow`, `SoundManager` | adaptar timestep |
| Render | `render/` (157) | `p3d`, `pddi`, `sim` | todo o backend (PHASE 04/05) |
| GUI/HUD | `presentation/` (242) | `scrooby`, `p3d`, `input`, `sound` | scrooby (ausente) |
| Física | `worldsim/` (106), `ai/` (78) | `sim`, `choreo`, `poser` | nenhuma (só portar) |
| Missões | `mission/` (126) | `radscript` + `.mfk` + typelib | typelib gerada por `ridl` |
| Áudio | `sound/` (148) | `radsound`, `radmusic`, `.rcf`, `.rsd` | backend WebAudio |
| Input | `input/` (48) | `radcontroller`/DirectInput | backend Web |
| Save/Config | `data/` (17) | `radFile`, memcard | OPFS/IndexedDB |
| Memória | `memory/` (18) | `radmemory`, `radthread` | allocator Emscripten |
| Plataforma | `main/` (13 `.cpp`) | Win32/PS2/GC/Xbox | nova camada `platform/emscripten` |

---

## 12. O que a PHASE 00 **não** conseguiu verificar (lacunas explícitas)

1. **Assinaturas exatas** da engine (`pure3d`/`pddi`/`sim`/`scrooby`/`choreo`/`poser`/`rad*`): só existem os *usos* no `game/code` e os *nomes* em `.d`. Reconstruir 253 headers a partir dos usos é **inviável sem risco** (`RISKS.md#R-02`).
2. **Formato `.rcf`, `.rsd`, `.rmv`, `.typ` (typelib)**: sem fonte nem especificação.
3. **Build nativo de referência**: impossível (§7).
4. **Métricas reais de RAM/FPS/loading**: impossíveis (§7). `baseline/` traz o que é possível.
5. **Lista completa de assets do jogo de venda**: não há manifesto; os `.p3d` do repo são subconjunto do pipeline.
6. **Comportamento do `radsound`/`radmovie` no Win32**: só inferido (DLL `pddidx8*.dll` carregada em runtime; DirectSound no `.vcproj`).

Essas lacunas estão classificadas por impacto em `docs/RISKS.md`.
