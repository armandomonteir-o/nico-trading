## O que muda

Descreva de forma objetiva o problema resolvido e a abordagem escolhida.

## Issue relacionada

Closes #

## Checklist de qualidade

- [ ] `make check` passou localmente (`ruff`, `mypy --strict`, `pytest --cov >= 85%`)
- [ ] Nenhuma operação financeira usa `float` no domínio (`Decimal` obrigatório)
- [ ] Testes determinísticos adicionados/atualizados (sem rede e sem `datetime.now()`)
- [ ] ADR adicionado ou atualizado em `docs/ADR/` (se houve decisão arquitetural)
- [ ] Nenhum segredo, `.env` ou dado local incluído no diff
