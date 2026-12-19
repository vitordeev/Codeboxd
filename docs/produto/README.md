# Documentação de produto do Codeboxd

Atualizada em 18/12/2026, a partir do `main` em `26ccb41` (merge do PR #68).

O Codeboxd é uma rede social para registrar, avaliar e conversar sobre filmes, séries, animes e livros. Estes documentos explicam o produto para o dono do projeto e para colaboradores. Eles não substituem os documentos operacionais que já existem em `docs/` (deploy, segurança, retomada) nem o acompanhamento em `openspec/`.

| Documento | Para que serve |
| --- | --- |
| [PRD.md](PRD.md) | O que é o produto, para quem, o que já faz, o que não faz e como medir o sucesso. |
| [TRD.md](TRD.md) | Como o sistema é montado: hospedagem, fluxo de uma requisição, login, limites, variáveis, deploy e testes. |
| [FLUXO_DO_USUARIO.md](FLUXO_DO_USUARIO.md) | Os caminhos do usuário em diagramas: cadastro, login, busca, feed, perfil, mensagens, bloqueio, denúncia e admin. |
| [ESQUEMA_BANCO.md](ESQUEMA_BANCO.md) | As 18 tabelas do Xano, seus campos, relações e quem lê ou grava cada uma. |
| [PLANO.md](PLANO.md) | O que já foi entregue, o que ficou pendente depois do lançamento, próximos blocos e riscos. |
| [REGRAS_IA.md](REGRAS_IA.md) | Regras para agentes de IA (e pessoas) que trabalham no repositório. |

## Onde mais procurar

- `README.md` (raiz): manual de uso e execução local.
- `docs/DEPLOY_NETLIFY.md` e `docs/DEPLOY_RENDER.md`: passo a passo de publicação.
- `docs/SEGURANCA.md`: resposta a incidentes, rotação de chaves e política para agentes.
- `openspec/specs/`: requisitos vigentes, por capacidade.
- `openspec/changes/`: trabalho em andamento; `openspec/changes/archive/`: histórico e decisões.

---
Fontes: `openspec/changes/documentar-produto-codeboxd/`, demais documentos desta pasta.
