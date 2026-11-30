# ADR-0002: Arquitetura Hexagonal e engine única para backtest e paper trading

- **Status:** Aceito
- **Data:** 2026-11-30

## Contexto

Um erro clássico em robôs de trading de varejo é escrever um script para backtest (em Jupyter/Pandas) e outro script separado para operar em tempo real. Quando isso acontece, pequenas diferenças de cálculo de indicador, arredondamento ou ordem de execução criam **strategy drift**: você valida uma estratégia no passado e executa outra na prática.

Além disso, acoplar regras de negócio diretamente ao SQLite, à API da exchange, ao relógio do sistema (`datetime.now()`) ou a notificações do Windows torna os testes lentos, não-determinísticos e difíceis de manter.

## Decisão

Estruturar o projeto em **Arquitetura Hexagonal (Ports & Adapters)**:

- **`domain/` (núcleo puro):** modelos de domínio, protocolos (`Ports`), estratégias, políticas de risco, hard limits e derivação de estado do ledger. **Zero I/O, zero rede, zero `datetime.now()` direto.**
- **`application/`:** casos de uso e motor orientado a eventos que consome candles e coordena estratégia → risco → broker → ledger.
- **`adapters/`:** implementações concretas trocáveis (`CcxtMarketDataAdapter`, `PaperBrokerAdapter`, `BinanceTestnetAdapter`, `SqliteLedgerAdapter`, `SystemClock` / `FakeClock`, notificadores).
- **Engine única:** exatamente o mesmo código de estratégia e gestão de risco roda no backtest histórico, no paper trading local, na testnet e (eventualmente) em conta real — mudando apenas os adaptadores plugados.

## Trade-offs assumidos

- **Mais boilerplate inicial:** criar `Protocol`s e separar domínio de adaptadores dá mais trabalho nos primeiros dias do que um script único.
- **Retorno do investimento:** testes unitários das regras de risco e do ledger rodam em milissegundos, 100% determinísticos (com `FakeClock`), sem depender de internet ou horário de pregão.
