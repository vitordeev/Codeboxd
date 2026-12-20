## Decisões

- **Publicar o arquivo do repositório como está.** Ele é coberto pelos testes de contrato atuais. Todas as dependências existem no Xano publicado: as tabelas `post`, `comment`, `post_like`, `media` (`moderation_hidden`), `user_media_interaction`, `report` (`reviewer_user_id`, `decision`, `reviewed_at`) e `event_log`, e as funções `Security/require_current_session` e `PostImages/queue_cleanup`.
- **Publicação parcial com `delete=false`.** A prévia precisa mostrar só a criação desse documento. Depois, ler de volta e confirmar 0 outros documentos alterados.
- **Teste de acesso.** Sem login deve dar 401. Para o teste de membro comum, a conta de teste B fica ativa por um instante e é desativada logo em seguida. Membro deve dar 403, numa denúncia inexistente, sem efeito.
- **Posts de teste.** Remover pelas denúncias 28 a 35, conferindo antes que cada uma aponta para o post certo e está pendente. As imagens seguem o fluxo normal de limpeza (fila `cleanup_pending`), sem apagar nada no Cloudinary nesta etapa.

## Riscos

- Remover post é permanente. Mitigação: backup completo dos 8 posts em `Codeboxd-backups/limpeza-contas-teste-20261220/`, e só posts de autores que são contas de teste.
