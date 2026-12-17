## 1. Ajuste visual

- [x] 1.1 Integrar o mascote compartilhado e a posição de login.
- [x] 1.2 Validar compilação e registrar as verificações disponíveis.

Evidência: reflex compile --dry na .venv aprovado. OpenSpec validou a change. Conferência de navegador pendente; o processo de produção local precisa ser reconstruído para servir o novo frontend.

- [x] 1.3 Redesenhar o mascote do login em uma cena própria e validar o SVG e as rotas Reflex.

Evidência 1.3: SVG analisado como XML, viewBox conferido, reflex compile --dry aprovado e referências distintas confirmadas nas rotas geradas. Conferência visual da instância local pendente.

- [x] 1.4 Compartilhar a imagem original do cadastro no login e validar as referências geradas.

Evidência 1.4: reflex compile --dry aprovado. Os arquivos gerados para /login e /cadastro referenciam /mascot.png. Conferência na instância em execução pendente.

- [x] 1.5 Integrar a edição localizada do objeto na mão do mascote e conferir as referências das duas rotas.

Evidência 1.5: PNG com transparência, compilação Reflex e validação da change aprovadas. Rotas geradas apontam para a chave no login e o original no cadastro. Conferência no servidor local pendente.
