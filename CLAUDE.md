# CLAUDE.md — Instruções do projeto nico-trading

Este repositório segue a skill global **`projeto-portfolio`** (`~/.claude/skills/projeto-portfolio/SKILL.md`). Leia-a ao iniciar novas fases ou grandes mudanças.

## Regras invioláveis de trabalho com o Armando

1. **Armando no volante:** antes de implementar qualquer issue, alinhe o desenho técnico em poucas linhas; depois de implementar e rodar `make check`, **mostre os arquivos para revisão guiada antes de commitar, abrir PR ou mergear**.
2. **ADRs com a voz real dele:** nunca escreva trade-offs genéricos no piloto automático. Domínio técnico do dev e custo cognitivo são critérios arquiteturais reais.
3. **Zero atribuição de IA:** nunca inclua `Co-authored-by` ou assinaturas de IA em commits, PRs, issues ou docs.
4. **Espelhamento no segundo cérebro (`~/Documentos/personal-journaling`):** conceitos transferíveis viram nota em `aprendizados/` (skill `estudo`) e alimentam a apostila viva `projetos/2026-11-30-livro-nico-trading.md` (skill `apostila`, rumo à apostila mestre no fim do projeto).

## Invariantes de código

- **Microkernel Core puro (`src/nico_trading/domain/`):** zero I/O, zero rede, zero `datetime.now()` direto (use `Clock`), zero import de `adapters/` ou `application/`.
- **Dinheiro sempre em `Decimal`:** nunca usar `float` em preço, quantidade, taxa, saldo ou stop. No SQLite, persistir como `TEXT` exato.
- **Segurança de dados:** `FallbackMarketDataAdapter` permite `YahooLabMarketDataAdapter` em `BACKTEST`/`PAPER`/`TESTNET`, mas **sempre bloqueia em `LIVE`**.
- **Qualidade obrigatória antes de abrir PR:** `make check` (`ruff check`, `mypy --strict`, `pytest --cov >= 85%`).
- **Documentação viva por issue:** toda issue entrega `docs/specs/issue-NNN-<slug>.md` e atualiza `CHANGELOG.md` (`[Unreleased]`).

## Estado atual (atualizado em 2026-11-30)

- **Concluído na Milestone 1:** `#3` (cache SQLite `Decimal`/`TEXT`) e `#4` (`YahooLabMarketDataAdapter` + `FallbackMarketDataAdapter`).
- **Próximas issues da Milestone 1:** `#14` (Plug-in oficial Alpaca Ações EUA `1d`), `#5` (Seletor objetivo de 5 ativos sem *look-ahead bias*) e `#6` (CLI Typer/Rich + Command Pattern).
- **ADRs ativos:** `docs/ADR/0001` a `0006` (Microkernel + Command Pattern, Plug-in 1 Ações EUA/Alpaca `1d` → Plug-in 2 Cripto/CCXT sem alterar o Core, `ATR` vs. `FixedStreak`).
