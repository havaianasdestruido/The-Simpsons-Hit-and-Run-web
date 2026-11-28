# PHASE 01 — Débitos de portabilidade (MSVC → Clang/Emscripten)

> Como exigido pelo roteiro: "`-fpermissive` apenas como muleta temporária,
> **com lista de débitos**".  Este arquivo é essa lista.  Todo item tem:
> contagem medida, onde, severidade e estratégia.

**Medido por:** `baseline/tools/audit.py` + `grep -R` em `game/code/` no commit base `0ee2c37`.

---

## 1. throw specs em operator new/delete

| Ocorrências | Arquivos | Código |
|-------------|----------|--------|
| 8 | `memory/srrmemory.h` (4), `memory/srrmemory.cpp` (4) | `void* operator new(size_t) throw(std::bad_alloc)` / `throw()` |

**Problema:** throw specs dinâmicas foram removidas no C++17; em `-std=c++17` viram erro.

**Estratégia PHASE 01:** compilar em `-std=gnu++14` (throw specs viram warning).  Quando migrar para C++17+, remover os `throw(...)` ou trocar por `noexcept(false)`.

**Flag temporária:** nenhuma — `gnu++14` já resolve, sem `-fpermissive` necessário.

---

## 2. std::binary_function

| Ocorrências | Arquivo |
|-------------|---------|
| 4 | `render/Culling/WorldScene.cpp` |

**Problema:** removido no C++17 (`<functional>`).

**Estratégia:** polyfill `namespace std { template<class A,B,C> struct binary_function { ... }; }` atrás de `#if __cplusplus >= 201703L`, ou editar as 4 linhas quando o build completo for habilitado.  Na PHASE 01 não bloqueia (build mínimo não compila esse arquivo).

---

## 3. __int64

| Ocorrências | Arquivo |
|-------------|---------|
| 1 | `main/globaltypes.h:27` |

**Problema:** extensão MSVC; em `-std=c++14` estrito é erro.

**Estratégia:** compilar em `gnu++14` (aceita como extensão) ou trocar por `int64_t` / `long long` (1 linha).

---

## 4. #pragma error(...)

| Ocorrências | Arquivos |
|-------------|----------|
| 2 | `memory/memoryutilities.cpp:475,535` |

**Problema:** `#pragma error` não existe (typo de autor); deveria ser `#error`.

**Estratégia:** em `src/platform/web` já usamos `#error`; no build completo, patch cirúrgico: `sed 's/#pragma error/#error/'`.

---

## 5. __attribute__((aligned(16)))

| Ocorrências | Arquivo |
|-------------|---------|
| 10 | `render/IntersectManager/IntersectManager.cpp` |

**Problema:** nenhum — já é GCC/Clang; MSVC não compilava este arquivo (ver `ARCHITECTURE.md §5`).

**Estratégia:** manter.

---

## 6. Outros (não-débitos, verificados como 0)

| Item | Contagem | Nota |
|------|----------|------|
| `#pragma pack` | 0 | nenhum débito |
| `__declspec` / `__asm` / `__stdcall` | 0 | — |
| `register` storage | 0 | — |
| `alloca(` | 0 | — |
| `for`-scope antigo | 0 | — |
| `__declspec(naked)` | 0 | — |

---

## 7. Uso de `-fpermissive`

**Decisão PHASE 01:** **não usar `-fpermissive`**.  Todos os débitos acima são resolvidos por `-std=gnu++14` e patches de 1 linha.  `-fpermissive` só seria necessário se tentássemos compilar `game/code/*` sem os headers da engine — mas esse build está desabilitado até R-01 ser resolvido (ver `TOOLCHAIN.md §5`).

Se algum CI futuro precisar de `-fpermissive` como muleta temporária, deve:

1. Adicionar `add_compile_options(-fpermissive)` atrás de `if(SHAR_ALLOW_FPERMISSIVE)` no `CMakeLists.txt`
2. Registrar aqui o hash do commit onde foi habilitado e o motivo
3. Abrir issue para remover

**Até agora, nenhum commit usou `-fpermissive`.**

---

## 8. Flags globais aplicadas

```cmake
add_compile_options(-Wall -Wextra -Wno-unknown-pragmas)
add_compile_options(-std=gnu++14)
add_compile_options(-ffp-contract=off)  # determinismo de física (R-09)
```

Ver `cmake/Flags.cmake` para flags de Emscripten (`-sWASM=1`, `-pthread`, etc.).

