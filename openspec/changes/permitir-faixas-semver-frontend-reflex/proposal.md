# Proposal

## Why

Uma alteração preexistente no manifesto gerado pelo Reflex substitui versões exatas por faixas compatíveis de SemVer para as dependências diretas do frontend. Registrar esse ajuste separadamente torna explícito que instalações futuras podem resolver versões compatíveis diferentes.

## What Changes

- Manter as faixas com prefixo `^` para as 13 dependências diretas existentes em `reflex.lock/package.json`.
- Não adicionar ou remover dependências nem alterar contratos ou comportamento funcional do produto.
- Manter aberta a validação de instalação limpa; esta rodada apenas verificou a correspondência dos constraints entre manifesto e lockfile.

## Capabilities

### New Capabilities

Nenhuma. A mudança é de configuração do frontend e não introduz comportamento de produto.

### Modified Capabilities

Nenhuma.

## Impact

- Arquivo: `reflex.lock/package.json`.
- O manifesto e as 13 dependências de raiz registradas em `reflex.lock/package-lock.json` apresentam constraints correspondentes.
- Uma instalação ou atualização pode resolver versões compatíveis mais recentes; instalação limpa e execução do app não foram verificadas para esta mudança.
