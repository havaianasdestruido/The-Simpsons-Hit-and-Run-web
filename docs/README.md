# docs/ — documentação do port

| Arquivo | Conteúdo | Fase |
|---|---|---|
| [`ARCHITECTURE.md`](ARCHITECTURE.md) | Árvore real do repositório, camadas, dependências ausentes, premissas de MSVC/32 bits/endianness, memória, threads, loop, formatos de arquivo | 00 |
| [`PLATFORM_DEPS.md`](PLATFORM_DEPS.md) | Inventário completo de dependências de plataforma com **estratégia por item** (Substituir / Emular / Remover / Manter) e fase | 00 |
| [`RISKS.md`](RISKS.md) | Matriz de risco (22 itens), evidência por risco, riscos descartados pela auditoria | 00 |

Baseline e ferramenta de auditoria ficam em [`../baseline/`](../baseline/README.md).

## Como reproduzir os números

```bash
python3 baseline/tools/audit.py                     # relatório em texto
python3 baseline/tools/audit.py --json baseline/audit-baseline.json
```

Nenhuma dependência externa: só a árvore e a stdlib do Python 3.
