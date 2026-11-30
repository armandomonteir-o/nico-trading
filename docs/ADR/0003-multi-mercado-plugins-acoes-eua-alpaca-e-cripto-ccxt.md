# ADR-0003: Estratégia multi-mercado via Plug-ins (Ações EUA/Alpaca primeiro, Cripto/CCXT depois)

- **Status:** Aceito
- **Data:** 2026-11-30

## Contexto

Como ponto de partida para aprender o domínio de investimentos e trading do zero, comparamos três caminhos: **Ações dos EUA (Alpaca)**, **Ações da B3 (`.SA`)** e **Criptomoedas (`CCXT`)**, além do horizonte **Swing (`1d`/`4h`)** vs. **Intraday (`15m`)**.

A análise técnica e comportamental mostrou que:
1. **Ações vs. Cripto para quem começa do zero:** ações têm empresas reais, balanços e **horário de fechamento de pregão**, evitando a exaustão psicológica do mercado 24/7 e a volatilidade extrema de cripto.
2. **Alpaca vs. B3:** a Alpaca oferece API oficial gratuita de dados históricos e Paper Trading rodando igualmente em Linux e Windows; na B3, integrações gratuitas dependem de scraping (`yfinance`, instável e sem execução) ou MetaTrader 5 preso ao Windows.
3. **Swing vs. Intraday:** em timeframes curtos (`15m`), ruído de microestrutura, spread e taxas corroem o retorno e aumentam o risco de overfitting. Em candles diários (`1d`), os sinais são mais limpos e fáceis de auditar.

## Decisão

1. **Plug-in 1 (Fase 1–3) — Ações dos EUA via Alpaca API (`alpaca-py`) em Swing Diário (`1d`):** mercado inicial do laboratório, usando empresas conhecidas (ex.: big techs e ETFs líquidos) e benchmark obrigatório contra o **S&P 500 (`SPY`)**.
2. **Plug-in 2 (Extensão Microkernel) — Criptomoedas via `CCXT` (`4h`/`1d`):** adicionado após o Core estar validado com Ações, **sem alterar o núcleo de domínio**, com benchmark contra `BTC/USDT`.
3. **Rigor contra viés no backtest:**
   - Proibido selecionar ativos olhando o retorno recente e testar nos mesmos ativos (*look-ahead / survivorship bias*).
   - Execução simulada ocorre sempre no `open` do candle seguinte (`t+1`), descontando taxas e slippage.

## Trade-offs assumidos

- **Plug-in 1 exige conta gratuita na Alpaca e respeita horário comercial (seg–sex):** aceito de propósito porque o fechamento do pregão e o uso de API oficial melhoram tanto o aprendizado quanto a engenharia.
- **Cripto fica como segundo plug-in (não simultâneo no dia 1):** evita inflar o escopo inicial e cria um teste real de extensibilidade para a arquitetura Microkernel.
