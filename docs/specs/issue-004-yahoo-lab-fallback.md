# Spec — Issue #4: Plug-in de laboratório (Yahoo) + FallbackMarketDataAdapter

## Contexto e objetivo
Permitir que qualquer desenvolvedor clone o repositório e rode backtests reais de ações (`1d`) **sem precisar criar conta nem configurar API keys**, mantendo uma barreira de segurança que impede fontes não-oficiais de operarem em modo `LIVE`.

## Especificação técnica (Prompt de Engenharia)
- **Peça 1 — `YahooLabMarketDataAdapter` (`adapters/yahoo_lab.py`):**
  - Implementar `MarketDataPort` usando apenas `urllib.request` da biblioteca padrão com `User-Agent` explícito e `timeout`.
  - Injetar transporte HTTP via protocolo `HttpFetcher` para testes 100% determinísticos sem acesso à internet.
  - Parsing defensivo: descartar barras com `null` (feriados/buracos), converter escalares via `Decimal(str(val))`, normalizar timestamps para UTC e validar cada barra no modelo `Candle`.
- **Peça 2 — `FallbackMarketDataAdapter` (`adapters/fallback_market_data.py`):**
  - Receber `primary: MarketDataPort`, `fallback: MarketDataPort` e `mode: TradingMode`.
  - Se `primary` lançar `MarketDataError`:
    - em `BACKTEST`, `PAPER` ou `TESTNET`: registrar `WARNING` estruturado no logger e delegar para `fallback`;
    - em `LIVE`: **bloquear o fallback** lançando `FallbackBlockedInLiveModeError`.
- **Testes obrigatórios (`tests/unit/test_yahoo_lab_and_fallback.py`):**
  - Parsing `Decimal` + ordenação cronológica + descarte de barras nulas.
  - Rejeição de timeframe não suportado, janela inválida e erro da API.
  - Fallback acionado com log `WARNING` em `BACKTEST` e **bloqueado** em `LIVE` (zero chamadas ao `fallback`).
