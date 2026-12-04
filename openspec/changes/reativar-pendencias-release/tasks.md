## 1. Reconciliação documental

- [x] 1.1 Restaurar os oito planos vigentes com IDs, tarefas e evidências preservados.
- [x] 1.2 Conferir o inventário ativo, validar as changes e registrar o resultado.

## Evidência local de 01/12/2026

O SHA-256 de cada arquivo reativado coincidiu com o original no arquivo. `openspec list --json` mostrou as oito changes restauradas e mensagens privadas em andamento. `openspec validate --changes` aprovou as dez changes, incluindo esta reconciliação. Testes da aplicação, API remota, navegador e publicação ficam com os respectivos planos.

| Change reativada | Snapshot em `../archive/` | Concluídas |
| --- | --- | --- |
| corrigir-imagens-feed-banner-perfil | 2026-11-27-corrigir-imagens-feed-banner-perfil | 2/3 |
| hospedar-avatar-e-capas-manuais-cloudinary | 2026-11-30-hospedar-avatar-e-capas-manuais-cloudinary | 10/11 |
| hospedar-imagens-publicacoes-cloudinary | 2026-11-30-hospedar-imagens-publicacoes-cloudinary | 13/19 |
| otimizar-performance-app | 2026-11-30-otimizar-performance-app | 18/38 |
| permitir-cadastro-manual-obras-admin | 2026-11-30-permitir-cadastro-manual-obras-admin | 9/11 |
| planejar-piloto-cloudinary-publicacoes | 2026-11-30-planejar-piloto-cloudinary-publicacoes | 2/3 |
| preparar-deploy-netlify | 2026-11-30-preparar-deploy-netlify | 6/7 |
| registrar-pacote-publicacao-xano-cloudinary | 2026-11-30-registrar-pacote-publicacao-xano-cloudinary | 4/10 |
