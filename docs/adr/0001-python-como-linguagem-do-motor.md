# ADR-0001: Python 3.12 como linguagem do motor quantitativo

- **Status:** Aceito
- **Data:** 2026-11-30

## Contexto

Ao iniciar um sistema de trading algorítmico e backtesting voltado para estudo, validação estatística e portfólio, surge a pergunta natural: **Python é realmente a melhor linguagem, ou deveríamos usar Rust, C++, Go ou TypeScript?**

O sistema vai operar em horizonte de **swing trade (`4h` e `1d`)**, fazer análise de séries temporais, rodar backtests de múltiplos anos e se conectar a exchanges via APIs REST/WebSocket.

## Decisão

Adotar **Python 3.12+** com tipagem estrita (`mypy --strict`), validação de contratos em runtime (`pydantic v2`), lint/formatação (`ruff`) e testes automatizados (`pytest`) para todo o motor de pesquisa, backtest, risco e execução.

## Alternativas consideradas

- **Rust / C++:**
  - *Prós:* latência de microssegundos, ausência de garbage collector, segurança de memória em tempo de compilação.
  - *Contras:* ecossistema de pesquisa quantitativa, visualização interativa e integração rápida com exchanges é muito menor; custo de desenvolvimento 3x–5x maior para testar hipóteses.
  - *Por que não agora:* em swing trade (`4h`/`1d`), o gargalo nunca é CPU de microssegundos — é qualidade do sinal, modelagem de custos e latência de rede da exchange.
- **TypeScript / Node.js:**
  - *Prós:* aproveita a stack principal do autor (Next.js/React/TS) e tem ótima tipagem.
  - *Contras:* ecossistema numérico/estatístico (`numpy`, `pandas`, `scipy`, `statsmodels`, `plotly`) é muito inferior ao de Python.
  - *Onde entra:* reservado para a futura camada de dashboard web (ver ADR-0006), demonstrando escolha técnica adequada ao domínio em vez de forçar uma única linguagem para tudo.
- **Go:**
  - *Prós:* excelente para serviços concorrentes e binário único.
  - *Contras:* mesmo problema de ecossistema estatístico/quantitativo e menor ergonomia para modelagem de dados financeiros.

## Trade-offs assumidos

- **Performance bruta menor que Rust/C++:** aceitável porque o sistema não faz *High-Frequency Trading* (HFT) nem *market making*. Se um cálculo de backtest vetorizado precisar de velocidade no futuro, bibliotecas em C/Rust sob o capô (`numpy`/`polars`) cobrem a lacuna.
- **Tipagem não é imposta pelo runtime por padrão:** mitigado com `mypy --strict` obrigatório no CI e `pydantic` na fronteira de entrada/saída.
- **Risco de `float` em dinheiro:** mitigado por regra arquitetural usando `Decimal` em toda a camada financeira (ver ADR-0004).
