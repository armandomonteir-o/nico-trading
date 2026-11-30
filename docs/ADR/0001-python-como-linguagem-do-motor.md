# ADR-0001: Python 3.12 como linguagem do motor quantitativo

- **Status:** Aceito
- **Data:** 2026-11-30

## Contexto

O `nico-trading` nasce como um laboratório funcional para aprender o domínio de trading, praticar arquitetura bem definida e documentar decisões reais de negócio. Ao escolher a linguagem do motor de pesquisa, backtesting e gestão de risco, pesam dois fatores igualmente importantes: **aderência técnica ao domínio** e **domínio técnico real do desenvolvedor**.

## Decisão

Adotar **Python 3.12+** com tipagem estrita (`mypy --strict`), contratos validados em runtime (`pydantic v2`), lint/formatação (`ruff`) e testes automatizados (`pytest`) para o motor quantitativo e os plug-ins de mercado.

## Alternativas consideradas

- **Rust / C++:**
  - *Prós:* latência de microssegundos, ausência de garbage collector e máxima segurança de memória.
  - *Contras:* **não há domínio técnico prévio em Rust**, o que somaria a curva de aprendizado de uma linguagem complexa ao aprendizado do domínio financeiro — comprometendo a entrega e a qualidade do projeto. Além disso, em swing trade (`1d` / `4h`), o gargalo nunca é latência de microssegundos.
- **TypeScript / Node.js:**
  - *Prós:* stack principal do dia a dia (Next.js/React/TS) e excelente performance para I/O concorrente de rede.
  - *Contras:* ecossistema numérico, estatístico e quantitativo (`numpy`, `pandas`, `plotly`, `alpaca-py`, `ccxt`) é muito mais fraco que o de Python.
  - *Onde entra:* reservado para a Etapa 2 (dashboard web em Next.js + TypeScript, ver ADR-0006), aplicando a melhor linguagem para cada camada.
- **Python (escolhida):**
  - *Prós:* foi a primeira linguagem estudada (base sólida e familiaridade prática com scraping e *Command Pattern*), somada ao ecossistema padrão da indústria para séries temporais e finanças quantitativas.

## Trade-offs assumidos

- **Throughput de I/O concorrente e CPU pura:** Node.js pode ser mais rápido em requisições HTTP concorrentes e Rust é ordens de grandeza mais rápido em CPU pura. Em swing trade (`1d`/`4h`), esse custo é irrelevante frente à clareza de modelagem e à produtividade científica.
- **Tipagem dinâmica em runtime:** mitigada com `mypy --strict` no CI e `pydantic v2` nas fronteiras.
- **Precisão binária de `float`:** eliminada na camada financeira pelo uso obrigatório de `decimal.Decimal` (ADR-0004).
