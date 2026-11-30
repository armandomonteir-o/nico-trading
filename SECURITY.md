# Política de Segurança — nico-trading

Por lidar com APIs de corretoras e execução de ordens financeiras, o `nico-trading` segue regras estritas de segurança por construção:

## Credenciais e chaves de API

- **Nunca** versione arquivos `.env`, chaves de API ou bancos SQLite locais (todos bloqueados em `.gitignore`).
- **Nunca** imprima chaves ou segredos em logs, exceções ou relatórios HTML.
- Ao configurar chaves de exchange (testnet ou produção), utilize **sempre chaves sem permissão de saque** (*withdraw disabled*) e, quando disponível, restrição por IP.

## Proteções de execução

- O modo padrão é `paper` (simulado). O modo `live` exige configuração explícita e confirmação manual.
- O arquivo sentinela `STOP` (`KillSwitch`) bloqueia imediatamente qualquer nova ordem, independentemente da estratégia.
- Os tetos rígidos (`HardLimitsGuard`) operam fora da estratégia e não podem ser alterados automaticamente.

## Reportando vulnerabilidades

Se encontrar uma falha de segurança ou vazamento potencial, **não abra uma issue pública**. Reporte diretamente pelo canal privado do mantenedor no GitHub.
