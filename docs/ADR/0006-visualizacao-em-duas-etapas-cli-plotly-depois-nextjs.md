# ADR-0006: Visualização em duas etapas (CLI + Plotly primeiro, FastAPI + Next.js depois)

- **Status:** Aceito
- **Data:** 2026-11-30

## Contexto

O projeto compõe um portfólio com foco principal em engenharia **fullstack (Next.js/TypeScript)** e secundário em engenharia de sistemas/dados. Construir simultaneamente o motor quantitativo em Python, uma API REST/WebSocket e um frontend completo em Next.js desde o primeiro commit aumenta muito o risco de escopo inchado e entrega incompleta.

## Decisão

Dividir a camada de visualização em duas etapas explícitas:

1. **Etapa 1 (MVP do motor — Fases 1 a 3):**
   - **CLI (`Typer` + `Rich`)** para rodar seleção, coleta, backtest e paper trading.
   - **Relatório HTML estático e interativo (`Plotly`)** gerado diretamente a partir do ledger SQLite, comparando curva de capital, drawdown, métricas por política de risco e benchmarks (`Buy & Hold`).
2. **Etapa 2 (Camada Fullstack — Fase 5, após o motor validado):**
   - Expor o ledger e os relatórios via **FastAPI** (reaproveitando os contratos `pydantic`).
   - Construir um **Dashboard em Next.js + TypeScript** consumindo a API para inspecionar simulações, políticas de risco, eventos do ledger e o status do kill switch.

## Trade-offs assumidos

- **Não há interface web já na Fase 1:** decisão deliberada para garantir que o motor financeiro, os testes e o rigor estatístico estejam sólidos antes de investir tempo em UI.
- **Zero retrabalho na Etapa 2:** como o domínio já usa `pydantic` e o ledger é imutável, plugar o FastAPI depois é apenas adicionar um adaptador de leitura.
