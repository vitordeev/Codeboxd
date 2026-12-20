## 1. Implementação

- [x] 1.1 Trocar `Quick Start/enforce_role` pela checagem explícita de admin ativo nas 4 rotas de escrita de `titulos`; ajustar os testes de contrato. [Evidência](validation/execucao-2026-12-20.md).
- [x] 1.2 Suíte de testes completa: 1031 OK.

## 2. Publicação no Xano

- [x] 2.1 Backup e prévia (dry-run) só com os 4 documentos; nenhum outro documento alterado. [Evidência](validation/execucao-2026-12-20.md).
- [x] 2.2 Aplicar e ler de volta: o publicado é igual ao repositório. [Evidência](validation/execucao-2026-12-20.md).
- [x] 2.3 Teste na API publicada: visitante 401; membro 403 em POST, PATCH, PUT e DELETE; contagem de `titulos` igual antes e depois (0 e 0). [Evidência](validation/execucao-2026-12-20.md).
