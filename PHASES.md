# PHASES.md — The Simpsons: Hit & Run → Web (WebGPU + WebAssembly)

Roteiro de port do código-fonte C++ de `Svxy/The-Simpsons-Hit-and-Run` (branch `main`) para rodar **nativamente no navegador**, compilado para WebAssembly e renderizando com WebGPU.

**Meta final (PHASE 10):** o jogo 100% completo, do menu aos créditos, rodando no **Chrome estável mais recente**.

> **Nota sobre o repositório:** o código-fonte e os assets pertencem aos titulares originais (Radical Entertainment / Vivendi / Activision). Por isso este plano **não distribui nenhum asset**: o site hospeda só o motor compilado (`.wasm` + JS) e o usuário fornece os arquivos do **próprio** jogo (ver PHASE 03).
>
> **Nota de verificação:** os caminhos e nomes de módulos abaixo (`radcore`, `pddi`, `sim`, `.rcf`, `.p3d`, `.mfk` etc.) seguem a estrutura conhecida da engine Pure3D/Radical. Tudo marcado com *(confirmar)* deve ser checado na PHASE 00 contra a árvore real do repo.

---

## Visão geral

| Fase | Nome | Resultado verificável |
|------|------|-----------------------|
| 00 | Auditoria e baseline | Mapa completo de dependências e do que é específico de plataforma |
| 01 | Toolchain e CI | Código compila para `.wasm` via CMake + Emscripten no GitHub Actions |
| 02 | Camada de plataforma | Módulos base (memória, tempo, threads, logs) rodam no navegador |
| 03 | Sistema de arquivos e assets | Jogo lê os arquivos do usuário (RCF/P3D) a partir do OPFS/IndexedDB |
| 04 | Backend WebGPU | Backend gráfico novo desenha geometria texturizada na tela |
| 05 | Pipeline de render completo | Cenas reais do jogo renderizam corretas (menu + mundo) |
| 06 | Áudio e vídeo | Música, SFX, diálogos e cutscenes funcionando |
| 07 | Input | Teclado, mouse e controles (Gamepad API) com remapeamento |
| 08 | Gameplay core | Jogável: física, veículos, personagens, missões, save |
| 09 | Performance e estabilidade | 60 FPS estáveis, sem vazamento de memória, loading rápido |
| 10 | Release 100% | Jogo completo no Chrome latest, checklist final aprovado |

### Regra de trabalho

- Cada fase só termina quando o **critério de saída** está cumprido e o CI está verde.
- Mudanças no código original são **cirúrgicas** e isoladas atrás de `#ifdef __EMSCRIPTEN__` (ou, melhor, de uma camada de plataforma), para manter o diff pequeno e revisável.
- Todo bug encontrado é classificado como **confirmado** (reproduzido, com causa identificada) ou **suspeito** (hipótese). Só os confirmados viram tarefa.

---

## Arquitetura alvo

```
┌──────────────────────────── Chrome (latest) ────────────────────────────┐
│  index.html (canvas fullscreen, sem UI extra)                           │
│   ├─ loader.js        → COOP/COEP via service worker, seleção de assets │
│   ├─ shar.wasm        → jogo (C++ → Emscripten, wasm32 ou memory64)     │
│   ├─ WebGPU           → backend gráfico (substitui D3D/GL da engine)    │
│   ├─ WebAudio/Worklet → mixagem e streaming de áudio                    │
│   ├─ Gamepad API      → controles, rumble                               │
│   ├─ Pointer Lock     → mouse                                           │
│   ├─ OPFS/IndexedDB   → assets do usuário, saves, configurações, cache  │
│   └─ Web Workers      → threads (pthreads) via SharedArrayBuffer        │
└─────────────────────────────────────────────────────────────────────────┘
```

Camadas do código (de baixo para cima) e o que muda em cada uma:

| Camada | Papel | Ação no port |
|--------|-------|--------------|
| `radcore` *(confirmar)* | SO, arquivos, memória, threads, tempo | Reimplementar backend para Emscripten/POSIX |
| `radmath`, `radload`, etc. | Matemática, carregamento | Quase sem mudança |
| `pddi` *(confirmar)* | Interface de dispositivo gráfico da Pure3D | **Novo backend WebGPU** (ponto de entrada principal) |
| `pure3d` / `tlLib` *(confirmar)* | Cena, chunks `.p3d`, animação | Sem mudança de lógica; corrigir portabilidade |
| `sim` / `choreo` / `poser` *(confirmar)* | Física, animação de personagens | Sem mudança de lógica; validar determinismo |
| `radsound` / `radmusic` *(confirmar)* | Áudio | Novo backend WebAudio |
| `radmovie` *(confirmar)* | Vídeo (`.rmv`) | Decodificação em WASM ou WebCodecs |
| `game/` (`src/`) | Gameplay, missões, UI, HUD | Quase sem mudança; ajustar input e save |

---

## PHASE 00 — Auditoria e baseline

**Objetivo:** entender exatamente o que precisa mudar antes de escrever código.

**Status: ✅ CONCLUÍDA.** Auditoria fechada com números medidos (reproduzíveis por
`baseline/tools/audit.py`). Ver também o **bloqueio estrutural** em `docs/RISKS.md#R-01`
(a engine não está no repositório), que precisa ser resolvido antes da PHASE 01.

**Tarefas**
- [x] Clonar o repo e documentar a árvore real de diretórios em `docs/ARCHITECTURE.md`.
- [x] Listar todas as dependências de plataforma: `windows.h`, `d3d8.h`/`d3d9.h` ou GL, `dsound.h`, `dinput.h`, `winmm`, Bink/`.rmv`, bibliotecas de terceiros. → `docs/PLATFORM_DEPS.md`
- [x] Listar o que o projeto assume de **MSVC antigo** (VS .NET 2003): `#pragma`, extensões, `for`-scope, templates, STL (STLport?), `typedef` de tipos inteiros. → `docs/ARCHITECTURE.md §5`
- [x] Identificar premissas de **32 bits e endianness**: ponteiros em `int`, `reinterpret_cast`, structs lidas direto de arquivo, alinhamento. → `docs/ARCHITECTURE.md §6`
- [x] Inventariar formatos de arquivo: `.rcf` (arquivo de pacote), `.p3d` (Pure3D), áudio (`.rsd` etc.), vídeo (`.rmv`), scripts de missão (`.mfk` etc.), configs. → `docs/ARCHITECTURE.md §10` (formato `.p3d` validado em 1.784/1.784 arquivos)
- [x] Mapear o sistema de **threads** (carregamento assíncrono, áudio) e primitivas de sincronização. → `docs/ARCHITECTURE.md §9`
- [x] Mapear o uso de **memória**: alocadores customizados, heaps, pico de uso estimado. → `docs/ARCHITECTURE.md §8` (teto Win32 release = 25,96 MB)
- [x] Criar uma **matriz de risco**: itens que podem inviabilizar o port (ex.: vídeo proprietário, dependência binária sem fonte). → `docs/RISKS.md` (22 riscos; R-01 = bloqueante)
- [x] Gerar baseline: build nativo de referência (se possível) com screenshots, vídeo de gameplay e métricas (FPS, RAM, tempo de loading) para comparar depois. → `baseline/README.md`: **impossível** (§7), com método de baseline visual definido e aprovado para 05/09/10.

**Entregáveis:** `docs/ARCHITECTURE.md`, `docs/PLATFORM_DEPS.md`, `docs/RISKS.md`, pasta `baseline/` (README + `tools/audit.py`). **Nota:** "capturas de referência" não puderam ser geradas — não existe build executável nesta árvore (`docs/ARCHITECTURE.md §7`).

**Critério de saída:** ✅ todas as dependências de plataforma listadas e cada uma com estratégia definida (substituir, emular ou remover) em `docs/PLATFORM_DEPS.md`.

### Achados que mudam o plano das fases seguintes

1. **Bloqueio R-01:** `game/libs/*` não existe no repositório. As **12** bibliotecas do include path (`pure3d` — que abriga também `pddi` —, `sim`, `radcore`, `scrooby`, `choreo`, `radmath`, `radcontent`, `poser`, `radscript`, `radsound`, `radmusic`, `radmovie`) estão ausentes, assim como o `radbuild/makefile`. A PHASE 01 **não pode começar** sem uma decisão sobre a origem da engine.
2. **Sem build de referência:** único executável completo é Xbox/2003; o build Win32 falhou no pré-link e seus `.obj` são inconsistentes com a árvore (99 `.cpp` sem `.obj`, 2 `.obj` sem `.cpp`).
3. **Assets parciais:** 1.784 `.p3d` do *pipeline* de arte (sem front-end, personagens, carros) e 104 `.mfk` (níveis 1–2); **0** `.rcf`/`.rsd`/`.rmv`.
4. **Boa notícia de arquitetura:** o jogo **não cria threads** (loading é polling no loop), o uso de STL é mínimo (38 arquivos), não há `#pragma pack`, `__declspec`, `__asm` nem endianness condicional; o teto de heap (25,96 MB) é ~100× menor que o limite do wasm32 → **wasm32 basta, memory64 é desnecessário**.
5. **Timestep:** o loop usa `elapsed` variável (não há *fixed timestep*, apesar do texto da PHASE 02) e o jogo foi afinado para **30 FPS** → decisão de timestep fica para a PHASE 02 (`RISKS.md#R-09`).

---

## PHASE 01 — Toolchain, build system e CI

**Status: ✅ CONCLUÍDA.** Toolchain fixado, CMake + Emscripten funcionando, CI verde, `shar.wasm` publicado.

**Objetivo:** o código compilar para WASM de forma reproduzível, mesmo que ainda não rode.

**Tarefas**
- [x] Converter a build (soluções do Visual Studio / makefiles) para **CMake**, um alvo por biblioteca estática + um executável final. → `CMakeLists.txt` raiz + `src/stubs/CMakeLists.txt` (13 libs stub: 12 engine + pddi) + `src/web/CMakeLists.txt` (executável `shar`)
- [x] Configurar **Emscripten** fixado numa versão (`emsdk`) e o toolchain file. → `emsdk_version.txt` (3.1.68) + `cmake/ToolchainEmscripten.cmake` + `CMakePresets.json` (presets wasm-release/debug/threads/webgpu)
- [x] Definir as flags base: `-O2`/`-O3`, `-sWASM=1`, `-sALLOW_MEMORY_GROWTH=1`, `-sUSE_WEBGPU`/binding atual do Emscripten para WebGPU *(confirmar nome vigente)*, `-pthread`, `-sPTHREAD_POOL_SIZE`, `-sASYNCIFY` apenas onde inevitável (preferir `-sPROXY_TO_PTHREAD`/loop com `emscripten_set_main_loop`). → `cmake/Flags.cmake` (documentado em `docs/TOOLCHAIN.md §3`)
- [x] Decidir **wasm32 vs memory64**: começar em wasm32 (limite de 4 GB) e medir; migrar para memory64 só se o pico de memória exigir. → **wasm32** (teto 25,96 MB → folga 100×, ver `docs/TOOLCHAIN.md §2` e `RISKS.md#R-21`)
- [x] Corrigir erros de compilação do **Clang** (código escrito para MSVC antigo): `-fpermissive` apenas como muleta temporária, com lista de débitos. → `docs/PHASE01_DEBT.md` (8 throw specs, 4 binary_function, 1 __int64, 2 #pragma error — **nenhum** precisa de -fpermissive; gnu++14 resolve)
- [x] Stubs temporários para módulos ainda não portados (gráfico, áudio, vídeo, input) para o link fechar. → `src/web/stubs_{graphics,audio,movie,input,file}.cpp` + `src/stubs/*` (13 libs stub)
- [x] **GitHub Actions**: workflow que instala o emsdk (com cache), builda, roda testes unitários em Node e publica o artefato. → `.github/workflows/build.yml` (cache, 2 presets, ctest + node tests, upload-artifact)
- [x] Servir com **COOP/COEP** (necessário para `SharedArrayBuffer`/threads). Em GitHub Pages isso não é configurável por header: usar um **service worker** (`coi-serviceworker`) ou hospedagem que permita headers. → `public/coi-serviceworker.js` (fork gzuidhof/coi-serviceworker, mit) + `public/loader.js` loga `crossOriginIsolated`
- [x] Pipeline de deploy estático (`gh-pages`/Pages) com `index.html` que só contém o canvas. → `index.html` + `public/index.html` (canvas fullscreen sem UI extra) + job `deploy` (actions/deploy-pages@v4) + fallback `peaceiris/actions-gh-pages@v4`

**Entregáveis:** ✅ `CMakeLists.txt` raiz, `CMakePresets.json`, `cmake/ToolchainEmscripten.cmake`, `cmake/Flags.cmake`, `emsdk_version.txt`, `.github/workflows/build.yml`, `index.html` mínimo (canvas only), `public/loader.js`, `public/coi-serviceworker.js`, `src/web/main.cpp` (imprime `main()` no console), `src/stubs/*`, artefato `shar.wasm` (via CI).

**Critério de saída:** ✅ push na `main` gera automaticamente um build WASM linkado e publicado; `index.html` carrega o módulo e imprime `main()` no console — validado por `tests/test_loader.mjs` e pelo workflow `build` (wasm-release + wasm-debug).

**Decisão R-01 (engine ausente) na PHASE 01:** o build mínimo proof-of-toolchain **sempre** gera `shar.wasm` sem precisar da engine; quando `game/libs/*` existir, `SHAR_ENABLE_FULL_GAME=ON` habilita o build completo (ver `docs/TOOLCHAIN.md §5` e `src/game/CMakeLists.txt`).

---

## PHASE 02 — Camada de plataforma (radcore)

**Objetivo:** o núcleo do jogo inicializa e roda um loop vazio no navegador.

**Tarefas**
- [ ] Reimplementar o backend de plataforma do `radcore` *(confirmar)* sobre POSIX/Emscripten: tempo de alta resolução (`performance.now`), sleep/yield, contadores.
- [ ] **Threads:** mapear threads da engine para `pthreads` (Web Workers); mutex, semáforos, eventos e TLS. Onde houver espera ativa, trocar por primitivas bloqueantes.
- [ ] **Loop principal:** adaptar o `while(true)` do jogo para `emscripten_set_main_loop` (ou `requestAnimationFrame`), mantendo *fixed timestep* para a simulação.
- [ ] **Memória:** adaptar os heaps/alocadores customizados; garantir alinhamento de 16 bytes; tratar `new`/`delete` e *placement new*.
- [ ] **Logging e assert:** direcionar para `console.*` com níveis; `assert` com stack trace legível (source maps / DWARF).
- [ ] **Correção de portabilidade:** tamanhos de tipo, endianness, structs `packed`, `long` (32 vs 64), `size_t`.
- [ ] Tela cheia 100% (`requestFullscreen`), canvas sem bordas, `resize` e `devicePixelRatio`.
- [ ] Testes unitários dos módulos matemáticos e utilitários rodando em Node/Chrome headless.

**Critério de saída:** o jogo inicializa todos os subsistemas base sem crash, roda o loop com *timestep* correto e loga tempo por frame no console.

---

## PHASE 03 — Sistema de arquivos e assets

**Objetivo:** o jogo lê seus arquivos de dados dentro do navegador, sem o site distribuir nada protegido.

**Tarefas**
- [ ] **Entrada de assets pelo usuário:** tela inicial simples para o usuário selecionar a pasta do jogo (File System Access API: `showDirectoryPicker`) ou arrastar arquivos; fallback com `<input webkitdirectory>`.
- [ ] Copiar/indexar os arquivos para o **OPFS** (Origin Private File System) via WASMFS com backend OPFS, para acesso rápido e síncrono em Worker; usar **IndexedDB** para metadados e como fallback.
- [ ] Validar integridade (hash/tamanho esperado) e versão do jogo; mensagem clara se faltar arquivo.
- [ ] Implementar o **leitor de `.rcf`** *(confirmar formato)* e a camada `radFile` sobre WASMFS, com leitura assíncrona e *seek* eficiente.
- [ ] **Streaming de assets:** não carregar tudo em memória; ler sob demanda por nível.
- [ ] Mapear caminhos Windows (`\`, maiúsculas/minúsculas) para o FS virtual (case-insensitive).
- [ ] **Persistência de dados do usuário:** saves, opções, configurações gráficas e keybinds em IndexedDB/OPFS, com versionamento e migração.
- [ ] Cache de assets já processados (ex.: texturas convertidas) para acelerar o 2º carregamento.
- [ ] Teste: abrir um `.p3d` real e imprimir a hierarquia de chunks no console.

**Critério de saída:** após selecionar a pasta uma vez, o jogo reabre sem pedir de novo (handle persistido, com re-autorização quando o Chrome exigir) e carrega a hierarquia de chunks de pelo menos um `.p3d` por nível.

---

## PHASE 04 — Backend gráfico WebGPU (PDDI)

**Objetivo:** substituir o backend gráfico original por um backend WebGPU e desenhar geometria texturizada.

**Tarefas**
- [ ] Localizar a **interface de dispositivo gráfico** da Pure3D (`pddi` *(confirmar)*) e documentar cada chamada que um backend precisa implementar.
- [ ] Criar o backend `pddi/webgpu`: inicialização de `GPUAdapter`/`GPUDevice`, *swapchain* (`GPUCanvasContext`), formato de cor e profundidade.
- [ ] **Recursos:** vertex/index buffers (estáticos e dinâmicos), uniform buffers, texturas 2D (mipmaps, formatos DXT/BCn quando `texture-compression-bc` existir; senão descompressão em CPU/compute), samplers, render targets.
- [ ] **Estados de render:** blending, depth/stencil, culling, scissor, viewport, máscaras de escrita.
- [ ] Estratégia de **pipelines**: cache de `GPURenderPipeline` por combinação de estado (hash), criação assíncrona (`createRenderPipelineAsync`) para evitar *stutter*.
- [ ] Ring buffers para dados dinâmicos por frame; múltiplos frames em voo.
- [ ] Tratamento de **perda de dispositivo** (`device.lost`) com recriação de recursos.
- [ ] Ferramentas de depuração: *labels* nos objetos, captura de frame (Chrome WebGPU inspector), *validation errors* no console.
- [ ] Teste de aceitação: triângulo colorido → quad texturizado → modelo `.p3d` estático rotacionando.

**Critério de saída:** um modelo real do jogo (ex.: um personagem ou veículo) é desenhado com textura e depth test no canvas via WebGPU, sem erros de validação.

---

## PHASE 05 — Pipeline de render completo

**Objetivo:** reproduzir fielmente o visual do jogo original.

**Tarefas**
- [ ] **Fixed-function → WGSL:** a engine, vindo de D3D8/PS2/GameCube, depende de pipeline fixo. Escrever um *ubershader* WGSL parametrizado (ou geração de shader por variantes) cobrindo: transformação, iluminação por vértice (direcional/pontual/ambiente), múltiplos estágios de textura, modos de combinação de cor/alfa, *alpha test* (via `discard`), fog (linear/exp) e *vertex colors*.
- [ ] Matrizes e convenções: reconciliar sistema de coordenadas, *winding order* e faixa de profundidade (D3D vs WebGPU 0..1) para não espelhar a cena.
- [ ] **Animação e skinning:** esqueletos, *blend shapes*, animação de vértices/UV, transformações por instância.
- [ ] **Efeitos especiais:** partículas, *billboards*, sombras (projetadas/blob), reflexos/environment maps, céu, água, lens flare, efeitos de câmera.
- [ ] **Rendering de UI/HUD e texto:** quads 2D, fontes bitmap, *scissor*, escalas para qualquer proporção (4:3, 16:9, ultrawide) mantendo o HUD correto.
- [ ] Ordenação de transparências e *draw calls*; *batching* de geometria estática.
- [ ] Sistema de **qualidade configurável** (resolução interna, MSAA 1×/4×, distância de visão) nas opções do jogo.
- [ ] **Testes de regressão visual:** capturar frames de cenas-chave e comparar com a baseline da PHASE 00 (diferença por pixel com tolerância).
- [ ] Carregar e renderizar: tela de título, front-end/menus, Level 1 (Springfield) parado, depois com NPCs animados.

**Critério de saída:** menu principal e o mundo do Level 1 renderizam com aparência equivalente ao original (aprovado pela comparação com a baseline), a ≥ 30 FPS.

---

## PHASE 06 — Áudio e vídeo

**Objetivo:** som e cutscenes completos.

**Tarefas — Áudio**
- [ ] Implementar o backend da camada de som *(`radsound`/`radmusic` — confirmar)* sobre **Web Audio API** com **AudioWorklet** para mixagem de baixa latência.
- [ ] Decodificar os formatos de áudio do jogo (PCM/ADPCM/formato proprietário) em C++ (WASM) para um buffer de mixagem.
- [ ] **Streaming** de música e diálogos longos (sem carregar tudo na memória); *ring buffer* entre thread de decodificação e Worklet.
- [ ] Áudio 3D posicional (volume/pan/doppler/atenuação por distância), prioridade e limite de vozes.
- [ ] Controles de volume (música, SFX, voz) e persistência.
- [ ] Tratar a **política de autoplay**: criar/retomar o `AudioContext` na primeira interação do usuário (a tela de seleção de assets já serve como esse gesto).
- [ ] Sincronização de áudio com a simulação e *lip sync* dos diálogos.

**Tarefas — Vídeo**
- [ ] Identificar o codec das cutscenes (`.rmv`/Bink — *confirmar*) e a licença necessária; decidir entre: (a) decodificador em WASM, (b) **WebCodecs** após conversão no cliente, (c) conversão única dos vídeos do usuário na primeira execução e cache no OPFS.
- [ ] Renderizar o vídeo como textura WebGPU (`importExternalTexture` ou upload de frames) em tela cheia, com áudio sincronizado.
- [ ] Suporte a **pular cutscene** e ao parâmetro de URL `?skipmovie` (pula os vídeos de abertura, útil para desenvolvimento e testes).

**Critério de saída:** abertura, menus, diálogos, música e cutscenes funcionam com sincronia correta; sem estalos/*underruns* em 10 minutos de jogo.

---

## PHASE 07 — Input

**Objetivo:** controle completo por teclado, mouse e gamepad, com remapeamento.

**Tarefas**
- [ ] Substituir o backend de input (DirectInput/XInput *— confirmar*) por uma camada que alimenta o sistema de input do jogo a partir do navegador.
- [ ] **Teclado:** `KeyboardEvent.code` (layout independente, ex.: WASD funciona em AZERTY); tratar foco, teclas repetidas e teclas reservadas pelo navegador (`keyboard.lock()` em tela cheia).
- [ ] **Mouse:** **Pointer Lock API** para câmera e para menus; botões e roda.
- [ ] **Gamepad API:** polling por frame, mapeamento padrão (`standard`), zonas mortas, gatilhos analógicos, D-pad, conexão/desconexão a quente, múltiplos controles.
- [ ] **Presets de controle** para Xbox e PlayStation (ícones e rótulos de botões no HUD/menus trocam conforme o controle detectado), alternáveis nas opções.
- [ ] **Vibração/rumble:** `vibrationActuator.playEffect` (dual-rumble), mapeado aos eventos de impacto, colisão e buzina do jogo.
- [ ] **Remapeamento de teclas** na tela de opções, com detecção de conflitos e botão "restaurar padrão"; salvo em IndexedDB.
- [ ] Alternância automática entre teclado/mouse e gamepad (últimos inputs usados definem os ícones exibidos).
- [ ] Suporte a toque opcional (Pointer Events) para menus, sem comprometer o fluxo desktop.
- [ ] Testes: mapa de todos os comandos do jogo (andar, correr, pular, atacar, entrar/sair do veículo, buzina, freio de mão, câmera, pausa, mapa).

**Critério de saída:** é possível navegar nos menus e controlar todas as ações do jogo com teclado+mouse **e** com controle Xbox/PlayStation, com remapeamento persistente após recarregar a página.

---

## PHASE 08 — Gameplay core

**Objetivo:** o jogo é jogável de ponta a ponta nos sistemas principais.

**Tarefas**
- [ ] **Física e colisão** (`sim` *— confirmar*): validar comportamento de veículos, colisões com cenário, queda de objetos, quebra de props; checar **determinismo** de ponto flutuante entre compilações (flags `-ffp-contract=off`, evitar `-ffast-math` onde afetar a simulação).
- [ ] **Veículos:** direção, suspensão, derrapagem, dano, trocar de carro, carros de tráfego e IA.
- [ ] **Personagens:** movimento a pé, pulo, ataques, interações, NPCs, multidão, animações e transições (`choreo`/`poser`).
- [ ] **Sistema de missões:** executar os scripts de missão *(`.mfk` — confirmar)* e o parser de comandos; objetivos, condições, *stages*, cronômetros, perseguições, corridas de rua, bônus.
- [ ] **Colecionáveis e progressão:** moedas, wasp cameras, cartas, gags, lojas, trajes, upgrades de carros, bônus game.
- [ ] **Carregamento de níveis (1 a 7)** e mini-níveis/interiores, com transições sem travar.
- [ ] **HUD, mapa, menus de pausa, diálogos e legendas.**
- [ ] **Save/Load:** reimplementar a camada de memory card/arquivos de save sobre IndexedDB; múltiplos slots; compatibilidade de formato; recuperação se o save corromper.
- [ ] **Opções do menu persistentes:** áudio, vídeo, controles, idioma, legendas.
- [ ] Suite de testes de jogo: *smoke test* automatizado (Playwright/Chrome com WebGPU) que inicia o jogo, carrega o Level 1 e anda 60 s sem erro.

**Critério de saída:** é possível jogar o **Level 1 completo** (todas as missões, corrida de rua e bônus) e salvar/carregar sem crash ou *soft-lock*.

---

## PHASE 09 — Performance e estabilidade

**Objetivo:** experiência fluida e estável em máquinas comuns.

**Tarefas**
- [ ] **Profiling:** Chrome Performance + traces WebGPU; medir CPU (WASM), GPU, GC de JS, uso de memória por frame.
- [ ] **CPU/WASM:** `-O3`, LTO, `wasm-opt`, **WASM SIMD** (`-msimd128`) para matemática/skinning, *bulk memory*; reduzir chamadas JS↔WASM por frame.
- [ ] **GPU:** reduzir troca de pipelines, *batching*, *instancing*, frustum/occlusion culling, LOD, *mipmaps*, compressão de texturas.
- [ ] **Shader/pipeline cache:** pré-aquecer as variantes de pipeline comuns durante o loading para eliminar *hitches* (compilação assíncrona).
- [ ] **Memória:** vazamentos (checagem de contagem de alocações entre carregar/descarregar nível), fragmentação, limite do wasm32; decidir pela migração a **memory64**.
- [ ] **Loading:** *streaming* em *background* via threads, mostrar progresso; cache de assets convertidos no OPFS para o 2º boot ser rápido.
- [ ] **Tamanho do download:** `.wasm` comprimido (Brotli), carregamento por *streaming compile* (`WebAssembly.instantiateStreaming`) e cache via service worker.
- [ ] **Estabilidade:** teste de 2 horas contínuas (*soak test*), troca de aba/minimizar/restaurar, perda de WebGPU device, redimensionar janela, desconectar controle, quota de armazenamento cheia.
- [ ] **Mensagens de erro úteis** em vez de tela preta: sem WebGPU, sem isolamento COOP/COEP, assets ausentes, memória insuficiente.
- [ ] Orçamento alvo: **60 FPS estáveis** a 1080p numa GPU intermediária; *frame time* p95 < 20 ms; pico de RAM documentado.

**Critério de saída:** *soak test* de 2 h sem crash nem vazamento crescente; 60 FPS nos cenários mais pesados (cidade densa com tráfego e perseguição) na máquina de referência.

---

## PHASE 10 — Release: jogo 100% completo no Chrome latest

**Objetivo:** paridade total com o jogo original, rodando no Chrome estável mais recente.

**Checklist de conclusão (todos obrigatórios)**

*Conteúdo*
- [ ] Os **7 níveis** jogáveis do início ao fim, com todas as missões da história, missões bônus, corridas de rua e o bônus game.
- [ ] Todos os colecionáveis, lojas, trajes, carros e desbloqueios funcionando.
- [ ] Todas as **cutscenes**, diálogos, legendas e **créditos**.
- [ ] Final do jogo alcançável e o **100%** de progresso registrado corretamente.

*Plataforma*
- [ ] Roda no **Chrome estável mais recente** (Windows, Linux, macOS) com WebGPU, sem flags experimentais.
- [ ] Site 100% estático (GitHub Pages/CDN), **só o jogo em tela cheia**, sem elementos extras na página.
- [ ] Build e deploy **automáticos** via GitHub Actions a cada mudança.

*Persistência*
- [ ] Saves, opções do menu, configurações gráficas e keybinds persistem entre sessões e entre atualizações do site.
- [ ] Os handles/arquivos de assets do usuário persistem; fluxo de reautorização claro.

*Input*
- [ ] Teclado (WASD), mouse e controles **Xbox e PlayStation** com presets alternáveis e rumble.

*Qualidade*
- [ ] Nenhum **crash** ou *soft-lock* conhecido; zero erros de validação do WebGPU no console durante uma partida completa.
- [ ] 60 FPS estáveis na máquina de referência; *soak test* de 2 h aprovado.
- [ ] Comparação visual com a baseline: sem regressões visíveis.
- [ ] Playthrough completo gravado (do menu aos créditos) como evidência.

*Documentação*
- [ ] `README.md` com requisitos (Chrome latest, WebGPU, COOP/COEP), como fornecer os assets, controles e problemas conhecidos.
- [ ] `docs/` atualizado: arquitetura final, decisões técnicas e lista de mudanças em relação ao código original.

**Critério de saída (definição de "pronto"):** uma pessoa abre o site no Chrome latest, seleciona a pasta do próprio jogo uma única vez, joga do menu inicial até os créditos, fecha e volta no dia seguinte com tudo salvo — sem crash, sem flags e sem intervenção manual.

---

## Riscos principais

| Risco | Impacto | Mitigação |
|-------|---------|-----------|
| Codec de vídeo proprietário (`.rmv`/Bink) | Cutscenes indisponíveis | Decisão na PHASE 00; conversão no cliente ou decodificador em WASM |
| Fixed-function → WGSL com diferenças visuais sutis | Aparência diferente do original | Ubershader + testes de regressão visual desde a PHASE 05 |
| Limite de memória do wasm32 (4 GB) | Crash em níveis grandes | Streaming de assets; migração a memory64 na PHASE 09 |
| Threads exigem COOP/COEP | Não carrega em hospedagem sem headers | Service worker de isolamento ou hospedagem com headers |
| Código antigo assume MSVC/32 bits | Bugs sutis de portabilidade | Auditoria na PHASE 00; sanitizers no build nativo de referência |
| Determinismo da física | Comportamento diferente do original | Flags de FP estritas; testes de repetibilidade na PHASE 08 |
| Políticas do Chrome (autoplay, permissões de arquivo) | Fluxo de entrada confuso | Tela inicial com gesto do usuário; reautorização guiada |
| Direitos autorais dos assets e do código | Risco legal ao distribuir | Site sem assets; usuário fornece os próprios arquivos |
