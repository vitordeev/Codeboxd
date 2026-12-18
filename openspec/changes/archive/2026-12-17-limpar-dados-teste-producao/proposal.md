## Why

O Xano real, que será usado na publicação, mantém contas e obras criadas por testes automatizados e por aceites. Contas de fixture ativas aparecem em listas de pessoas e as obras de teste aparecem no catálogo.

## What Changes

- Suspender, pelo endpoint administrativo com auditoria, as três contas de fixture ainda ativas: 7 (`cbtest_31a1c1578f_1`), 9 (`visual_024c30c707`) e 12 (`auth_6b6910006bf8`). As fixtures `cbtest_…_2` (8) e `cbshared_*` (43–51) já estão suspensas.
- Excluir as obras manuais de teste 277 ("Teste") e 279 ("Aceite manual 17-12-2026"), sem referências em interações, listas ou posts.
- Manter as personas de demonstração `cbvideo20261121_*` (54–58) e todas as contas de pessoas reais.

## Capabilities

### New Capabilities

### Modified Capabilities

## Impact

Dados remotos do Xano, por endpoints administrativos da aplicação. Sem alteração de código ou contrato. É reversível: as contas podem ser reativadas pelo admin, e as obras podem ser recriadas a partir do backup.
