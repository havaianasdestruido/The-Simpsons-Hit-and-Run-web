# docs/ — documentação do port

| Arquivo | Conteúdo | Fase |
|---|---|---|
| [`ARCHITECTURE.md`](ARCHITECTURE.md) | Árvore real do repositório, camadas, dependências ausentes, premissas de MSVC/32 bits/endianness, memória, threads, loop, formatos de arquivo | 00 |
| [`PLATFORM_DEPS.md`](PLATFORM_DEPS.md) | Inventário completo de dependências de plataforma com **estratégia por item** (Substituir / Emular / Remover / Manter) e fase | 00 |
| [`RISKS.md`](RISKS.md) | Matriz de risco (22 itens), evidência por risco, riscos descartados pela auditoria | 00 |
| [`TOOLCHAIN.md`](TOOLCHAIN.md) | **PHASE 01:** versão Emscripten fixada, flags base, decisão wasm32 vs memory64, COOP/COEP, stubs, deploy | 01 |
| [`PHASE01_DEBT.md`](PHASE01_DEBT.md) | **PHASE 01:** lista de débitos de portabilidade MSVC→Clang (throw specs, binary_function, __int64…) | 01 |

Baseline e ferramenta de auditoria ficam em [`../baseline/`](../baseline/README.md).

## Como reproduzir os números

```bash
python3 baseline/tools/audit.py                     # relatório em texto
python3 baseline/tools/audit.py --json baseline/audit-baseline.json
```

Nenhuma dependência externa: só a árvore e a stdlib do Python 3.

## Como buildar (PHASE 01)

```bash
# Sem Emscripten (valida CMake e stubs):
cmake --preset native-debug
cmake --build build/native-debug

# Com Emscripten (gera shar.wasm):
emcmake cmake --preset wasm-release
cmake --build build/wasm-release
python3 -m http.server -d build/wasm-release/dist 8000
# abrir http://localhost:8000 no Chrome latest

# Testes:
node tests/test_loader.mjs   # sem Emscripten
node tests/test_audit.mjs
ctest --preset wasm-release  # com Emscripten
```

Ver `TOOLCHAIN.md` para presets, flags e decisão wasm32.
