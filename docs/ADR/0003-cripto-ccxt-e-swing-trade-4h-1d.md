# ADR-0003: Cripto via CCXT e horizonte Swing Trade (4h / 1d)

- **Status:** Aceito
- **Data:** 2026-11-30

## Contexto

A especificação inicial cogitava usar `yfinance` para coletar candles de 15 minutos durante 1 ano e operar intraday na B3, cripto ou EUA. A pesquisa técnica revelou três bloqueios objetivos nessa abordagem:

1. **`yfinance` é scraping não-oficial:** quebra sem aviso, tem rate-limiting imprevisível, não possui API de execução/paper trading e limita candles intraday de 15 minutos a cerca de **60 dias** — impossibilitando 1 ano de backtest intraday.
2. **B3 (`.SA`) tem barreira alta para API de varejo:** integrações gratuitas costumam depender de MetaTrader 5 rodando em Windows, quebrando a portabilidade Linux/CI.
3. **Intraday de varejo sofre com relação Sinal/Ruído (SNR) e custos:** em timeframes curtos (1m–15m), o ruído de microestrutura e a competição com HFT institucional derrubam a previsibilidade, enquanto taxas + spread (~0,2% ida e volta) corroem 20%–30%+ do retorno bruto.

## Decisão

1. **Mercado e fonte de dados:** **Criptomoedas via `CCXT`** (Binance pública para OHLCV histórico sem necessidade de chave + Binance Testnet para forward-testing).
2. **Horizonte operacional:** **Swing Trade em candles de `4h` e `1d`**.
3. **Rigor contra viés no backtest:**
   - Proibido selecionar ativos olhando o retorno recente e depois rodar backtest nesses mesmos ativos (*look-ahead / survivorship bias*). A seleção de universo usa apenas critérios de liquidez/capitalização disponíveis na data de corte ou universo fixo pré-definido.
   - Todo backtest **deve** ser comparado contra benchmarks explícitos (**Buy & Hold** do ativo/BTC e taxa livre de risco) e incluir custos realistas (taxa maker/taker + slippage).
   - Execução simulada ocorre sempre no candle seguinte (`open`) após o sinal no fechamento (`close`), nunca no mesmo preço que gerou o sinal.

## Alternativas consideradas

- **Alpaca API (ações dos EUA):** excelente SDK e paper trading oficial, mas exige cadastro/chave até para dados básicos e limita o mercado ao pregão americano. Pode virar um segundo adaptador no futuro graças à Arquitetura Hexagonal.
- **Intraday 15m:** descartado como padrão inicial por custo de transação, slippage e risco extremo de overfitting.

## Trade-offs assumidos

- **Volatilidade maior em cripto:** exige stops e dimensionamento de posição calibrados pela volatilidade (ver ADR-0005).
- **Menos trades por semana em swing:** exige backtest em janela longa (2–3 anos) para atingir relevância estatística antes de qualquer avaliação no paper trading.
