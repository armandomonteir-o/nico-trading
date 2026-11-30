# ADR-0002: Arquitetura Microkernel (Plug-ins) + Command Pattern e engine única

- **Status:** Aceito
- **Data:** 2026-11-30

## Contexto

O sistema precisa operar inicialmente com **Ações dos EUA (Alpaca)** e, em seguida, estender-se para **Criptomoedas (CCXT)** sem reescrever o motor de backtest, o ledger ou as políticas de risco. Além disso, separar código de backtest do código de paper trading cria *strategy drift* (testar uma lógica e executar outra).

Baseado em *Fundamentos da Arquitetura de Software* (Mark Richards & Neal Ford), buscamos um estilo com alta **simplicidade, testabilidade e extensibilidade**, sem o custo operacional de microsserviços.

## Decisão

Adotar **Arquitetura Microkernel (Plug-in Architecture)** combinada com **Ports & Adapters** no núcleo e **Command Pattern** na camada de aplicação:

- **Core System (`domain/`):** mínimo, estável e 100% puro (zero I/O, zero rede, zero `datetime.now()`). Contém modelos em `Decimal`, ledger imutável, políticas de risco (`RiskPolicy`), `HardLimitsGuard`, `KillSwitch` e os contratos (`Protocol`) que os plug-ins devem cumprir.
- **Aplicação (`application/` — Command Pattern):** cada caso de uso operacional (`CollectCandlesCommand`, `SelectUniverseCommand`, `RunBacktestCommand`) é um comando explícito e testável que coordena o Core e os plug-ins.
- **Plug-ins de Mercado (`adapters/`):** módulos independentes encapsulando fonte de dados, calendário de pregão, taxas/slippage e corretora de cada mercado (Plug-in 1: `alpaca` Ações EUA; Plug-in 2: `ccxt` Cripto).
- **Engine única:** exatamente o mesmo núcleo de estratégia, risco e ledger roda no backtest histórico, no paper trading e na conta demo/testnet.

## Alternativas consideradas

- **Clean Architecture completa (4–5 camadas com Presenters/DTOs intermediários):** descartada por excesso de boilerplate para o escopo atual.
- **Arquitetura em Camadas simples (Layered):** descartada porque acopla regras financeiras diretamente ao banco/API, dificultando testes determinísticos e a troca de mercado.
- **Microsserviços:** descartado por complexidade operacional desproporcional para um motor quantitativo individual.

## Trade-offs assumidos

- **Mais contratos iniciais (`Protocol`):** exige desenhar as fronteiras antes de codar os adaptadores.
- **Retorno direto:** adicionar o segundo mercado (Cripto) depois do primeiro (Ações EUA) não deve alterar uma única linha do `domain/` — provando concretamente a extensibilidade do Microkernel.
