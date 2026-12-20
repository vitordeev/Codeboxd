## Context

Documentação para pessoas, em português do Brasil, escrita a partir das fontes de verdade do repositório: código (`Codeboxd_main/**`), contratos Xano (`xano/table`, `xano/api`, `xano/function`), specs vigentes (`openspec/specs/**`), changes arquivadas, `docs/**`, `render.yaml`, `netlify.toml`, `rxconfig.py`, `.env.example` e `AGENTS.md`. Base: `origin/main` em `26ccb41` (merge do PR #68).

## Goals / Non-Goals

**Goals:** documentos curtos e verificáveis; diagramas Mermaid nos fluxos e no esquema; nada inventado (o que não existe é dito como inexistente).

**Non-Goals:** alterar código, specs ou contratos; chamar Xano ou APIs externas; ler `.env` ou segredos; rodar a suíte de testes.

## Decisions

- **Local:** `docs/produto/`, separado dos documentos operacionais já existentes em `docs/` (deploy, segurança, retomada), que são referenciados e não duplicados.
- **Mapa de endpoints por tabela:** extraído das operações `db.get/query/add/edit/del/add_or_edit/patch` de cada arquivo `.xs` e do campo `auth`; regras de dono/participante/admin conferidas nas `precondition` dos endpoints.
- **Variáveis de ambiente:** só nomes, conferidos em `render.yaml`, `.env.example` e nos `os.getenv` do código.
- **Divergências:** registradas no rodapé do documento afetado e no relatório final, sem corrigir nada nesta change.

## Risks / Trade-offs

- Documentação envelhece rápido → cada documento traz data e fontes; atualizar junto com changes futuras.
- O mapa de endpoints vem de leitura estática dos `.xs`; o Xano publicado pode estar diferente do repositório → indicado nos documentos.
