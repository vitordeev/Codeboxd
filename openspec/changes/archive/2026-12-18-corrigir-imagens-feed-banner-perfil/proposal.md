## Why
Fotos dos posts podem sumir quando a primeira referência retornada pelo Xano é inválida. O banner existente é servido pelo Reflex, mas a URL salva pode apontar para uma porta local antiga e a imagem não tem regras de enquadramento.

## What Changes
Resolver as referências de imagem antes da renderização e recuperar banners locais legados quando o arquivo existe.

## Capabilities
### Modified Capabilities
- user-profile

## Impact
Reflex e seus testes locais. Preservar contratos Xano, flags Cloudinary e arquivos existentes.
