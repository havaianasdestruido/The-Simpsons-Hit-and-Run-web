# baseline/ — referência de comparação (PHASE 00)

Este diretório existe porque o `PHASES.md` pede uma **baseline** com capturas de
referência e métricas (FPS, RAM, tempo de loading) para validar as fases 05, 09 e 10.

## Veredito da auditoria: **não é possível gerar uma baseline de execução**

Ver `docs/ARCHITECTURE.md §7`. Resumo das evidências:

| Artefato procurado | Encontrado? | Por que não serve |
|---|---|---|
| `.exe` de PC (Win32) funcional | ❌ | `game/build/win32/{Release,Tune}` têm `.obj` mas **nenhum `.exe`**; `Debug` tem 15 `.obj` e o `BuildLog.htm` mostra `error PRJ0019` (pré-link `ridl.exe` falhou). |
| `.exe` Xbox | ✅ `SRR2xr.exe` (3,65 MB) e `SRR2xd.exe` (10,98 MB) | PE de **2003** (`timestamp 2003-07-05`), alvo Xbox, exige Xbox original/emulador + o disco do jogo. Não executa no sandbox nem num PC comum. |
| Binário PS2 / GC | ⚠️ objetos `.o`/`.d` | Build interrompida; sem imagem de disco (`.gcm`/ELF) no repo. |
| Fonte da engine | ❌ | Sem ela, qualquer rebuild reproduzível é impossível. |
| Screenshots/vídeos do original | ❌ | Nenhum arquivo de imagem/vídeo de jogo no repo (só 41 ícones de ferramenta). |
| Assets completos do jogo | ❌ | `.rcf`/`.rsd`/`.rmv` = **0** arquivos. Os `.p3d` são saída parcial de pipeline (sem FE/chars/cars). |

Portanto uma baseline de execução **não pode ser fabricada** aqui — fabricá-la com
imagens geradas por IA seria enganoso e contaminaria a comparação da PHASE 05.

## O que **é** a baseline nesta fase

### 1. Baseline de formato (verificável, automatizada)

`baseline/tools/audit.py` produz métricas reprodutíveis da árvore, incluindo a
validação estrutural de **1.784/1.784** arquivos `.p3d` (magic `P3D`, header,
caminhamento de chunks até EOF exato). Isso é a referência contra a qual o parser
da PHASE 03 deve bater byte a byte.

```bash
python3 baseline/tools/audit.py            # relatório
python3 baseline/tools/audit.py --json baseline/audit-baseline.json
```

### 2. Baseline de números-alvo (para 05/09)

| Métrica | Valor de referência | Fonte |
|---|---|---|
| FPS alvo do jogo original | **30 FPS** (`DemoProfiler(1850) // about a minute at 30 fps`) | `game/code/main/game.cpp:257` |
| Teto de heaps Win32 (release) | **25,96 MB** | `game/code/memory/srrmemory.cpp` (medido pelo audit) |
| Teto de heaps Win32 (debug) | **40,96 MB** | idem |
| Limite wasm32 | 4.096 MB → folga **~100×** | — |
| Arquivos `.p3d` por nível (amostra do repo) | L01B: 161 · L02: 101 · L03: 128 · L04: 164 · L05: 100 · L06: 128 · L07: 130 | `git ls-files` |
| Bytes `.p3d` por nível | L04: 70,0 MB · L01B: 71,3 MB · L07: 54,5 MB | idem |
| Scripts `.mfk` | 104 (níveis 1–2 + general) · 147 comandos distintos | audit |
| Comprimento do caminho de inicialização | `WinMain → Win32Platform::InitializeFoundation → radMemory/radPlatform/radTime/radDbgCom/radDbgWatch/radFile → Game::Initialize → Game::Run` | `main/win32main.cpp`, `main/game.cpp` |

### 3. Método de baseline visual para a PHASE 05 (proposto)

Como o repo não contém o jogo de venda nem a engine, a única referência visual
legítima é **o próprio jogo original rodando com a cópia do usuário**. Fica
registrado como método fechado nesta fase:

1. A captura de referência é produzida **pelo usuário**, a partir da sua cópia legal
   do jogo (`?skipmovie`/`skipfe` do próprio jogo original para ir direto ao nível).
   Nada é distribuído no repositório.
2. Escolha fixa de cenas: (a) tela de título; (b) menu principal; (c) Level 1 —
   câmera estática em frente à casa dos Simpsons; (d) Level 1 — perseguição com tráfego.
3. Cada frame de referência é salvo como PNG **fora do repositório** (ou em
   `baseline/reference/`, **ignorado pelo git**), acompanhado de metadados
   (resolução, FPS, renderizador do original).
4. A comparação da PHASE 05 usa tolerância por pixel + SSIM, reportada no CI.

> Enquanto o item 1 não existir, **a PHASE 05 não pode ser declarada concluída** —
> está registrado como `docs/RISKS.md#R-08`.

## Conteúdo deste diretório

```
baseline/
├── README.md            ← este arquivo (método + números de referência)
└── tools/
    └── audit.py         ← auditoria automatizada (determinística, sem deps)
```
