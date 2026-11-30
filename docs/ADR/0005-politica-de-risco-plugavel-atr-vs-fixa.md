# ADR-0005: Política de Risco plugável (Quant ATR vs. Fixa com Streak)

- **Status:** Aceito
- **Data:** 2026-11-30

## Contexto

A ideia original propunha regras de risco fixas e baseadas em sequência:
- Stop loss fixo de 2% por operação e tamanho fixo de 10% do capital;
- Meta diária de +2% com trailing stop de 50%;
- Redução do tamanho pela metade após 1 ganho seguido de 1 perda (sem colchão ≥ 1,5%);
- Parada total no dia após 2 perdas seguidas.

A literatura quantitativa mostra que **stop percentual fixo + alocação fixa** ignora o regime de volatilidade: em ativos voláteis (como cripto), 2% é ruído normal (*whipsaw*), e ativos mais voláteis consomem desproporcionalmente o orçamento de risco da carteira. Por outro lado, manter essa política como opção comparável permite **provar com dados no backtest** qual política protege melhor o capital.

## Decisão

Definir um protocolo `RiskPolicy` (Strategy Pattern) com duas implementações oficiais testadas e comparáveis lado a lado no mesmo backtest:

1. **`AtrVolatilityRiskPolicy` (padrão recomendado):**
   - Stop loss dinâmico baseado em volatilidade: `stop_distance = atr_multiplier * ATR`.
   - *Position sizing* por risco constante: `quantity = (equity * risk_per_trade_pct) / stop_distance`, limitado por um teto máximo de alocação por ativo (`max_position_pct`).
   - Quando a volatilidade sobe, o stop afasta e o tamanho da posição encolhe automaticamente, mantendo o risco financeiro por trade constante.
2. **`FixedStreakRiskPolicy` (implementação fiel e blindada da ideia original):**
   - Stop fixo configurável (padrão 2%), alocação base (padrão 10%), trailing stop de meta diária (+2% protegendo 50%), meia-mão após perda sem colchão ≥ 1,5% e parada após 2 perdas seguidas.

**Camada inviolável acima de qualquer política (`HardLimitsGuard` + `KillSwitch`):**
- Independente da estratégia ou política escolhida, o `HardLimitsGuard` impõe: capital máximo alocado, valor máximo por ordem, perda máxima diária (circuit breaker), queda máxima do índice de referência e número máximo de ordens por dia.
- O `KillSwitch` verifica a existência do arquivo sentinela `STOP` (ou flag de emergência) antes de qualquer ordem.

## Trade-offs assumidos

- **Manter duas políticas aumenta a superfície de testes:** compensado porque ambas são puras, determinísticas e viram um excelente comparativo científico no relatório do portfólio (`ATR` vs. `FixedStreak` vs. `Buy & Hold`).
