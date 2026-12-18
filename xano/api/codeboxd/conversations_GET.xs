// Caixa de entrada paginada da sessão atual, ordenada pela atividade mais
// recente. Só lista conversas com ao menos uma mensagem e onde a sessão participa.
// Conversas com membros que a sessão bloqueou não aparecem (a página pode vir
// com menos itens que per_page; next_page continua indicando a próxima).
query "conversations" verb=GET {
  api_group = "Codeboxd"
  auth = "user"

  input {
    int page?=1 filters=min:1
    int per_page?=20 filters=min:1|max:50
  }

  stack {
    function.run "Security/require_current_session" {
      input = {user_id: $auth.id, extras: $auth.extras, allow_reset: false}
    }

    db.get user {
      field_name = "id"
      field_value = $auth.id
      output = ["id", "account_status"]
    } as $actor

    precondition ($actor != null && $actor.account_status != "disabled") {
      error_type = "accessdenied"
      error = "Operação não permitida."
    }

    db.query conversation {
      where = ($db.conversation.user_low_id == $auth.id || $db.conversation.user_high_id == $auth.id) && $db.conversation.last_message_id > 0
      sort = {conversation.last_activity_at: "desc", conversation.id: "desc"}
      return = {type: "list", paging: {page: $input.page, per_page: $input.per_page, metadata: true}}
    } as $page_rows

    var $items { value = [] }
    var $item { value = null }
    var $actor_id { value = $auth.id }

    foreach ($page_rows.items) {
      each as $row {
        api.lambda {
          code = "return $var.row.user_low_id === $var.actor_id ? $var.row.user_high_id : $var.row.user_low_id;"
        } as $other_id

        db.get user {
          field_name = "id"
          field_value = $other_id
          output = ["id", "account_status"]
        } as $other_user

        db.get profile {
          field_name = "user_id"
          field_value = $other_id
          output = ["user_id", "username", "display_name", "avatar_url"]
        } as $other_profile

        // A caixa de entrada de quem bloqueou omite a conversa com o bloqueado
        // (o histórico não é apagado; o outro membro continua vendo-o).
        db.query user_block {
          where = $db.user_block.blocker_id == $auth.id && $db.user_block.blocked_id == $other_id
          return = {type: "count"}
        } as $blocked_by_me

        api.lambda {
          code = "const r = $var.row; const u = $var.other_user; const p = $var.other_profile || {}; const disabled = !u || u.account_status === 'disabled'; return {id: r.id, other_user_id: $var.other_id, other_status: disabled ? 'disabled' : 'active', other_display_name: disabled ? 'Conta desativada' : String(p.display_name || p.username || 'Membro'), other_username: disabled ? '' : String(p.username || ''), other_avatar_url: disabled ? '' : String(p.avatar_url || ''), last_message_preview: String(r.last_message_preview || ''), last_activity_at: r.last_activity_at, last_sender_id: r.last_sender_id || 0};"
        } as $presented

        conditional {
          if ($blocked_by_me == 0) {
            var.update $items { value = $items|push:$presented }
          }
        }
      }
    }
  }

  response = {items: $items, page: $page_rows.curPage, next_page: $page_rows.nextPage, per_page: $input.per_page}
  guid = "CBConversationsInbox20261218"
}
