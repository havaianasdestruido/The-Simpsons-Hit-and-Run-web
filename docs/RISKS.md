# RISKS — matriz de risco do port (PHASE 00)

> Classificação obrigatória do projeto: **CONFIRMADO** (reproduzido/verificado na árvore,
> com evidência) ou **SUSPEITO** (hipótese a validar).
> Escala: **Impacto** (1 baixo … 5 inviabiliza o port) e **Probabilidade**.
> `Sev = Impacto × Probabilidade` (1–25).

## Matriz

| ID | Risco | Classe | Imp | Prob | Sev | Fase de resolução |
|---|---|---:|---:|---:|---:|---|
| **R-01** | **A engine inteira está ausente do repositório** (12 bibliotecas, 253 headers, `radbuild` ausente) → nada compila | CONFIRMADO | 5 | 5 | **25** | 00 (decisão) / 01 |
| **R-02** | Reconstruir 253 headers da engine a partir dos usos seria uma reescrita não verificável | CONFIRMADO | 5 | 4 | 20 | 01 |
| **R-03** | Código escrito para MSVC 2003 × Clang/Emscripten (throw-specs, `binary_function`, `__int64`, `#pragma error`) | CONFIRMADO | 2 | 5 | 10 | 01 |
| **R-04** | Assets do jogo **não podem ser distribuídos**; o site depende do usuário fornecer a própria cópia | CONFIRMADO (decisão de projeto) | 4 | 5 | 20 | 03 |
| **R-05** | Formatos `.rcf` / `.rsd` / `.typ` **não documentados** e sem fonte → precisam ser engenheirados | CONFIRMADO | 4 | 4 | 16 | 03/06/08 |
| **R-06** | Vídeo é **Bink** (proprietário) — **16** seções `BINK*` + `BINKDATA` (17 no total) no binário de Xbox | CONFIRMADO | 3 | 4 | 12 | 06 |
| **R-07** | Sem **build nativo de referência** reproduzível (objetos de 2003, link falhou, 99 `.cpp` sem `.obj`) | CONFIRMADO | 3 | 5 | 15 | 00 (aceito) / 05 |
| **R-08** | Baseline visual da PHASE 05 não tem contraparte verificável no repo | CONFIRMADO | 3 | 4 | 12 | 05 |
| **R-09** | Timestep é **variável** e o jogo foi feito para 30 FPS → 60 FPS altera física | CONFIRMADO | 3 | 4 | 12 | 02/08 |
| **R-10** | `pddi` é DLL carregada em runtime (link dinâmico) → o backend WebGPU precisa respeitar a interface sem o header | CONFIRMADO | 3 | 3 | 9 | 04 |
| **R-11** | Culling do jogo usa `std::binary_function` (removido no C++17) e `__attribute__((aligned(16)))` | CONFIRMADO | 1 | 3 | 3 | 01 |
| **R-12** | Threads: nenhuma criada pelo jogo, mas `radsound`/`radmovie` podem criar; TLS só para heap-stack | SUSPEITO | 2 | 2 | 4 | 02/06 |
| **R-13** | COOP/COEP necessário para `SharedArrayBuffer` **somente se** houver pthreads | SUSPEITO | 2 | 2 | 4 | 01/02 |
| **R-14** | `.p3d` do repo são **saída de pipeline parcial** (sem FE/chars/cars) → não servem de teste end-to-end | CONFIRMADO | 2 | 4 | 8 | 03 |
| **R-15** | `ridl.exe` (gerador de typelib) é binário Windows-only ausente | CONFIRMADO | 3 | 3 | 9 | 01 |
| **R-16** | Direitos autorais do código **e** dos assets (repo é "leak") | CONFIRMADO | 4 | 3 | 12 | 10 |
| **R-17** | Debug console / debug-comm dependem de sockets e de janelas Win32 | CONFIRMADO | 1 | 5 | 5 | 02 |
| **R-18** | Caminhos Windows `\` e drives (`D:\movies`, `U:`, `T:`) em 345 literais | CONFIRMADO | 2 | 3 | 6 | 03 |
| **R-19** | Memória: 355 alocações `new (GMA_*)` + overload global de `new/delete` | CONFIRMADO | 2 | 2 | 4 | 02 |
| **R-20** | 895 chamadas a `strcpy/sprintf/strncpy/strcat` (buffer overflows latentes) | CONFIRMADO | 2 | 2 | 4 | 02/08 |
| **R-21** | wasm32 (4 GiB) — orçamento de heap do jogo é ~26 MB → **memory64 desnecessário** | CONFIRMADO (mitigado) | 1 | 1 | 1 | 09 |
| **R-22** | `dolphin.h`/PS2 SDK headers: se algum ramo vazar para o build Win32 | SUSPEITO | 2 | 1 | 2 | 01 |

---

## Detalhamento

### R-01 — Engine ausente (bloqueante) · Sev 25
**Evidência:** todo o include path do `.vcproj` aponta para `..\..\libs\{radcore,radmovie,radsound,radscript,radmusic,pure3d,scrooby,radmath,sim,poser,choreo,radcontent}` — **nenhum existe**. `grep -rhoP '\.\./\.\./libs/[^ \\]+' $(git ls-files '*.d')` → **253 headers distintos**, 0 presentes. O build GC/PS2 faz `include $(ROOTDIR)\radbuild\makefile` — também ausente. O `.gitignore` (linhas `game/libs`) mostra que **a exclusão é intencional**.

**Impacto:** PHASE 01 ("compilar para wasm") é **impossível** sem a engine. Não é um problema de "portabilidade": é ausência de ~60% do código.

**Estratégias possíveis (decisão necessária antes de PHASE 01):**
1. **Obter a RadEngine/Pure3D fonte** (o MEGA link do README original inclui "a ton of additional assets and scripts for compiling/building the game yourself" — plausível que contenha `libs/`). ← **recomendada**
2. Reimplementar a engine do zero (não viável: ~1532 `#include` distintos, 253 headers, milhares de símbolos).
3. Reduzir o alvo (ex.: apenas o mini-game ou um nível) — não atende ao critério de "jogo 100%".

**Mitigação na PHASE 00:** este risco foi **formalizado** e o `PHASES.md` precisa refletir que PHASE 01 depende de uma tarefa de aquisição da engine.

### R-02 — Reconstrução de headers seria reescrita
**Evidência:** os 253 headers são referenciados por 1.532 `#include` distintos no `game/code` (dos quais 155 são headers da engine). Reconstruir assinaturas a partir dos usos não tem como ser verificado (não há testes, não há binário com símbolos públicos da engine — os `.obj` são só do jogo, e o `.exe` de Xbox tem símbolos apenas do `.data`/`.text` sem nomes exportados).

### R-03 — MSVC antigo × Clang
**Evidência:** `ARCHITECTURE.md §5`. Especificamente: 8 `throw(...)` em `operator new` (erro em C++17), 4 `std::binary_function`, 1 `__int64`, 2 `#pragma error(...)` inválidos. **Mitigação:** compilar em `-std=gnu++14`, ajustes cirúrgicos. Risco **baixo** porque o uso de STL é pequeno (72 `std::`, 38 arquivos).

### R-04 — Assets não distribuíveis
**Evidência:** `.gitignore` exclui `Art/`, `game/exportart*`, `game/cd/*`; `README.md` original é explícito sobre direitos. `.p3d` presentes são **resíduos** de build. **Mitigação:** fluxo de seleção de pasta do usuário (PHASE 03), já previsto no `PHASES.md`.

### R-05 — Formatos não documentados
**Evidência:** `.rcf` só aparece como nome de arquivo (14 nomes) + API `radFileRegisterCementLibrary`. Sem `documents/` (removido no leak). **Mitigação:** engenharia reversa a partir de um `.rcf` real do usuário (é um formato Radical "cement" relativamente simples: diretório + entradas comprimidas). Orçamentar tempo dedicado na PHASE 03.

### R-06 — Bink
**Evidência:** 17 seções (`BINK`, `BINK32`, `BINK32A`, `BINK16`, `BINK4444`, `BINK5551`, 4×`BINKYUY2`, `BINK16MX`, `BINK16X2`, `BINK16M`, `BINK32MX`, `BINK32X2`, `BINK32M`, `BINKDATA`) no `SRR2xr.exe`; `radMoviePlayerCreate2`, `radMovieSimpleFullScreenRenderStrategyCreate`. **Mitigação:** decisão já prevista no `PHASES.md §06` (converter no cliente com ferramenta do usuário → WebCodecs). **Não** fazer decodificador Bink em WASM.

### R-07 / R-08 — Baseline
**Evidência:** ver `ARCHITECTURE.md §7`. O único binário completo é Xbox/2003. `win32/Release` tem 523 `.obj`, mas 99 `.cpp` não têm objeto e 2 objetos não têm fonte (`headtoheadmanager`, `headtoheadmission`) → o "build" não corresponde à árvore. **Mitigação:** baseline documental + método de referência = jogo original na máquina do usuário (`baseline/README.md`).

### R-09 — Timestep variável × 30 FPS
**Evidência:** `Game::Run()` passa `elapsed` (ms, variável) a `GameFlow::OnTimerDone` / `RenderFlow::OnTimerDone`; clamp `>1000 → 20` só em não-release. `DemoProfiler(1850) // about a minute at 30 fps`. **Mitigação:** PHASE 02 deve preservar semântica de `elapsed` (fidelidade) e PHASE 08 medir determinismo antes de fixar 1/60.

### R-14 — `.p3d` parciais
**Evidência:** `game/build/art/WORK` tem só `STORE/PC/{levels,fx}` e `EL/PC/l01..l07` (peças de cenário). `find … -ipath '*frontend*' -name '*.p3d'` → **0**; chars → **0**; cars → **0**. **Mitigação:** usar como amostra de parser (PHASE 03), não como teste de jogo.

### R-18 — Paths Windows
**Evidência:** 345 literais com `\\`, `D:\\movies\\*.rmv`, drives `U:`/`T:` no `MemoryCardManager`. **Mitigação:** camada de FS com normalização (PHASE 03).

### R-21 — Memória (mitigado)
**Evidência:** teto de heaps do Win32 release ≈ **25,96 MB** (`srrmemory.cpp:1644+`); wasm32 = 4 GiB → **folga ~100×**. `reinterpret_cast` 131 (fora de comentários) mas nenhum ponteiro→`int`; `sizeof(long)` igual. **memory64 é desnecessário** salvo necessidade de streaming > 4 GiB.

---

## Riscos que **saíram** da lista da PHASE 00 (verificados como não-problema)

| Item do `PHASES.md` | Resultado da auditoria |
|---|---|
| "endianness" | **Sem débito no `game/code`**: nenhuma macro de endianness, nenhuma conversão; só `PCM_BIGENDIAN` no áudio (formato do arquivo, não do host). |
| "structs `packed`" | **0** `#pragma pack`. |
| "`__declspec`, `__asm`, naked, `__stdcall`" | **0** ocorrências. |
| "`for`-scope" | Só 1 flag antiga; nenhum código depende disso. |
| "STLport" | **Não** é usado. |
| "`auto_ptr`" | **0**. |
| "muitos containers STL" | **38 arquivos**, 72 usos — pequeno. |
| "pico de memória > 4 GiB" | **Não**: ~26 MB. |
