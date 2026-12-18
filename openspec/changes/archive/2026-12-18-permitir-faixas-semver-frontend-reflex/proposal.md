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

## Resultado — 18/12/2026

A instalação limpa mostrou que o Reflex 0.9 regenera `reflex.lock/package.json` com versões exatas a cada execução, e a main já voltou a esse estado desde `74347c3`. Por isso as faixas `^` não foram mantidas: vale o rollback para pins exatos previsto no design. Instalação limpa, build e smoke test passaram com esses pins. Ver [evidência](validation/instalacao-limpa-20261218.md).
