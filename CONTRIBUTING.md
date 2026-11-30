# Guia de Contribuição — nico-trading

## Fluxo de trabalho

1. Crie uma branch a partir de `main`: `feat/<assunto>`, `fix/<assunto>` ou `docs/<assunto>`.
2. Mantenha commits atômicos seguindo **Conventional Commits** (`feat:`, `fix:`, `docs:`, `refactor:`, `test:`, `chore:`).
3. Antes de abrir PR, rode todas as verificações locais:

```bash
make check
```

## Regras de código e arquitetura

- **Domínio puro:** nada em `src/nico_trading/domain/` pode fazer I/O, acessar rede, banco ou `datetime.now()`.
- **Precisão financeira:** todo preço, quantidade, taxa e saldo usa `decimal.Decimal` — nunca `float`.
- **Tipagem estrita:** código novo deve passar em `mypy --strict` sem `Any` nem `# type: ignore` sem justificativa.
- **Testes obrigatórios:** qualquer regra de negócio ou política de risco nasce com teste unitário determinístico (cobertura mínima de 85% no CI).
- **ADRs:** mudou arquitetura, persistência, fonte de dados ou regra de risco? Registre a decisão e os trade-offs em [`docs/ADR/`](docs/ADR/README.md).
